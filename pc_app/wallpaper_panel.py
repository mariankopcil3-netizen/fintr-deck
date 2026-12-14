"""Wallpaper gallery tab: dynamic (Theme) / pixel-art / custom sections,
preview, RGB565 apply/send."""

import os

from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (QCheckBox, QDialog, QFileDialog, QFrame,
                               QGridLayout, QHBoxLayout, QLabel, QMessageBox,
                               QPushButton, QRadioButton, QScrollArea,
                               QVBoxLayout, QWidget)

import theme
import wallpapers
from widgets import PANEL_H, PANEL_W

THUMB_W = int(PANEL_W * 0.52)   # ~147 px, keeps the 284x76 ratio
THUMB_H = int(PANEL_H * 0.52)
PREVIEW_SCALE = 1.5

SECTION_TITLES = (("dynamic", "Dynamick\u00e9 (Theme)"),
                  ("pixel", "Pixel-Art kolekce"),
                  ("custom", "Vlastn\u00ed tapety"))

_THUMB_CACHE = {}


def _thumb(entry):
    path = entry["path"]
    try:
        key = (str(path), path.stat().st_mtime)
    except OSError:
        key = (str(path), 0)
    pixmap = _THUMB_CACHE.get(key)
    if pixmap is None:
        # Pixel-art stays chunky (NEAREST); gradients and photos smooth.
        mode = (Qt.FastTransformation if entry.get("group") == "pixel"
                else Qt.SmoothTransformation)
        pixmap = QPixmap.fromImage(wallpapers.qimage(path)).scaled(
            THUMB_W, THUMB_H, Qt.KeepAspectRatio, mode)
        _THUMB_CACHE[key] = pixmap
    return pixmap


class _ImportDialog(QDialog):
    """Resample mode + readability dim for a wallpaper upload."""

    def __init__(self, filename, parent=None):
        super().__init__(parent)
        self.setWindowTitle("P\u0159idat tapetu")
        self.setMinimumWidth(340)
        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        layout.addWidget(QLabel(
            "<b>%s</b> \u2192 284 \u00d7 76 px (o\u0159ez na st\u0159ed)"
            % os.path.basename(filename)))

        layout.addWidget(QLabel("P\u0159evzorkov\u00e1n\u00ed:"))
        self.smooth_radio = QRadioButton(
            "Hladk\u00fd (LANCZOS) \u2013 fotky a gradienty")
        self.pixel_radio = QRadioButton(
            "Pixel-art (NEAREST) \u2013 ostr\u00e9 \u010dtvercov\u00e9 pixely")
        self.smooth_radio.setChecked(True)
        layout.addWidget(self.smooth_radio)
        layout.addWidget(self.pixel_radio)

        self.dim_check = QCheckBox(
            "Ztmavit pro \u010ditelnost telemetrie (~20 %)")
        self.dim_check.setChecked(True)
        layout.addWidget(self.dim_check)

        row = QHBoxLayout()
        row.addStretch(1)
        cancel = QPushButton("Zru\u0161it")
        cancel.clicked.connect(self.reject)
        ok = QPushButton("P\u0159idat")
        ok.setObjectName("accent")
        ok.clicked.connect(self.accept)
        row.addWidget(cancel)
        row.addWidget(ok)
        layout.addLayout(row)

    def nearest(self):
        return self.pixel_radio.isChecked()

    def dim(self):
        return self.dim_check.isChecked()


