# Fintr Deck

A DIY Stream Deck-style macro keypad: 12 mechanical keys, two rotary encoders and a 2.25" IPS display, driven by an ESP32 and a small Windows app.

![Fintr Deck desktop console](docs/images/app-main.png)

The firmware runs on an ESP32 (Arduino / PlatformIO). The desktop console is written in Python with PySide6 and talks to the board over USB. Key bindings, wallpapers and telemetry live on the PC, so changing what a key does never requires reflashing the firmware.

## Download and run

Everything you need is on the [latest release](../../releases/latest) page:

- **`FintrDeck-Setup-1.5.0.exe`** — recommended. Installs for the current user only (no admin prompt), creates Desktop and Start menu shortcuts, adds **Flash firmware (ESP32)** and an uninstaller.
- **`FintrDeck.zip`** — portable copy. Extract it anywhere and run `FintrDeck.exe`.
- **`fintr-deck-firmware-v6-20261215.bin`** — full firmware image. The flasher in the bundle already contains it.

First run:

1. Start `FintrDeck.exe`. With no board connected the app opens in simulation mode and starts the built-in tour.
2. Connect the ESP32 over USB and run `flash_firmware.bat` from the installed folder or Start menu. It finds the port and installs esptool if needed. Python 3 must be installed.
   By hand: `python -m esptool --chip esp32 --port COM7 --baud 460800 write-flash -z 0x0 firmware.bin`
3. Start the app again. It probes the ports and connects to the board automatically, whatever COM number Windows gave it.
4. In **Settings → Key calibration**, press the keys in the order shown. If only the top and bottom rows (or the outer columns) come out swapped, use **Quick keymap fix** instead. The keymap is saved in the ESP32 and in the app config, and is sent again after every reconnect.
5. Drag an app from the library onto a key. Bindings are saved immediately.

`docs/START_HERE.txt` in the release bundle has the same steps plus troubleshooting.

## Features

**Keys**
- 4×3 matrix of 12 mechanical switches, 3 profiles (EDIT / MEDIA / CODE)
- App library scanned from Windows with icons; click launches or focuses an app, drag & drop assigns it
- Hotkey recorder, media keys and text actions
- **Numpad mode**: the third tab in Device preview overlays the 3×4 grid with a PC numpad (7 8 9 − / 4 5 6 + / 1 2 3 Enter) and sends real numpad scancodes / virtual keys (`VK_NUMPAD0`–`VK_NUMPAD9`, `VK_SUBTRACT`, `VK_ADD`, Numpad Enter) for CAD apps. long press (> 400 ms) gives `/` on `−`, `*` on `+` and `0` on `1` (badges on the keys), and `0` is also on the E2 push; profiles and macros stay untouched, and the device display shows `NUMPAD`
- Keymap calibration wizard and quick fixes for swapped rows or columns

**Display**
- 2.25" ST7789 IPS panel, 284×76 px, driven over SPI
- Live CPU, GPU and RAM usage at 1 Hz (NVIDIA through NVML, AMD and iGPU through Windows PDH; no admin rights needed)
- Each telemetry indicator (CPU / GPU / RAM) can be turned off in **Settings → Display indicators**. Hidden indicators are removed from the device display and from the app preview
- Firmware v6 draws only the values that change, so the display does not flicker; firmware v8 switches the MODE field to `NUMPAD` while Numpad mode is active
- Three dynamic wallpapers that follow the accent colour, seven pixel-art presets and custom images (284×76 RGB565)

**Encoders**
- E1 controls Windows system volume; push toggles mute
- E2 can control an app's volume or mute (drop an app from the library onto the E2 card), scroll, zoom, or send custom hotkeys for left turn, right turn and push

**App**
- Dark UI with accent presets and a custom accent colour; the accent is mirrored to the device
- Interactive tour, simulation mode, serial terminal and live display preview
- Automatic port detection verifies the connection with a `VER:` handshake, so an unknown USB-serial chip or a different COM number is not a problem

## 3D enclosure and KiCad hardware

![Complete Fintr Deck 3D model](docs/images/3d-model.png)

The enclosure is modelled in Autodesk Fusion 360 and consists of four printable parts:

| Part | File | What it is |
|------|------|------------|
| Keyboard cover | `Kryt-klavesnice.step` | 91 × 62 × 5 mm plate with 12 switch cutouts on 19.05 mm pitch |
| Encoder cover | `Kryt-enkodery.step` | 29.5 × 62 × 6 mm plate with two EC11 cutouts |
| Enclosure | `Krabicka.step` | 120.5 × 94.4 × 20 mm box with USB-C opening, ESP32 bay and heat-set insert bosses |
| Display cover | `Kryt-display.step` | Bezel/holder for the 2.25" ST7789 display |

The STEP files are in [`hardware/3d_model_fusion360/parts/`](hardware/3d_model_fusion360/parts/). Print settings, dimensions and assembly notes are in [`hardware/3d_model_fusion360/README.md`](hardware/3d_model_fusion360/README.md).

