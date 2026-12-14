"""Private Rescue / Diagnostics mode (not part of the public UI).

Activated only when %APPDATA%\\KeypadApp\\rescue.flag contains the local
unlock token (only the SHA-256 is stored here; the token is never shipped).
Provides:
  * scan diagnostics export (JSON) to debug missing applications,
  * manual app adding/removal (persisted in manual_apps.json),
  * forced rescan.
Activation: Ctrl+Alt+Shift+R, or command line `--rescue`.
"""

import hashlib
import json
import os
import time
from pathlib import Path

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (QDialog, QFileDialog, QHBoxLayout, QLabel,
                               QListWidget, QListWidgetItem, QMessageBox,
                               QPushButton, QVBoxLayout)

import app_library
import config
import theme
from version import APP_NAME, APP_VERSION

FLAG_PATH = config.APP_DATA_DIR / "rescue.flag"
_TOKEN_SHA256 = "3d0d0866b7accf4b8c3b468aefce20358266984189ce2d089df1fe718e35af2c"


def rescue_enabled():
    try:
        token = FLAG_PATH.read_text(encoding="utf-8").strip()
    except OSError:
        return False
    if not token:
        return False
    digest = hashlib.sha256(token.encode("utf-8")).hexdigest()
    return digest == _TOKEN_SHA256


class RescueDialog(QDialog):
    def __init__(self, window):
        super().__init__(window)
        self.window = window
        self.setWindowTitle("Fintr Deck - Rescue / Diagnostics")
        self.setModal(False)
        self.resize(760, 560)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(10)

        title = QLabel("Rescue / Diagnostics")
        title.setStyleSheet("font-size: 17px; font-weight: 600; color: %s;" % theme.TEXT)
        layout.addWidget(title)

        hint = QLabel(
            "Privatni rezim. Nic se nikam neposila - diagnostiku ulozis "
            "rucne do JSON souboru. Rucne pridane aplikace se ulozi do "
            "%s\\manual_apps.json a vzdy se zobrazi v knihovne."
            % config.APP_DATA_DIR)
        hint.setWordWrap(True)
        hint.setStyleSheet("color: %s; font-size: 11px;" % theme.DIM)
        layout.addWidget(hint)

        self.summary = QLabel("")
        self.summary.setWordWrap(True)
        self.summary.setStyleSheet("color: %s; font-size: 12px;" % theme.TEXT)
        layout.addWidget(self.summary)

        self.list = QListWidget()
        self.list.setToolTip("Vsechny nalezene polozky vcetne skrytych; "
                             "v hranatych zavorkach je duvod skryti")
        layout.addWidget(self.list, 1)

        row = QHBoxLayout()
        row.setSpacing(8)
        export_btn = QPushButton("Ulozit diagnostiku...")
        export_btn.setObjectName("accent")
        export_btn.clicked.connect(self._export)
        add_btn = QPushButton("Pridat aplikaci (.exe)...")
        add_btn.clicked.connect(self._add_app)
        remove_btn = QPushButton("Odebrat rucni aplikaci")
        remove_btn.setObjectName("ghost")
        remove_btn.clicked.connect(self._remove_app)
        rescan_btn = QPushButton("Znovu prohledat")
        rescan_btn.setObjectName("ghost")
        rescan_btn.clicked.connect(self._rescan)
        row.addWidget(export_btn)
        row.addWidget(add_btn)
        row.addWidget(remove_btn)
        row.addWidget(rescan_btn)
        row.addStretch(1)
        close_btn = QPushButton("Zavrit")
        close_btn.clicked.connect(self.close)
        row.addWidget(close_btn)
        layout.addLayout(row)

        self.window.library.scan_finished.connect(self._refresh)
        self._refresh()

    def _report(self):
        return dict(self.window.library._last_report or {})

    def _refresh(self):
        report = self._report()
        counts = report.get("source_counts") or {}
        errors = report.get("errors") or {}
        lines = [
            "%s v%s | zdroje: %s" % (
                APP_NAME, APP_VERSION,
                ", ".join("%s=%s" % (k, v) for k, v in counts.items()) or "-"),
            "Celkem: %s | viditelne: %s | skryte: %s | sekundarni: %s | rucni: %s"
            % (report.get("final_count", len(self.window.library._apps)),
               report.get("visible_count", "?"),
               report.get("hidden_count", "?"),
               report.get("secondary_count", "?"),
               report.get("manual_count", "?")),
        ]
        if errors:
            lines.append("CHYBY ZDROJU: %s" % json.dumps(errors, ensure_ascii=False))
        self.summary.setText("\n".join(lines))

        self.list.clear()
        for entry in report.get("entries") or []:
            flags = entry.get("flags") or []
            if not flags:
                flags = ["visible"]
            item = QListWidgetItem("%s   [%s]   %s" % (
                entry.get("name", "?"), ", ".join(flags), entry.get("exe", "")))
            item.setData(Qt.UserRole, entry)
            self.list.addItem(item)
        if not report.get("entries"):
            self.list.addItem("(zadna data - cekam na scan...)")

    def _export(self):
        report = self._report()
        if not report:
            QMessageBox.information(self, "Rescue", "Zadny scan k dispozici.")
            return
        default = str(Path.home() / "Desktop" /
                      ("FintrDeck-diagnostics-%s.json"
                       % time.strftime("%Y%m%d-%H%M%S")))
        path, _ = QFileDialog.getSaveFileName(
            self, "Ulozit diagnostiku", default, "JSON (*.json)")
        if not path:
            return
        payload = {
            "exported": time.strftime("%Y-%m-%d %H:%M:%S"),
            "app": {"name": APP_NAME, "version": APP_VERSION},
            "report": report,
            "config": self.window.cfg,
            "config_path": str(config.CONFIG_PATH),
            "manual_apps_path": str(app_library.MANUAL_APPS_PATH),
            "env": {
                "APPDATA": os.environ.get("APPDATA", ""),
                "LOCALAPPDATA": os.environ.get("LOCALAPPDATA", ""),
                "ProgramData": os.environ.get("ProgramData", ""),
            },
        }
        try:
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(payload, fh, indent=2, ensure_ascii=False)
                fh.write("\n")
        except OSError as exc:
            QMessageBox.warning(self, "Rescue", "Ulozeni selhalo: %s" % exc)
            return
        self.window.log("sys", "rescue diagnostics saved: %s" % path)

    def _add_app(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Vyber aplikaci (.exe)", str(Path.home()),
            "Aplikace (*.exe);;Vsechny soubory (*.*)")
        if not path:
            return
        try:
            entry = app_library.add_manual_app(path)
        except (OSError, ValueError) as exc:
            QMessageBox.warning(self, "Rescue", "Nelze pridat: %s" % exc)
            return
        self.window.log("sys", "rescue manual app added: %s" % entry["name"])
        self.window.library.reload()
        QTimer.singleShot(600, self._refresh)

    def _remove_app(self):
        item = self.list.currentItem()
        if item is None:
            QMessageBox.information(self, "Rescue", "Vyber rucni aplikaci v seznamu.")
            return
        entry = item.data(Qt.UserRole) or {}
        if not app_library.remove_manual_app(entry.get("exe", "")):
            QMessageBox.information(
                self, "Rescue",
                "Vybrana polozka neni rucne pridana aplikace.")
            return
        self.window.library.reload()
        QTimer.singleShot(600, self._refresh)

    def _rescan(self):
        self.window.library.reload()
        QTimer.singleShot(600, self._refresh)
