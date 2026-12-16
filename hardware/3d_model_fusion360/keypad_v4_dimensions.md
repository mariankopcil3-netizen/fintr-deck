# Keypad V4 — enclosure dimensional reference (mm)

Based on `KeyPad.kicad_pcb` (revision 9 Dec 2026), the Fusion 360 enclosure
revision and the four STEP exports in [`parts/`](parts/).

## 1. Coordinate system

- **X** = device length (120.5), **Y** = depth (battery/ESP32 bay towards −Y),
  **Z** = height (up, Fusion Z-up).
- **Origin** = center of the top deck. The deck consists of the keyboard cover
  (91 × 62) and the encoder board (29.5 × 62) side by side; their common side is
  **62 mm**.
- Deck split: keyboard cover X −60.25 … 30.75 | encoder board X 30.75 … 60.25.
  Rotating the whole assembly by 180° in the plane swaps encoders/keyboard;
  the USB-C opening stays centered in the rear wall.

## 2. PCB (new revision — KiCad edits)

Switch matrix from KiCad (centers of the 4 mm switch holes): center
**(240.098; 47.080)**, columns ±9.525 / ±28.575 (recommended exact 19.05 pitch;
current spread ≤ 0.18), rows 0 / ±19.2.

| Item | Value |
|------|-------|
| Board | **78 × 61.5 × 1.6** (narrowed from 83.3 × 64.4 so the cover bosses do not hit the board) |
| Edge.Cuts rectangle (KiCad coordinates) | X 201.098 … 279.098, Y 16.33 … 77.83 |
| Mounting holes **4× Ø2.7 (M2.5)** | (±35.5; ±26.5) from matrix center → KiCad (204.598; 20.58), (204.598; 73.58), (275.598; 20.58), (275.598; 73.58) |
| J1 (1×07, 2 mm) — flip-safe position | pads on the X axis: X 234.098 … 246.098 (7 pads, 2 mm pitch), Y 20.68; rotated 180° → top edge, nothing there |
| Change vs. previous file | narrow Edge.Cuts, 4 new holes, move J1 to bottom edge + reroute |

Checks: Ø2.7 holes are ≥ 2.66 mm from the nearest MX pad; J1 pads are ≥ 5.25 mm
from matrix pads and 3.5 mm from the board edge. Corner notches are not needed.

## 3. Enclosure box (print 1× — `parts/Krabicka.step`)

| Feature | Dimension / position |
|---------|----------------------|
| Outer outline | 120.5 × 94.4, wall height 20 (walls 3, floor 3) |
| Inner cavity | X −57.25 … 57.25, Y −57.4 … 31 |
| Front lip (Y 31 … 34) | full height 20, with PCB slot X −54.25 … 24.75, Z 9 … 20 |
| Rear wall (Y −60.4 … −57.4) | height 20, **USB-C cutout X −11 … +11, Z 5 … 15** (cable exits centered on the rear long wall; DevKit connector is at X 0 and the cable bends inside) |
| PCB standoffs (M2.5 heat-set) | 4× Ø5.5, Z 3 … 9, insert Ø3.5 × 4.5 → (−50.25; ±26.5), (20.75; ±26.5) |
| Keyboard cover standoffs (M3 heat-set) | 4× Ø6.2, Z 3 … 20, insert Ø4.2 × 5 → (−57.25; ±28) in front walls, (27.75; ±28) |
| Encoder board standoffs (M3 heat-set) | 8× Ø6.2, Z 3 … 20, insert Ø4.2 × 5 → (34.25; ±28), (56.75; ±28), (34.25; ±6.75), (56.75; ±6.75) |
| Encoder body clearance | EC11 bodies descend to Z 9 … 20, free space below (floor at Z 3) |
| DevKit stop | rib X −4 … −2, Y −31 … −57.4, Z 3 … 6 |
| DevKit clamp bosses | 2× Ø6 → (51.5; −34), (51.5; −55), insert Ø4.2 × 5 |
| DevKit clamp (printed separately) | 8 × 26 × 3, X 47 … 55, Y −57.5 … −31.5, Z 14.2 … 17.2, holes Ø3.4 |

## 4. Keyboard cover (new, clean — replaces Kryt.3mf — `parts/Kryt-klavesnice.step`)

91 × 62 × 5, 12 cutouts **14.2 × 16.2** on exact 19.05 mm pitch (columns
±9.525 / ±28.575, rows 0 / ±19.2 from center), 4× hole **Ø3.2** at (±42.5; ±28).
Fully 180° symmetric (the original Kryt.3mf had rows misaligned by up to
1.5 mm — when the board was flipped, keycaps would rub).

## 5. Encoder board cover (new, clean — replaces Ekoder dublle — `parts/Kryt-enkodery.step`)

29.5 × 62 × 6, two cutouts **14.2 × 26** for EC11 bodies at (X 0, Y ±15.5),
8× hole **Ø3.5** at (±11.5; ±28) and (±11.5; ±6.75). Fully 180° symmetric —
the original board had holes on one side only.

## 6. ESP32 DevKit (25.4 × 48.3)

- Sits in the **rear bay** (Y −31.8 … −57.2), X 0 … 48.3, USB-C edge exactly at
  **X 0** (center of the rear wall) → after rotating the assembly, USB-C stays
  centered.
- Held by the stop rib + clamp screwed onto 2 bosses. Wires are soldered on the
  top pins and routed above the DevKit (Z ≤ 17) under the rear deck edge
  (Y −31) to J1.

## 7. Vertical stack

floor 0 … 3 → PCB standoffs 3 … 9 → PCB 9 … 10.6 → switches up to 22.2 → deck
(cover) 20 … 25, keycaps ≈ 30 → encoder board 20 … 26.

## 8. Tolerances / notes

- Clearance around the PCB 0.25–0.4 mm, around the DevKit 0.2–1 mm, keycap in
  cutout ≈ 1 mm.
- Fusion script: `keypad_v4_case.py` (same folder) generates the box, both
  plates and reference PCB/DevKit bodies.
- Display cover: `parts/Kryt-display.step` is the printable bezel/holder for the
  2.25" 76×284 ST7789 display module; the front lip top face (Z 20, Y 31 … 34)
  is prepared as the mounting surface.
