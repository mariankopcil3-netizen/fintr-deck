"""ST7789 wallpaper gallery: dynamic theme wallpapers, pixel-art presets,
custom uploads, RGB565 export.

Display is 284x76 landscape; conversion produces raw big-endian RGB565
(2 bytes/pixel, 43 168 bytes) ready for the `W:` serial transfer.

Groups:
    dynamic - 3 procedurally generated from the current Theme accent color,
              materialised as PNG+bin in the user data folder (recalculated
              on every accent change by `refresh_dynamic`)
    pixel   - 7 pixel-art presets shipped in assets/wallpapers (142x38 grid
              upscaled 2x with NEAREST - see generate_wallpapers.py)
    custom  - user uploads stored in the user data folder so they survive
              application updates
"""

import math
import os
import re
from pathlib import Path

from PIL import Image, ImageEnhance, ImageDraw
from PySide6.QtGui import QImage

import theme
from widgets import PANEL_H, PANEL_W

BUILTIN_DIR = Path(__file__).resolve().parent / "assets" / "wallpapers"
_LEGACY_CUSTOM_DIR = BUILTIN_DIR / "custom"
_USER_DIR = Path(os.environ.get("APPDATA") or (Path.home() / ".keypadapp"))
USER_DIR = _USER_DIR / "KeypadApp" / "wallpapers"
CUSTOM_DIR = USER_DIR / "custom"
DYNAMIC_DIR = USER_DIR / "dynamic"

# Physical ST7789 readability: gamma lifts dark tones, the floor keeps the
# background above RGB 28 (invisible under backlight), saturation/contrast
# make theme gradients and details pop without burning into white.
_TFT_GAMMA = 0.68
_TFT_MIN = 28
_TFT_SATURATION = 1.35
_TFT_CONTRAST = 1.15
_BOOST_TAG = ".tftboost2"

PIXEL_NAMES = ("forest", "plains", "space", "amethyst_cave",
               "sunset_mesa", "deep_ocean", "night_city")
DYNAMIC_NAMES = ("sunrise", "fade", "dual_glow")
DYNAMIC_LABELS = {"sunrise": "Sunrise", "fade": "Fade",
                  "dual_glow": "Dual Glow"}

_BASE = (0x09, 0x09, 0x0B)          # #09090B shared by the dynamic set


def _hex_rgb(color):
    color = (color or theme.DEFAULT_ACCENT).strip().lstrip("#")
    if len(color) != 6:
        color = theme.DEFAULT_ACCENT.lstrip("#")
    return tuple(int(color[i:i + 2], 16) for i in (0, 2, 4))


def _mix(a, b, t):
    return tuple(max(0, min(255, int(a[i] + (b[i] - a[i]) * t)))
                 for i in range(3))


# ------------------------------------------------------------- dynamic set
def _make_sunrise(accent):
    """Dark base with a smooth radial glow rising from the bottom centre."""
    img = Image.new("RGB", (PANEL_W, PANEL_H))
    px = img.load()
    cx, cy = PANEL_W / 2, PANEL_H * 1.05
    reach = PANEL_H * 1.45
    for y in range(PANEL_H):
        for x in range(PANEL_W):
            d = math.hypot(x - cx, y - cy) / reach
            glow = max(0.0, 1.0 - d) ** 2
            px[x, y] = _mix(_BASE, accent, 0.62 * glow)
    return img


def _make_fade(accent):
    """Minimalist diagonal fade from deep black into a muted theme tint."""
    img = Image.new("RGB", (PANEL_W, PANEL_H))
    px = img.load()
    muted = _mix(_BASE, accent, 0.42)
    for y in range(PANEL_H):
        for x in range(PANEL_W):
            t = (x / (PANEL_W - 1) * 0.55 + y / (PANEL_H - 1) * 0.45) ** 1.3
            px[x, y] = _mix(_BASE, muted, t)
    return img


