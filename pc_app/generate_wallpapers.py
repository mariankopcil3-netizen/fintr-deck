"""Generate the 7 pixel-art wallpapers onto a 142x38 grid, upscale 2x NEAREST
to 284x76 and export PNG + RGB565 .bin into assets/wallpapers/.

Usage:  python generate_wallpapers.py
"""

import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance

GRID_W, GRID_H = 142, 38
SCALE = 2
OUT = Path(__file__).resolve().parent / "assets" / "wallpapers"

SEEDS = {
    "forest": 11, "plains": 22, "space": 33, "amethyst_cave": 44,
    "sunset_mesa": 55, "deep_ocean": 66, "night_city": 77,
}


def _vgrad(px, y0, y1, c0, c1, x0=0, x1=GRID_W):
    for y in range(y0, y1):
        t = (y - y0) / max(1, y1 - y0 - 1)
        row = tuple(int(c0[i] + (c1[i] - c0[i]) * t) for i in range(3))
        for x in range(x0, x1):
            px[x, y] = row


def _stars(draw, rng, count, y_max, colors):
    for _ in range(count):
        x, y = rng.randrange(GRID_W), rng.randrange(1, y_max)
        draw.point((x, y), fill=rng.choice(colors))


def _trees(draw, rng, base, h_lo, h_hi, color):
    x = -4
    while x < GRID_W + 3:
        th = rng.randint(h_lo, h_hi)
        tw = rng.randint(3, 6)
        for row in range(th):
            y = base - row
            spread = max(1, int(tw * row / th))
            draw.line([(x - spread, y), (x + spread, y)], fill=color)
        x += tw + rng.randint(1, 4)


def forest(rng):
    img = Image.new("RGB", (GRID_W, GRID_H))
    px = img.load()
    draw = ImageDraw.Draw(img)
    _vgrad(px, 0, 26, (4, 18, 20), (2, 9, 12))
    _stars(draw, rng, 14, 14, ((52, 88, 84), (36, 66, 66)))
    _trees(draw, rng, 28, 7, 12, (7, 34, 30))
    _trees(draw, rng, 33, 9, 15, (4, 25, 23))
    _trees(draw, rng, 38, 11, 17, (2, 16, 14))
    for _ in range(16):                       # fireflies
        x, y = rng.randrange(GRID_W), rng.randrange(17, 35)
        draw.point((x, y), fill=rng.choice(
            ((168, 255, 110), (118, 216, 88), (210, 255, 150))))
    return img


def plains(rng):
    img = Image.new("RGB", (GRID_W, GRID_H))
    px = img.load()
    draw = ImageDraw.Draw(img)
    _vgrad(px, 0, 26, (6, 7, 18), (10, 12, 28))
    _stars(draw, rng, 42, 22, ((214, 218, 240), (150, 160, 210),
                               (110, 120, 170)))
    for dy in range(-3, 4):                   # moon
        for dx in range(-3, 4):
            if dx * dx + dy * dy <= 8:
                draw.point((121 + dx, 11 + dy), fill=(216, 220, 190))
    draw.point((120, 10), fill=(180, 184, 158))
    hills = ((27, (14, 16, 34)), (31, (9, 10, 24)))
    for base, color in hills:
        y = base
        x = 0
        while x < GRID_W:
            step = rng.randint(3, 9)
            draw.line([(x, y), (x + step, y)], fill=color)
            if rng.random() < 0.6:
                y += rng.choice((-1, 0, 1))
                y = max(24, min(base + 2, y))
            x += step
    _vgrad(px, 33, 38, (10, 26, 12), (24, 17, 12))
    for _ in range(30):                       # grass tufts
        x, y = rng.randrange(GRID_W), rng.randrange(30, 34)
        draw.line([(x, y), (x, y + 2)], fill=(16, 38, 18))
    for _ in range(9):                        # flowers
        x, y = rng.randrange(GRID_W), rng.randrange(30, 34)
        draw.point((x, y), fill=rng.choice(((206, 96, 140), (222, 182, 64),
                                            (150, 190, 240))))
    return img


def space(rng):
    img = Image.new("RGB", (GRID_W, GRID_H))
    px = img.load()
    draw = ImageDraw.Draw(img)
    _vgrad(px, 0, GRID_H, (5, 4, 16), (16, 12, 34))
    for _ in range(9):                        # nebula wisps
        cx, cy = rng.randrange(20, GRID_W - 20), rng.randrange(8, 30)
        color = rng.choice(((44, 28, 92), (28, 34, 96), (56, 26, 84)))
        for _ in range(rng.randint(4, 8)):
            dx, dy = rng.randint(-4, 4), rng.randint(-3, 3)
            draw.point((cx + dx, cy + dy), fill=color)
    _stars(draw, rng, 74, 36, ((226, 230, 255), (168, 176, 224),
                               (118, 128, 184)))
    cx, cy, r = 119, 29, 6                    # ringed planet, bottom-right
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r:
                shade = (92, 62, 152) if dx < 2 else (62, 40, 112)
                draw.point((cx + dx, cy + dy), fill=shade)
    for x in range(cx - 12, cx + 13):         # ring
        y = 29 + (x - cx) // 4
        if 0 <= x < GRID_W and abs(x - cx) > 3:
            draw.point((x, y), fill=(172, 150, 200))
    return img


def _spike(draw, rng, x, base, up, lo, hi, colors):
    length = rng.randint(lo, hi)
    color = rng.choice(colors)
    for row in range(length):
        y = base - row if up else base + row
        spread = max(0, int(2.2 * (1 - row / length)))
        draw.line([(x - spread, y), (x + spread, y)], fill=color)


