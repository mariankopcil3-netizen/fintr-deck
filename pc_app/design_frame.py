"""Static design frame pushed to the device display (284x76 RGB565).

The frame contains the wallpaper plus every static UI element (header bar,
encoder ring tracks, telemetry labels, bar tracks, MODE caption) drawn exactly
like the firmware would draw them with the classic Adafruit GFX 5x7 font
(glyph table in gfx5x7.bin). Dynamic values - ring fills, telemetry numbers,
profile name, LIVE badge, key flash chip - are left empty; the firmware draws
them on top of this background.

Public API: build(path) -> raw big-endian RGB565 bytes (284*76*2).
"""
import os

from PIL import Image, ImageDraw

import theme
import wallpapers

PANEL_W, PANEL_H = 284, 76
FONT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "gfx5x7.bin")

# Colours mirrored from firmware renderChrome().
TRACK_COLOR = (0x2A, 0x2A, 0x33)
BAR_TRACK = (0x23, 0x23, 0x2E)

GAUGE_L_X, GAUGE_R_X = 0, 216
GAUGE_R, GAUGE_CY = 25, 42
ARC_A0, ARC_A1 = 135, 405
TELEMETRY = ((95, "CPU"), (141, "GPU"), (187, "RAM"))
MODE_XY = (72, 44)

_FONT = None


def _load_font():
    """Classic Adafruit GFX 5x7 font: 95 printable glyphs, 5 columns each."""
    global _FONT
    if _FONT is None:
        with open(FONT_PATH, "rb") as handle:
            _FONT = handle.read()
        if len(_FONT) < 95 * 5:
            raise OSError("gfx5x7.bin truncated")
    return _FONT


def _accent_rgb():
    value = str(theme.ACCENT or "#A855F7").lstrip("#")
    try:
        return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))
    except (ValueError, IndexError):
        return (0xA8, 0x55, 0xF7)


def _lighten(color, amount):
    """Firmware lighten565() equivalent (RGB565 quantised, then expanded)."""
    r = min(31, (color[0] >> 3) + (31 - (color[0] >> 3)) * amount // 255)
    g = min(63, (color[1] >> 2) + (63 - (color[1] >> 2)) * amount // 255)
    b = min(31, (color[2] >> 3) + (31 - (color[2] >> 3)) * amount // 255)
    return (r * 255 // 31, g * 255 // 63, b * 255 // 31)


def _text(draw, x, y, text, color, size=1):
    """Draw text with the 5x7 GFX font (6 px advance per char, scaled)."""
    font = _load_font()
    for char in text:
        code = ord(char)
        if 32 <= code < 127:
            glyph = font[(code - 32) * 5:(code - 32) * 5 + 5]
            for col in range(5):
                bits = glyph[col]
                for row in range(7):
                    if bits >> row & 1:
                        if size == 1:
                            draw.point((x + col, y + row), fill=color)
                        else:
                            draw.rectangle(
                                [x + col * size, y + row * size,
                                 x + col * size + size - 1,
                                 y + row * size + size - 1], fill=color)
        x += 6 * size


def _default_background():
    """Firmware buildDefaultBackground() vertical gradient, near-black -> violet."""
    image = Image.new("RGB", (PANEL_W, PANEL_H))
    pixels = image.load()
    for y in range(PANEL_H):
        t = y / (PANEL_H - 1)
        color = (int(0x0B + (0x1A - 0x0B) * t),
                 int(0x0B + (0x10 - 0x0B) * t),
                 int(0x12 + (0x2C - 0x12) * t))
        for x in range(PANEL_W):
            pixels[x, y] = color
    return image


def _arc(draw, cx, cy, r, start, end, color, width=1):
    """Pillow arc, angles in the same convention as the firmware."""
    for lo, hi in ((start, min(end, 360)), (0, max(0, end - 360))):
        if hi <= lo:
            continue
        draw.arc([cx - r, cy - r, cx + r, cy + r], lo, hi,
                 fill=color, width=width)


def _chrome(draw, accent, metrics=None):
    """Static UI layer, coordinates and colours from firmware renderChrome()."""
    label = _lighten(accent, 90)   # firmware accentLabel
    visible = metrics or {"cpu": True, "gpu": True, "ram": True}

    # Encoder gauge tracks (dynamic arcs + values are drawn by the firmware).
    for x0 in (GAUGE_L_X, GAUGE_R_X):
        _arc(draw, x0 + 34, GAUGE_CY, GAUGE_R, ARC_A0, ARC_A1,
             TRACK_COLOR, width=4)
        _text(draw, x0 + 34 - 6, 2, "E1" if x0 == GAUGE_L_X else "E2", label)

    # Telemetry labels + bar tracks (46 px columns) - only visible metrics.
    for (cx, text), key in zip(TELEMETRY, ("cpu", "gpu", "ram")):
        if not visible.get(key, True):
            continue
        _text(draw, cx - 9, 2, text, label)
        draw.rectangle([cx - 20, 33, cx + 19, 36], fill=BAR_TRACK)

    # MODE caption above the profile name field.
    _text(draw, MODE_XY[0], MODE_XY[1], "MODE", label)


def build(path, metrics=None):
    """Wallpaper (or default gradient) + static chrome -> RGB565 bytes."""
    try:
        if path:
            image = wallpapers.fit_image(Image.open(str(path)))
        else:
            image = _default_background()
    except (OSError, ValueError):
        image = _default_background()
    image = image.convert("RGB")

    draw = ImageDraw.Draw(image)
    _chrome(draw, _accent_rgb(), metrics)
    return wallpapers.to_rgb565(image)
