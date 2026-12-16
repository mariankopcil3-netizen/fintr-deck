# PCB design — Stream Deck keyboard (KiCad 10)

This folder contains the **KiCad hardware project for the Stream Deck-style
keyboard**: the 12-key Cherry MX switch board (3×4 matrix) and its 7-pin
connection header. It is the keyboard/switch-board part of Fintr Deck, created
in **KiCad 10**.

## Files

| File | Description |
|------|-------------|
| [`kicad/KeyPad.kicad_pro`](kicad/KeyPad.kicad_pro) | KiCad 10 project |
| [`kicad/KeyPad.kicad_sch`](kicad/KeyPad.kicad_sch) | Schematic: 12× Cherry MX keyswitch matrix + J1 1×07 2.00 mm header |
| [`kicad/KeyPad.kicad_pcb`](kicad/KeyPad.kicad_pcb) | PCB layout — keyboard plate with 12 switch footprints and 7-pin connector |
| [`kicad/KeyPad-B_Cu.pdf`](kicad/KeyPad-B_Cu.pdf) | Bottom copper layer output (PDF) |
| [`kicad/KeyPad-B_Cu - mirrored.pdf`](kicad/KeyPad-B_Cu%20-%20mirrored.pdf) | Mirrored bottom copper output (PDF, for toner-transfer / etching) |

## What the board does

- **12 mechanical keys** in a 4×3 electrical scan matrix (4 rows × 3 columns,
  no diodes), physically laid out as 3 rows × 4 columns.
- **J1 (Conn_01x07, 2.00 mm pitch)** carries the 7 matrix lines to the main
  controller board (ESP32 DevKit): rows GPIO15 / GPIO2 / GPIO19 / GPIO21 and
  columns GPIO22 / GPIO12 / GPIO13. The firmware scans 4 rows × 3 columns; see
  the main [README](../../README.md) and [wiring diagram](../../docs/wiring.svg).
- Footprint revision V4 matches the 3D-printed enclosure; dimensions and hole
  positions are documented in
  [`../3d_model_fusion360/keypad_v4_dimensions.md`](../3d_model_fusion360/keypad_v4_dimensions.md).

## Opening the project

Open `kicad/KeyPad.kicad_pro` in KiCad 10 (schematic and PCB open together).
The PDF files are generated outputs for quick review or home etching; the
project uses standard KiCad symbol/footprint libraries.

> Status: this is the keyboard switch-board revision of the project. The main
> ESP32/display/encoder carrier board is wired per the wiring diagram; exports
> of that board are not part of this KiCad project yet.