def amethyst_cave(rng):
    img = Image.new("RGB", (GRID_W, GRID_H))
    px = img.load()
    draw = ImageDraw.Draw(img)
    _vgrad(px, 0, GRID_H, (10, 6, 16), (6, 4, 12))
    for x in range(-2, GRID_W, 8):            # stalactites
        _spike(draw, rng, x + rng.randint(-1, 1), 8, True, 4, 12,
               ((20, 13, 34), (26, 17, 42), (16, 10, 28)))
    for x in range(2, GRID_W, 11):            # stalagmites
        _spike(draw, rng, x + rng.randint(-1, 1), 37, False, 3, 9,
               ((22, 14, 36), (18, 11, 30)))
    crystal = ((186, 110, 255), (96, 224, 236), (214, 156, 255))
    halo = ((64, 32, 96), (26, 64, 88), (84, 52, 120))
    for _ in range(10):                       # glowing crystal clusters
        cx, cy = rng.randrange(6, GRID_W - 6), rng.randrange(22, 36)
        color = rng.choice(crystal)
        glow = halo[crystal.index(color)]
        for _ in range(rng.randint(2, 5)):
            dx, dy = rng.randint(-4, 4), rng.randint(-2, 3)
            draw.point((cx + dx, cy + dy), fill=glow)
        draw.point((cx, cy), fill=color)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            draw.point((cx + dx, cy + dy), fill=glow)
    return img


def sunset_mesa(rng):
    img = Image.new("RGB", (GRID_W, GRID_H))
    px = img.load()
    draw = ImageDraw.Draw(img)
    _vgrad(px, 0, 22, (20, 8, 22), (52, 20, 28))
    _vgrad(px, 22, 27, (70, 28, 30), (140, 54, 40))
    _stars(draw, rng, 10, 10, ((90, 52, 70), (120, 64, 74)))
    for dy in range(-5, 6):                   # low sun, left of the E1 ring
        for dx in range(-5, 6):
            if dx * dx + dy * dy <= 22:
                draw.point((23 + dx, 26 + dy - 2), fill=(226, 118, 58))
    layers = ((27, (48, 18, 20)), (32, (30, 10, 14)), (36, (16, 5, 8)))
    for base, color in layers:
        y = base
        x = 0
        while x < GRID_W:
            step = rng.randint(4, 10)
            draw.line([(x, y), (x + step, y)], fill=color)
            if rng.random() < 0.7:
                y += rng.choice((-1, 0, 1))
                y = max(base - 2, min(base + 2, y))
            x += step
    return img


def deep_ocean(rng):
    img = Image.new("RGB", (GRID_W, GRID_H))
    px = img.load()
    draw = ImageDraw.Draw(img)
    _vgrad(px, 0, GRID_H, (5, 14, 34), (2, 5, 14))
    for _ in range(7):                        # light rays
        x0 = rng.randrange(6, GRID_W - 6)
        drift = rng.choice((-1, 0, 1))
        for y in range(2, 30):
            x = x0 + (y * drift) // 30
            if y % 2 == 0:
                draw.line([(x, y), (x + rng.randint(1, 2), y)],
                          fill=(14, 32, 64))
    for _ in range(9):                        # bubbles
        x, y = rng.randrange(GRID_W), rng.randrange(8, 26)
        draw.point((x, y), fill=(104, 164, 214))
    for x in range(0, GRID_W, 5):             # coral / algae silhouettes
        kind = rng.random()
        base = 37
        height = rng.randint(3, 7)
        color = (2, 10, 20) if kind < 0.6 else (3, 14, 24)
        for row in range(height):
            y = base - row
            spread = 0 if row == height - 1 else 1
            draw.line([(x - spread, y), (x + spread + 1, y)], fill=color)
    return img


def night_city(rng):
    img = Image.new("RGB", (GRID_W, GRID_H))
    px = img.load()
    draw = ImageDraw.Draw(img)
    _vgrad(px, 0, 26, (7, 7, 16), (12, 10, 24))
    _stars(draw, rng, 26, 16, ((190, 196, 230), (130, 136, 180)))
    x = -2
    while x < GRID_W:
        w = rng.randint(6, 12)
        top = rng.randint(14, 24)
        color = rng.choice(((11, 11, 24), (15, 13, 30)))
        draw.rectangle([x, top, x + w, 38], fill=color)
        for _ in range(rng.randint(2, 6)):    # lit windows
            wx = rng.randrange(x + 1, max(x + 2, x + w - 1))
            wy = rng.randrange(top + 2, min(35, 37))
            draw.point((wx, wy), fill=rng.choice(((238, 198, 92),
                                                  (178, 122, 238))))
        x += w + rng.randint(0, 2)
    draw.line([(0, 37), (GRID_W, 37)], fill=(6, 6, 12))
    return img


SCENES = {
    "forest": forest, "plains": plains, "space": space,
    "amethyst_cave": amethyst_cave, "sunset_mesa": sunset_mesa,
    "deep_ocean": deep_ocean, "night_city": night_city,
}


def main():
    import wallpapers                      # reuse the RGB565 pipeline
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in SCENES.items():
        small = fn(random.Random(SEEDS[name]))
        # Mild lift so the PC preview already hints at the boosted TFT output.
        small = ImageEnhance.Brightness(small).enhance(1.10)
        small = ImageEnhance.Contrast(small).enhance(1.05)
        big = small.resize((GRID_W * SCALE, GRID_H * SCALE), Image.NEAREST)
        png = OUT / ("%s.png" % name)
        big.save(png)
        wallpapers.convert(png)
        print("generated", png.name)


if __name__ == "__main__":
    main()
