# Fintr Deck

A DIY Stream Deck-style macro keypad: **12 mechanical keys**, **two rotary
encoders**, a wide **2.25" IPS display** and a dark desktop console. Keys are
remapped by drag & drop in the app — no firmware reflashing required.

The **firmware** runs on an ESP32 (Arduino / PlatformIO) and the **console** is
written in Python (PySide6). The display content, wallpapers and telemetry are
sent over USB.

![Fintr Deck — PC console](docs/images/app-main.png)

## Quick start (download and run)

1. **Download** the [latest release](../../releases/latest):
   - **`FintrDeck-Setup-1.5.0.exe`** — recommended installer (Windows 10/11 x64,
     per-user, no admin required). It creates Desktop and Start menu shortcuts,
     adds **Flash firmware (ESP32)** and an uninstaller.
   - `FintrDeck.zip` — portable version (extract and run `FintrDeck.exe`).
2. **Run the app.** Without a connected board it starts in simulation mode and
   launches the interactive tour automatically.
3. **Flash the firmware** (first use or after a board swap): connect the ESP32
   over USB and run `flash_firmware.bat` (installed folder / Start menu; it
   finds the port and installs esptool if needed — Python 3 is required).
   Manual command:
   ```powershell
   python -m esptool --chip esp32 --port COM7 --baud 460800 write-flash -z 0x0 firmware.bin
   ```
   (older esptool: `write_flash`).
4. **Connect and bind:** the console finds the board automatically on **any COM
   port** (`LIVE`). In **Settings → Key calibration** walk through the 4×3 matrix
   (or use **Quick keymap fix → Rows 1↔3 / Columns 1↔4** if only the outer
   rows/columns are swapped) and drag apps from the library onto keys.

Full instructions and troubleshooting: [`docs/START_HERE.txt`](docs/START_HERE.txt).

![Fintr Deck — interactive tour](docs/images/app-tour.png)

## Features

### 12 mechanical keys (4×3 matrix)
- **Launch apps** — scans installed Windows programs and extracts their icons;
  click = launch/focus, drag & drop = assign to a key
- **Hotkey Recorder** — click and record a key combination
- **Media keys** — play/stop/next/prev/volume/mute
- **3 profiles** (EDIT / MEDIA / CODE) — switched from the app; key presses flash
  in the console with a smooth fade-out
- **Keymap calibration** — built-in wizard teaches the firmware the physical
  key layout (stored in the ESP32 NVS)
- **Quick keymap fix** — one-click `Rows 1↔3`, `Columns 1↔4` and `Default`
  presets; the keymap is stored in the ESP32 NVS **and** in the app config
  (`keymap` in `bindings.json`) and re-sent on every connection, so it survives
  reflashing, board swaps and reinstalls

### 2.25" IPS display ST7789 (284×76 px)
- **Live CPU / GPU / RAM telemetry** (1 Hz) — NVIDIA via NVML, AMD and iGPU via
  Windows PDH, no administrator rights required
- **CPU / GPU / RAM indicators can be turned off individually** in
  **Settings → Display indicators**; hidden indicators disappear from both the
  physical display and the app preview (firmware v6 skips those columns)
- **Firmware v6 HUD** — E1/E2 arc gauges on the left/right, three telemetry
  columns in the middle, active profile and connection status; only dynamic
  values are redrawn via dirty rects, so the panel does not flicker
- **Wallpapers** — 3 dynamic wallpapers (Sunrise / Fade / Dual Glow) recalculated
  from the theme accent, 7 pixel-art presets (Forest, Plains, Space, Amethyst
  Cave, Sunset Mesa, Deep Ocean, Night City) and custom images (284×76, RGB565
  with TFT boost for real-panel readability)
- the whole **design frame** (wallpaper + static graphics) is rendered by the PC
  app; the firmware draws only the changing values