class WallpaperPanel(QWidget):
    applied = Signal(object, object)          # entry dict, rgb565 bytes
    deleted = Signal(str)                     # deleted entry id

    def __init__(self, parent=None):
        super().__init__(parent)
        self._entries = []
        self._buttons = []
        self._selected = None
        self._raw = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        head = QHBoxLayout()
        head.addWidget(QLabel(theme.caption("Galerie tapet")))
        head.addStretch(1)
        add_btn = QPushButton("+ P\u0159idat tapetu")
        add_btn.setObjectName("mini")
        add_btn.setCursor(Qt.PointingHandCursor)
        add_btn.clicked.connect(self._add_custom)
        head.addWidget(add_btn)
        layout.addLayout(head)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet("background: transparent;")
        host = QWidget()
        host.setStyleSheet("background: transparent;")
        self.grid = QGridLayout(host)
        self.grid.setContentsMargins(0, 0, 2, 0)
        self.grid.setSpacing(8)
        scroll.setWidget(host)
        layout.addWidget(scroll, 1)

        preview_card = QFrame()
        preview_card.setObjectName("inner")
        preview_box = QVBoxLayout(preview_card)
        preview_box.setContentsMargins(10, 8, 10, 10)
        preview_box.setSpacing(8)

        self.preview = QLabel("Vyber tapetu z galerie")
        self.preview.setAlignment(Qt.AlignCenter)
        self.preview.setMinimumHeight(114)
        self.preview.setStyleSheet(
            "color: %s; font-size: 11px; border: 1px dashed #2A2A33;"
            " border-radius: 8px; background: #101017;" % theme.DIM)
        preview_box.addWidget(self.preview)

        info_row = QHBoxLayout()
        self.info = QLabel("")
        self.info.setStyleSheet("color: %s; font-size: 10px;" % theme.DIM)
        info_row.addWidget(self.info)
        info_row.addStretch(1)
        self.apply_btn = QPushButton("Pou\u017e\u00edt na displej")
        self.apply_btn.setObjectName("accent")
        self.apply_btn.setEnabled(False)
        self.apply_btn.clicked.connect(self._apply)
        info_row.addWidget(self.apply_btn)
        preview_box.addLayout(info_row)

        self.status = QLabel("")
        self.status.setStyleSheet("color: %s; font-size: 10px;" % theme.MUTED)
        preview_box.addWidget(self.status)

        layout.addWidget(preview_card)

        self.refresh()

    # ----------------------------------------------------------------- data
    def refresh(self):
        """Rebuild the three gallery sections from wallpapers.list_wallpapers()."""
        self._entries = wallpapers.list_wallpapers()
        while self.grid.count():
            item = self.grid.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()
        self._buttons = []

        row = 0
        for group, title in SECTION_TITLES:
            group_entries = [e for e in self._entries
                             if e.get("group") == group]
            if not group_entries:
                continue
            caption = QLabel(theme.caption(title))
            caption.setStyleSheet("margin-top: 4px;")
            self.grid.addWidget(caption, row, 0, 1, 2)
            row += 1
            columns = 2
            for offset, entry in enumerate(group_entries):
                index = self._entries.index(entry)
                cell = QWidget()
                cell_layout = QHBoxLayout(cell)
                cell_layout.setContentsMargins(0, 0, 0, 0)
                cell_layout.setSpacing(4)
                button = QPushButton(entry["name"])
                button.setCheckable(True)
                button.setCursor(Qt.PointingHandCursor)
                button.setIcon(_thumb(entry))
                button.setFixedSize(214, 64)
                button.setIconSize(QSize(THUMB_W, THUMB_H))
                button.setStyleSheet(self._thumb_style(False))
                button.clicked.connect(lambda _=False, i=index: self._activate(i))
                cell_layout.addWidget(button)
                self._buttons.append(button)
                if group == "custom":
                    remove = QPushButton("\u2715")
                    remove.setObjectName("mini")
                    remove.setFixedSize(26, 26)
                    remove.setCursor(Qt.PointingHandCursor)
                    remove.setToolTip("Smazat tapetu")
                    remove.clicked.connect(
                        lambda _=False, e=entry: self._delete_custom(e))
                    cell_layout.addWidget(remove)
                self.grid.addWidget(cell, row, offset % columns)
                if offset % columns == 1:
                    row += 1
            if len(group_entries) % columns:
                row += 1
            row += 1

        selected_id = self._selected["id"] if self._selected else None
        match = next((i for i, e in enumerate(self._entries)
                      if e["id"] == selected_id), None)
        if match is not None:
            self._select(match)
        else:
            self._selected = None
            self._raw = None
            self.preview.setText("Vyber tapetu z galerie")
            self.preview.setPixmap(QPixmap())
            self.info.setText("")
            self.apply_btn.setEnabled(False)

    def refresh_theme(self):
        """Theme accent changed -> recolor dynamic thumbs, keep selection."""
        self.refresh()

    def _thumb_style(self, checked):
        border = theme.ACCENT if checked else "#2A2A33"
        background = "rgba(%d, %d, %d, 0.16)" % (
            int(theme.ACCENT[1:3], 16), int(theme.ACCENT[3:5], 16),
            int(theme.ACCENT[5:7], 16)) if checked else "#14141B"
        return (
            "QPushButton { text-align: left; padding: 6px 8px;"
            " border: 1px solid %s; border-radius: 8px; background: %s;"
            " color: %s; font-size: 10px; }"
            " QPushButton:hover { border: 1px solid %s; }"
            % (border, background, theme.MUTED, theme.ACCENT_SOFT)
        )

    def _activate(self, index):
        """Click on a thumbnail = apply locally + push to the device."""
        self._select(index)
        if self._selected is not None and self._raw:
            self.applied.emit(self._selected, self._raw)

    def _select(self, index):
        if not 0 <= index < len(self._entries):
            return
        for i, button in enumerate(self._buttons):
            checked = i == index
            button.setChecked(checked)
            button.setStyleSheet(self._thumb_style(checked))
        entry = self._entries[index]
        self._selected = entry
        try:
            self._raw = wallpapers.selected_raw(entry["path"])
        except Exception as exc:  # noqa: BLE001
            self.set_status("Konverze selhala: %s" % exc)
            return
        pixmap = QPixmap.fromImage(wallpapers.qimage(entry["path"])).scaled(
            int(PANEL_W * PREVIEW_SCALE), int(PANEL_H * PREVIEW_SCALE),
            Qt.KeepAspectRatio,
            Qt.FastTransformation if entry.get("group") == "pixel"
            else Qt.SmoothTransformation)
        self.preview.setPixmap(pixmap)
        self.preview.setFixedSize(pixmap.size())
        self.preview.setStyleSheet(
            "border: 1px solid %s; border-radius: 8px;" % theme.ACCENT)
        self.info.setText("284 \u00d7 76 \u00b7 RGB565 big-endian \u00b7"
                          " %d B \u00b7 %s" % (len(self._raw),
                                              entry["path"].name))
        self.apply_btn.setEnabled(True)
        self.set_status("")

    def _add_custom(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Vybrat obr\u00e1zek", "",
            "Obr\u00e1zky (*.png *.jpg *.jpeg *.bmp *.webp)")
        if not path:
            return
        dialog = _ImportDialog(path, self)
        if not dialog.exec():
            return
        target = wallpapers.add_custom(path, nearest=dialog.nearest(),
                                       dim=dialog.dim())
        self.refresh()
        index = next((i for i, e in enumerate(self._entries)
                      if e["path"] == target), None)
        if index is not None:
            self._select(index)
        self.set_status("P\u0159id\u00e1no: %s" % target.name)

    def _delete_custom(self, entry):
        answer = QMessageBox.question(
            self, "Smazat tapetu",
            "Smazat tapetu \u201e%s\u201c?" % entry["name"],
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if answer != QMessageBox.Yes:
            return
        if not wallpapers.delete_custom(entry):
            return
        self.deleted.emit(entry["id"])
        self.refresh()
        self.set_status("Smaz\u00e1no: %s" % entry["name"])

    def _apply(self):
        if self._selected is None or not self._raw:
            return
        self.applied.emit(self._selected, self._raw)

    def set_status(self, text):
        self.status.setText(text or "")
