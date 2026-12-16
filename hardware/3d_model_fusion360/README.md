# Mechanical design (Autodesk Fusion 360)

3D-printable enclosure and printable parts for **Fintr Deck** (Stream Deck-style
macro keypad, revision V4).

![Complete Fintr Deck 3D model](preview.png)

## Complete 3D model — four printable parts

The full enclosure is assembled from **four parts**. All four are included as
STEP exports (same names as the original Fusion 360 components):

| Part | File | Description |
|------|------|-------------|
| Keyboard cover | [`parts/Kryt-klavesnice.step`](parts/Kryt-klavesnice.step) | 91 × 62 × 5 mm top cover with 12 switch cutouts 14.2 × 16.2 mm on 19.05 mm pitch (columns ±9.525 / ±28.575; rows 0 / ±19.2 from matrix center) and 4× M3 holes |
| Encoder cover | [`parts/Kryt-enkodery.step`](parts/Kryt-enkodery.step) | 29.5 × 62 × 6 mm plate with two 14.2 × 26 mm cutouts for the EC11 encoder bodies and 8× M3 holes |
| Enclosure box | [`parts/Krabicka.step`](parts/Krabicka.step) | 120.5 × 94.4 × 20 mm case, 3 mm walls and floor; centered USB-C cutout in the rear wall, ESP32 DevKit cradle with clamp, M2.5 PCB standoffs and M3 heat-set insert bosses |
| Display cover | [`parts/Kryt-display.step`](parts/Kryt-display.step) | Bezel / holder for the 2.25" 76×284 ST7789 IPS display module |

The same geometry is described by the Fusion 360 Python script
[`keypad_v4_case.py`](keypad_v4_case.py) (Utilities → Scripts and Add-Ins → **+**
→ select the script → **Run**; all units are mm, converted internally to cm).
The script builds the case, ESP32 bay, keyboard cover, encoder board, DevKit
clamp and reference PCB/DevKit bodies from the parameters at the top of the
file. The STEP files in `parts/` are ready-to-print exports of the final model.

Detailed dimensional notes (mm): [`keypad_v4_dimensions.md`](keypad_v4_dimensions.md).

## Printing recommendations

| Parameter | Value |
|-----------|-------|
| Material | PLA (cheap, rigid) or PETG (more durable) |
| Layer height | 0.2 mm |
| Infill | 20% (gyroid/grid) |
| Perimeters | 3–4 walls |
| Supports | Only under encoder cutouts / overhangs as needed |
| Tolerance | **0.2 mm** for tabs and snap-fit hinges |

## Assembly

- M2.5/M3 screws into heat-set inserts or tapped plastic
- Glue/screws for the top smoked acrylic/plexiglass window (3 mm)
- Wiring according to [docs/wiring.svg](../../docs/wiring.svg) and
  [docs/technicka-prirucka.md](../../docs/technicka-prirucka.md)
- Stack-up: floor 0–3 mm → PCB standoffs 3–9 mm → PCB 9–10.6 mm → switches up to
  22.2 mm → deck/cover 20–25 mm → keycaps ≈30 mm; encoder board 20–26 mm