### 2× EC11 rotary encoders
- **E1** — native Windows system volume + mute on push
- **E2** — fully configurable: volume/mute for a specific app (drag & drop from
  the library), scroll, zoom or custom hotkey (separate for left, right and push)

### PC console (Fintr Deck)
- dark design with customizable accent color (presets + custom color, the accent
  is mirrored to the device display)
- **interactive product tour** (auto-starts on first launch, can be replayed
  from Settings)
- **automatic COM port detection with a real `VER:` handshake on any COM port**
  (including unknown USB-serial bridges; survives COM number changes and board
  swaps), manual port selection in Settings, auto-reconnect
- simulation mode (clickable keys + encoders without hardware), serial terminal,
  live display preview

## Hardware

### 3D model and enclosure (Autodesk Fusion 360)

![Fintr Deck — complete 3D model](docs/images/3d-model.png)

The complete 3D-printed enclosure consists of **four parts**:

| Part (Fusion / STEP file) | Description |
|---------------------------|-------------|
| [`Kryt-klavesnice.step`](hardware/3d_model_fusion360/parts/Kryt-klavesnice.step) | Keyboard top cover: 91 × 62 × 5 mm, 12 switch cutouts 14.2 × 16.2 mm on 19.05 mm pitch |
| [`Kryt-enkodery.step`](hardware/3d_model_fusion360/parts/Kryt-enkodery.step) | Encoder cover/plate: 29.5 × 62 × 6 mm, two EC11 cutouts 14.2 × 26 mm |
| [`Krabicka.step`](hardware/3d_model_fusion360/parts/Krabicka.step) | Main enclosure: 120.5 × 94.4 × 20 mm, 3 mm walls, USB-C cutout, ESP32 cradle and heat-set standoffs |
| [`Kryt-display.step`](hardware/3d_model_fusion360/parts/Kryt-display.step) | Display cover/holder for the 2.25" 76×284 ST7789 module |

More details, print settings and dimensions:
[`hardware/3d_model_fusion360/`](hardware/3d_model_fusion360/README.md)

### PCB design (KiCad)

The hardware design is a **Stream Deck-style keyboard** created in **KiCad 10**:
12 × Cherry MX keyswitch footprints in a 3×4 matrix and a 7-pin 2.00 mm J1 header
that carries the 4 matrix rows + 3 columns to the controller board.

- KiCad project: [`hardware/pcb/kicad/KeyPad.kicad_pro`](hardware/pcb/kicad/KeyPad.kicad_pro)
  (`KeyPad.kicad_sch`, `KeyPad.kicad_pcb`)
- PCB output PDFs: [`KeyPad-B_Cu.pdf`](hardware/pcb/kicad/KeyPad-B_Cu.pdf) and
  [`KeyPad-B_Cu - mirrored.pdf`](hardware/pcb/kicad/KeyPad-B_Cu%20-%20mirrored.pdf)
- Overview: [`hardware/pcb/README.md`](hardware/pcb/README.md)

### Bill of materials (BOM)

| Component | Qty |
|-----------|-----|
| ESP32 DevKit v1 (30 pins) | 1 |
| ST7789 2.25" IPS 76×284 | 1 |
| EC11 encoder with push button | 2 |
| Mechanical switches (MX compatible) | 12 |
| 1u keycaps | 12 |
| 3D-printed enclosure + 3 mm smoked acrylic | 1 |
| M2.5/M3 screws, jumper wires, breadboard (or PCB) | as needed |

### GPIO pinout (ESP32 DevKit v1)

Diagram: [docs/wiring.svg](docs/wiring.svg)

| Function | GPIO | Note |
|----------|------|------|
| ST7789 SDA (MOSI) | 23 | hardware VSPI |
| ST7789 SCL (SCLK) | 18 | |
| ST7789 CS | 5 | |
| ST7789 DC | 16 | |
| ST7789 RST | 4 | |
| ST7789 BLK (backlight) | 17 | active LOW |
| Matrix — rows | 15, **2**, 19, 21 | outputs (onboard LED on GPIO2 stays low) |
| Matrix — columns | 22, **12**, 13 | inputs with internal pull-up |
| Encoder E1 — CLK / DT / SW | 32 / 33 / 25 | master volume |
| Encoder E2 — CLK / DT / SW | 26 / 27 / 14 | configurable |