def _make_dual_glow(accent):
    """Two soft glows under the E1/E2 rings; darkened middle for telemetry."""
    img = Image.new("RGB", (PANEL_W, PANEL_H))
    px = img.load()
    centers = ((74, 44), (210, 44))
    sigma = 30.0
    dark_from, dark_to = 96, 190          # middle band dimming (x range)
    for y in range(PANEL_H):
        for x in range(PANEL_W):
            glow = 0.0
            for gx, gy in centers:
                d2 = (x - gx) ** 2 + (y - gy) ** 2
                glow += math.exp(-d2 / (2 * sigma * sigma))
            glow = min(glow, 1.4) * 0.5
            if dark_from <= x <= dark_to and 12 <= y <= 46:
                glow *= 0.55
            px[x, y] = _mix(_BASE, accent, min(glow, 1.0))
    return img


_DYNAMIC_MAKERS = {"sunrise": _make_sunrise, "fade": _make_fade,
                   "dual_glow": _make_dual_glow}


def refresh_dynamic(accent=None):
    """(Re)render the 3 dynamic wallpapers for `accent`; returns their paths."""
    DYNAMIC_DIR.mkdir(parents=True, exist_ok=True)
    rgb = _hex_rgb(accent or theme.ACCENT)
    paths = {}
    for name, maker in _DYNAMIC_MAKERS.items():
        png = DYNAMIC_DIR / ("%s.png" % name)
        maker(rgb).save(png)
        convert(png)
        paths[name] = png
    return paths


# ------------------------------------------------------------- pixel group
def fit_image(image):
    """Center-crop to the display aspect ratio, then resize to 284x76."""
    image = _center_crop(image.convert("RGB"))
    return image.resize((PANEL_W, PANEL_H), Image.LANCZOS)


def _center_crop(image):
    width, height = image.size
    target = PANEL_W / PANEL_H
    if width / height > target:
        new_w = int(height * target)
        left = (width - new_w) // 2
        return image.crop((left, 0, left + new_w, height))
    new_h = int(width / target)
    top = (height - new_h) // 2
    return image.crop((0, top, width, top + new_h))


def _tft_boost(image):
    """Physical-panel correction applied right before RGB565 quantisation."""
    gamma = [min(255, int(pow(i / 255.0, _TFT_GAMMA) * 255))
             for i in range(256)]
    image = image.point(gamma * 3)                  # gamma on all bands
    image = ImageEnhance.Color(image).enhance(_TFT_SATURATION)
    image = ImageEnhance.Contrast(image).enhance(_TFT_CONTRAST)
    floor = [max(_TFT_MIN, i) for i in range(256)]  # contrast re-crushed darks
    return image.point(floor * 3)


def to_rgb565(image):
    """PIL RGB image (already fitted to 284x76) -> big-endian RGB565 bytes."""
    image = _tft_boost(image)
    data = image.tobytes()
    out = bytearray(len(data) // 3 * 2)
    j = 0
    for i in range(0, len(data), 3):
        r, g, b = data[i], data[i + 1], data[i + 2]
        value = ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)
        out[j] = value >> 8
        out[j + 1] = value & 0xFF
        j += 2
    return bytes(out)


def convert(path):
    """Write/refresh `<stem>.bin` next to the PNG, return (bin_path, raw)."""
    path = Path(path)
    image = fit_image(Image.open(str(path)))
    raw = to_rgb565(image)
    bin_path = path.with_suffix(".bin")
    bin_path.write_bytes(raw)
    return bin_path, raw


def _migrate_legacy_custom():
    if not _LEGACY_CUSTOM_DIR.is_dir():
        return
    CUSTOM_DIR.mkdir(parents=True, exist_ok=True)
    for png in _LEGACY_CUSTOM_DIR.glob("*.png"):
        target = CUSTOM_DIR / png.name
        if not target.exists():
            target.write_bytes(png.read_bytes())
            bin_src = png.with_suffix(".bin")
            if bin_src.exists():
                (CUSTOM_DIR / bin_src.name).write_bytes(bin_src.read_bytes())