The keyboard board is designed in **KiCad 10**: 12 Cherry MX switch footprints in a 3×4 matrix and a 7-pin 2.00 mm header (`J1`) for the controller. The project and PDF outputs are in [`hardware/pcb/kicad/`](hardware/pcb/kicad/):

- [`KeyPad.kicad_pro`](hardware/pcb/kicad/KeyPad.kicad_pro) with schematic and PCB
- [`KeyPad-B_Cu.pdf`](hardware/pcb/kicad/KeyPad-B_Cu.pdf) — bottom copper layer
- [`KeyPad-B_Cu - mirrored.pdf`](hardware/pcb/kicad/KeyPad-B_Cu%20-%20mirrored.pdf) — mirrored for home etching

More about the KiCad design: [`hardware/pcb/README.md`](hardware/pcb/README.md).

## Bill of materials

| Part | Qty |
|------|-----|
| ESP32 DevKit v1, 30 pins | 1 |
| ST7789 2.25" IPS, 76×284 | 1 |
| EC11 encoder with push button | 2 |
| MX-compatible mechanical switches | 12 |
| 1u keycaps | 12 |
| 3D-printed enclosure + 3 mm smoked acrylic | 1 |
| M2.5/M3 screws, wires, breadboard or PCB | as needed |

## Pinout (ESP32 DevKit v1)

Wiring diagram: [`docs/wiring.svg`](docs/wiring.svg)

| Function | GPIO | Note |
|----------|------|------|
| ST7789 SDA (MOSI) | 23 | hardware VSPI |
| ST7789 SCL (SCLK) | 18 | |
| ST7789 CS | 5 | |
| ST7789 DC | 16 | |
| ST7789 RST | 4 | |
| ST7789 BLK | 17 | backlight, active LOW |
| Matrix rows | 15, 2, 19, 21 | outputs |
| Matrix columns | 22, 12, 13 | inputs with internal pull-up |
| E1 CLK / DT / SW | 32 / 33 / 25 | system volume |
| E2 CLK / DT / SW | 26 / 27 / 14 | configurable |

Power the display from 3V3, not 5 V. All pins use 3.3 V logic.

GPIO12 is a strapping pin. With a pull-up at boot it can set the flash voltage to 1.8 V. It works on the tested boards, but if a board refuses to boot, move the wire from GPIO12; the keymap calibration handles the new pin.

## Build from source

**Console**

```powershell
powershell -ExecutionPolicy Bypass -File setup.ps1   # .venv + dependencies + launch
```

Or manually:

```powershell
python -m pip install -r pc_app/requirements.txt
python pc_app/main.py               # auto-detect port and connect
python pc_app/main.py --dry-run     # log actions only
```

Build the release bundle (app + firmware + flasher + quick start):

```powershell
python pc_app/build_release.py      # -> dist/FintrDeck.zip
```

**Hardware test**

```powershell
python tools\hw_shell_test.py COM7   # or double-click tools\hw_test.bat
```

The test prompts for all 12 keys and both encoders (rotation and push), then prints a PASS/FAIL table. Close FintrDeck before running it.

**Firmware**

Open [`firmware/`](firmware/) in VS Code (PlatformIO) or run:

```powershell
cd firmware
pio run                 # build
pio run -t upload       # flash over USB
pio device monitor -b 115200
```

Export to `firmware/release/` (merged full image + MD5):

```powershell
powershell -ExecutionPolicy Bypass -File firmware/export_firmware.ps1
```

**Wokwi**

The repository includes a custom Wokwi chip for the ST7789 76×284 panel, so the firmware can be tested without real hardware. Run `pio run` in `firmware/`, then start `Wokwi: Start Simulator` in VS Code with that folder open. The Czech technical manual [`docs/technicka-prirucka.md`](docs/technicka-prirucka.md) covers the protocol, build and troubleshooting.

## Repository layout

```
setup.ps1                  one-click source setup
pc_app/                    desktop console (Python + PySide6)
  main.py                  entry point
  build_release.py         PyInstaller build -> dist/FintrDeck.zip
  flash_firmware.ps1/.bat  firmware flasher (finds port, installs esptool)
  generate_wallpapers.py   pixel-art wallpaper generator
  bindings.example.json    default bindings
firmware/                  PlatformIO project (ESP32)
  src/main.cpp             matrix, encoders, display, serial protocol
  chips/                   custom Wokwi ST7789 chip (C -> WASM)
  export_firmware.ps1      exports the merged firmware image
hardware/
  3d_model_fusion360/      Fusion 360 script, four STEP parts, dimensions, preview
  pcb/                     KiCad 10 Stream Deck keyboard project + PDF outputs
docs/                      technical manual, quick start, wiring, screenshots
tools/                     icon generator, hardware test, firmware merge, encoder test
installer/                 Inno Setup script
```

## Data and privacy

The installed app keeps its files in `%APPDATA%\KeypadApp\`: `bindings.json`, optional `manual_apps.json` and the wallpaper cache. The portable build keeps `bindings.json` next to the executable. There is no telemetry, advertising, auto-update or remote logging; the app only starts programs and URLs you assign to keys. Details in [`docs/SECURITY.md`](docs/SECURITY.md).

## License

MIT. See [`LICENSE`](LICENSE).
