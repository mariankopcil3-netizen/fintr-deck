"""Generate pc_app/assets/app_icon.ico from the Bulbosaur source image.

Usage:  python tools/make_icon.py

Small sizes (16-40 px) use a square crop on the face so the icon stays
recognisable in the taskbar/tray; 48+ px use the whole artwork. The .ico is
written as a multi-resolution container with PNG-compressed frames.
"""

import struct
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "pc_app" / "assets" / "app_icon_source.png"
OUT = ROOT / "pc_app" / "assets" / "app_icon.ico"
SIZES = [16, 20, 24, 32, 40, 48, 64, 96, 128, 256]
SMALL_MAX = 40
# Face crop as fractions of the source (centre x, centre y, side) - the eyes
# and leaf tip stay visible even at 16 px.
FACE_CX, FACE_CY, FACE_SIDE = 0.712, 0.452, 0.478


def _square(img):
    w, h = img.size
    side = min(w, h)
    left = (w - side) // 2
    top = (h - side) // 2
    return img.crop((left, top, left + side, top + side))


def _face_crop(img):
    w, h = img.size
    side = int(min(w, h) * FACE_SIDE)
    cx, cy = int(w * FACE_CX), int(h * FACE_CY)
    left = max(0, min(w - side, cx - side // 2))
    top = max(0, min(h - side, cy - side // 2))
    return img.crop((left, top, left + side, top + side))


def _frame(img, size):
    return img.resize((size, size), Image.LANCZOS)


def write_ico(path, frames):
    """frames: list of (size, PIL RGBA image), written as PNG-in-ICO."""
    path.parent.mkdir(parents=True, exist_ok=True)
    blobs = []
    for size, frame in frames:
        import io
        buf = io.BytesIO()
        frame.save(buf, format="PNG", optimize=True)
        blobs.append((size, buf.getvalue()))
    offset = 6 + 16 * len(blobs)
    with path.open("wb") as fh:
        fh.write(struct.pack("<HHH", 0, 1, len(blobs)))
        for size, blob in blobs:
            dim = 0 if size >= 256 else size
            fh.write(struct.pack("<BBBBHHII", dim, dim, 0, 0, 1, 32,
                                 len(blob), offset))
            offset += len(blob)
        for _size, blob in blobs:
            fh.write(blob)


def main():
    img = Image.open(SRC).convert("RGBA")
    full = _square(img)
    face = _face_crop(img)
    frames = []
    for size in SIZES:
        frames.append((size, _frame(face if size <= SMALL_MAX else full, size)))
    write_ico(OUT, frames)
    print("saved %s (%s px)" % (OUT, ", ".join(str(s) for s in SIZES)))


if __name__ == "__main__":
    main()
