"""Build the Windows release bundle with PyInstaller.

Usage:
    python pc_app/build_release.py              # onedir app + zip
    python pc_app/build_release.py --onefile    # single exe (no bundle extras)

Output (onedir):
    dist/FintrDeck.zip            ready to attach to a release
    dist/FintrDeck/               extracted bundle (refresh skipped if the exe is running)
"""
import argparse
import hashlib
import os
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DIST = ROOT / "dist"
BUILD = ROOT / "build"
STAGE = BUILD / "release"
WORK = BUILD / "pyinstaller-work"
NAME = "FintrDeck"
FIRMWARE_RELEASE = ROOT / "firmware" / "release"

HOOKS = [
    "--windowed",
    "--name", NAME,
    "--icon", str(HERE / "assets" / "app_icon.ico"),
    "--noconfirm",
    "--clean",
    # assets must ship inside the bundle
    "--add-data", f"{HERE / 'assets'}{os.pathsep}assets",
    "--add-data", f"{HERE / 'gfx5x7.bin'}{os.pathsep}.",
]


def latest_firmware():
    """Newest exported firmware binary (v<version>-<yyyymmdd>), if any."""
    candidates = []
    for path in FIRMWARE_RELEASE.glob("fintr-deck-firmware-v*.bin"):
        match = re.search(r"-v(\d+)-(\d+)\.bin$", path.name)
        if match:
            candidates.append((int(match.group(1)), int(match.group(2)), path))
    if candidates:
        return max(candidates)[2]
    fallback = FIRMWARE_RELEASE / "firmware.bin"
    return fallback if fallback.exists() else None


def stage_extras(app_dir):
    """Copy quick-start files and firmware next to the exe."""
    firmware = latest_firmware()
    if firmware is None:
        raise SystemExit("firmware binary missing - run firmware/export_firmware.ps1 first")
    shutil.copy2(firmware, app_dir / "firmware.bin")
    (app_dir / "firmware.bin.md5").write_text(
        "%s  firmware.bin\n" % hashlib.md5(firmware.read_bytes()).hexdigest(),
        encoding="ascii")
    for name in ("flash_firmware.ps1", "flash_firmware.bat"):
        shutil.copy2(HERE / name, app_dir / name)
    for source, target in (
        (ROOT / "docs" / "START_HERE.txt", "START_HERE.txt"),
        (ROOT / "docs" / "wiring.svg", "wiring.svg"),
    ):
        shutil.copy2(source, app_dir / target)
    print("bundled firmware: %s" % firmware.name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--onefile", action="store_true",
                        help="build a single self-extracting exe")
    args = parser.parse_args()

    if STAGE.exists():
        shutil.rmtree(STAGE)

    cmd = [sys.executable, "-m", "PyInstaller"]
    if args.onefile:
        cmd.append("--onefile")
    else:
        cmd.append("--onedir")
    cmd += HOOKS
    if not args.onefile:
        cmd += ["--distpath", str(STAGE), "--workpath", str(WORK),
                "--specpath", str(BUILD)]
    cmd.append(str(HERE / "main.py"))

    print(" ".join(cmd))
    subprocess.check_call(cmd, cwd=str(ROOT))

    if args.onefile:
        exe = STAGE / (NAME + ".exe")
        DIST.mkdir(exist_ok=True)
        shutil.copy2(exe, DIST / (NAME + ".exe"))
        print("built %s" % (DIST / (NAME + ".exe")))
        return

    exe_dir = STAGE / NAME
    assert exe_dir.exists(), "build output missing"
    stage_extras(exe_dir)

    # Refresh the extracted copy in dist/ when nothing is locking the old exe.
    dist_dir = DIST / NAME
    try:
        if dist_dir.exists():
            shutil.rmtree(dist_dir)
        shutil.copytree(exe_dir, dist_dir)
    except PermissionError:
        print("NOTE: %s is in use - left as is; zip below is freshly built." % dist_dir)

    zip_path = DIST / (NAME + ".zip")
    zip_path.parent.mkdir(exist_ok=True)
    if zip_path.exists():
        zip_path.unlink()
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for file in sorted(exe_dir.rglob("*")):
            if file.is_file():
                zf.write(file, file.relative_to(STAGE))
    print("built %s (%.1f MB)" % (zip_path, zip_path.stat().st_size / 1e6))


if __name__ == "__main__":
    main()