Power the display from **3V3** (not 5 V). All pins use 3.3 V logic.

> ⚠️ GPIO12 is a strapping pin (MTDI). With a pull-up at boot the board may set
> flash voltage to 1.8 V. It works on the tested build, but if the board does
> not boot, move GPIO12 (matrix calibration handles the remapping).

## Build from source

### PC console

On Windows, run `setup.ps1` — it creates `.venv`, installs the dependencies and
launches the app:

```powershell
powershell -ExecutionPolicy Bypass -File setup.ps1
```

Or manually:

```powershell
python -m pip install -r pc_app/requirements.txt
python pc_app/main.py               # auto-detect port + auto-connect
python pc_app/main.py --dry-run     # only log actions
```

Build the release bundle (app + firmware + flasher + quick start):

```powershell
python pc_app/build_release.py      # -> dist/FintrDeck.zip
```

### Hardware test (keys + encoders)

```powershell
python tools\hw_shell_test.py COM7   # or double-click tools\hw_test.bat
```

The test guides you through all 12 keys and both encoders (rotation + push)
with timed prompts and prints a PASS/FAIL table. Close FintrDeck while testing.

### Firmware

Open the [`firmware/`](firmware/) folder in VS Code (PlatformIO project) or use
the command line:

```powershell
cd firmware
pio run                 # build
pio run -t upload       # flash over USB
pio device monitor -b 115200
```

Export firmware into `firmware/release/` (merged full image + MD5, optional
upload):

```powershell
powershell -ExecutionPolicy Bypass -File firmware/export_firmware.ps1
```

### Wokwi simulation

The project includes a custom Wokwi chip emulating the ST7789 76×284 display
(SPI, RGB565, MADCTL), so the display and firmware can be developed without a
real panel:

1. `pio run` in `firmware/`
2. VS Code → command `Wokwi: Start Simulator` with `firmware/` open

Details: [docs/technicka-prirucka.md](docs/technicka-prirucka.md) (Czech
technical manual; browser translation works well).

## Repository structure

```
setup.ps1                     one-click source setup (.venv + deps + run)
pc_app/                       PC console (Python + PySide6)
  main.py                     entry point
  build_release.py            PyInstaller build -> dist/FintrDeck.zip
  flash_firmware.ps1/.bat     firmware flasher (auto port, installs esptool)
  generate_wallpapers.py      generator for the 7 pixel-art wallpapers
  bindings.example.json       default bindings
firmware/                     PlatformIO project (ESP32)
  src/main.cpp                firmware (matrix, encoders, ST7789, protocol)
  chips/                      custom Wokwi display chip (C -> WASM)
  diagram.json, wokwi.toml    Wokwi simulation
  export_firmware.ps1         export firmware.bin for releases
hardware/
  3d_model_fusion360/         Fusion 360 script, STEP parts, dimensions, print settings
  pcb/                        KiCad 10 Stream Deck keyboard project + PDF outputs
docs/                         technical manual, quick start, wiring diagram, screenshots
tools/                        helpers (icon generator, hardware tests, firmware merge, encoder test)
installer/                    Inno Setup script (FintrDeck.iss)
```

## User data

`pc_app/bindings.json` is created automatically (see
[bindings.example.json](pc_app/bindings.example.json)); it is never committed.
The installed app stores it in `%APPDATA%\KeypadApp\` (`bindings.json`,
`manual_apps.json`, wallpaper cache). No telemetry, ads, auto-update or network
transfer: the app only launches apps/URLs that you assign to it. See
[docs/SECURITY.md](docs/SECURITY.md).

## License

MIT — see [LICENSE](LICENSE).