def _ensure_boost_version():
    """Stale .bin files were exported without the TFT boost - drop them once."""
    for folder in (BUILTIN_DIR, CUSTOM_DIR, DYNAMIC_DIR):
        folder.mkdir(parents=True, exist_ok=True)
        marker = folder / _BOOST_TAG
        if marker.exists():
            continue
        for bin_path in folder.glob("*.bin"):
            bin_path.unlink()
        marker.write_text("2\n")


def ensure_builtins():
    _ensure_boost_version()
    BUILTIN_DIR.mkdir(parents=True, exist_ok=True)
    _migrate_legacy_custom()
    refresh_dynamic()


def _display_name(stem):
    return re.sub(r"[_\-]+", " ", stem).strip().title()


def list_wallpapers():
    """Gallery entries grouped: dynamic (Theme) -> pixel -> custom."""
    ensure_builtins()
    entries = []
    for name in DYNAMIC_NAMES:
        png = DYNAMIC_DIR / ("%s.png" % name)
        if png.exists():
            entries.append({"id": name, "name": DYNAMIC_LABELS[name],
                            "path": png, "source": "dynamic",
                            "group": "dynamic"})
    for name in PIXEL_NAMES:
        png = BUILTIN_DIR / ("%s.png" % name)
        if png.exists():
            entries.append({"id": name, "name": _display_name(name),
                            "path": png, "source": "builtin",
                            "group": "pixel"})
    for png in sorted(CUSTOM_DIR.glob("*.png")):
        entries.append({"id": png.stem, "name": _display_name(png.stem),
                        "path": png, "source": "custom", "group": "custom"})
    return entries


def find_path(entry_id):
    """Locate a wallpaper PNG by its gallery id (any group)."""
    entry_id = (entry_id or "").strip()
    if not entry_id:
        return None
    for folder in (DYNAMIC_DIR, BUILTIN_DIR, CUSTOM_DIR):
        path = folder / ("%s.png" % entry_id)
        if path.exists():
            return path
    return None


def add_custom(source_path, nearest=False, dim=True):
    """Copy an image into the custom gallery: center-crop 284:76, optional
    pixel-art resampling and ~20 % readability dim."""
    ensure_builtins()
    image = _center_crop(Image.open(source_path).convert("RGB"))
    resample = Image.NEAREST if nearest else Image.LANCZOS
    image = image.resize((PANEL_W, PANEL_H), resample)
    if dim:
        image = ImageEnhance.Brightness(image).enhance(0.8)
    slug = re.sub(r"[^a-z0-9]+", "_",
                  Path(source_path).stem.lower()).strip("_") or "wallpaper"
    target = CUSTOM_DIR / ("%s.png" % slug)
    counter = 1
    while target.exists():
        target = CUSTOM_DIR / ("%s_%d.png" % (slug, counter))
        counter += 1
    image.save(target)
    convert(target)
    return target


def delete_custom(entry):
    """Remove a custom wallpaper (png + bin); returns True when deleted."""
    path = Path(entry["path"]).resolve()
    try:
        path.relative_to(CUSTOM_DIR.resolve())
    except ValueError:
        return False
    path.unlink(missing_ok=True)
    path.with_suffix(".bin").unlink(missing_ok=True)
    return True


def qimage(path):
    """PIL-fitted preview as QImage (detached copy)."""
    image = fit_image(Image.open(str(path)))
    data = image.tobytes("raw", "RGB")
    return QImage(data, PANEL_W, PANEL_H, PANEL_W * 3,
                  QImage.Format_RGB888).copy()


def selected_raw(path):
    """RGB565 bytes for a wallpaper, using the cached .bin when present."""
    path = Path(path)
    bin_path = path.with_suffix(".bin")
    if not bin_path.exists() or bin_path.stat().st_mtime < path.stat().st_mtime:
        _, raw = convert(path)
        return raw
    return bin_path.read_bytes()
