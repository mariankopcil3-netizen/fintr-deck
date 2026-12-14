"""Privacy / security gate for release artifacts.

Usage:
    python tools/audit_bundle.py dist/FintrDeck.zip [more files...]

Fails (exit 1) when a bundle contains user config files, personal paths or
looks like it carries credentials. Run automatically by build scripts.

Personal identifiers are derived at runtime from the build machine
(USERNAME / home directory), so this file itself contains no personal data.
Generic path / PEM markers are checked only in our own files: bundled
third-party libraries (Qt/PySide6 DLLs) legitimately contain example paths
like C:\\Users\\ and TLS PEM constants.
"""

import getpass
import os
import re
import sys
import unicodedata
import zipfile
from pathlib import Path

FORBIDDEN_NAMES = {
    "bindings.json", "settings.json", "manual_apps.json", "rescue.flag",
    "rescue.json", ".env",
}
FORBIDDEN_PREFIXES = ("bindings.backup-", "fintrdeck-diagnostics")

ALL_REGEX = [
    ("github_token", re.compile(rb"gh[pousr]_[A-Za-z0-9]{20,}")),
    ("github_pat", re.compile(rb"github_pat_[A-Za-z0-9_]{20,}")),
    ("openai_key", re.compile(rb"sk-[A-Za-z0-9]{20,}")),
]
# Generic patterns scanned only in our own files (not third-party libs).
OWN_PATTERNS = [
    ("users_path", ["C:\\Users\\", "C:/Users/", "/home/",
                    "AppData\\Local\\Temp"]),
    ("private_key", ["-----BEGIN PRIVATE KEY-----",
                     "-----BEGIN RSA PRIVATE KEY-----"]),
]
_GENERIC_USERS = {"user", "admin", "administrator", "runner", "root",
                  "windows", "smakal"}


def _ascii_fold(text):
    return "".join(c for c in unicodedata.normalize("NFKD", text)
                   if not unicodedata.combining(c))


def _personal_needles():
    """Build-machine identifiers that must never leak into artifacts."""
    names = set()
    for value in (os.environ.get("USERNAME"), os.environ.get("USER"),
                  getpass.getuser()):
        if value and 4 <= len(value) and value.lower() not in _GENERIC_USERS:
            names.add(value)
    home = str(Path.home())
    if home and home not in ("C:\\Users\\User", "/home/user"):
        names.add(home)
        names.add(home.replace("\\", "/"))
        names.add(home.replace("\\", "\\\\"))
    extra = {_ascii_fold(n) for n in names if _ascii_fold(n) != n}
    return sorted(n for n in (names | extra) if len(n) >= 4)


PERSONAL = _personal_needles()


def _variants(text):
    return (text.encode("utf-8"), text.encode("utf-16-le"))


def _scan(text_name, data, own):
    hits = []
    for needle in PERSONAL:
        if any(enc in data for enc in _variants(needle)):
            hits.append("personal_data")
            break
    for label, rx in ALL_REGEX:
        if rx.search(data):
            hits.append(label)
    if own:
        for label, needles in OWN_PATTERNS:
            for needle in needles:
                if any(enc in data for enc in _variants(needle)):
                    hits.append("%s: %r" % (label, needle))
    return hits


def _is_own_bundle_member(name):
    """Our files vs. third-party libraries inside the PyInstaller bundle."""
    normalized = name.replace("\\", "/")
    parts = normalized.split("/")
    if len(parts) <= 2 and "_internal" not in parts:
        # FintrDeck/START_HERE.txt, FintrDeck/FintrDeck.exe, FintrDeck/firmware.bin
        return True
    if normalized.endswith("/FintrDeck.exe"):
        return True
    # Vendor libraries in _internal/ are skipped for generic patterns.
    return False


def scan_file(path):
    path = Path(path)
    problems = []
    if path.suffix.lower() == ".zip":
        with zipfile.ZipFile(path) as zf:
            for info in zf.infolist():
                if info.is_dir():
                    continue
                name = info.filename
                base = Path(name).name.lower()
                if base in FORBIDDEN_NAMES or base.startswith(FORBIDDEN_PREFIXES):
                    problems.append("%s: forbidden file %s" % (path.name, name))
                lowered = name.lower()
                if any(part in "\\" + lowered.replace("/", "\\") + "\\"
                       for part in ("\\.git\\", "\\.venv\\", "\\__pycache__\\")):
                    problems.append("%s: forbidden path %s" % (path.name, name))
                if info.file_size > 400 * 1024 * 1024:
                    continue
                data = zf.read(info)
                for hit in _scan(name, data, _is_own_bundle_member(name)):
                    problems.append("%s: %s in %s" % (path.name, hit, name))
    else:
        data = path.read_bytes()
        for hit in _scan(path.name, data, True):
            problems.append("%s: %s" % (path.name, hit))
    return problems


def main(argv):
    if not argv:
        print("usage: audit_bundle.py <artifact> [...]")
        return 2
    problems = []
    for target in argv:
        found = scan_file(target)
        problems.extend(found)
        print("audited %s: %s" % (target, "OK" if not found else
                                  "%d issue(s)" % len(found)))
    if problems:
        print("\nPRIVACY/SECURITY AUDIT FAILED:")
        for problem in problems[:80]:
            print("  -", problem)
        return 1
    print("PRIVACY/SECURITY AUDIT OK")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
