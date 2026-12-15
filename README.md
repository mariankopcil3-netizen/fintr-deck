# Fintr Deck

DIY makro keypad ve stylu Stream Deck — 12 mechanických kláves, dvojice
rotačních enkodérů, širokoúhlý IPS displej a desktopová konzole s přehledným
tmavým designem. Klávesy se přemapovávají v aplikaci tažením — bez
přeflashování firmwaru.

**Firmware** jede na ESP32 (Arduino / PlatformIO), **konzole** je napsaná v
Pythonu (PySide6). Obsah displeje, tapety a telemetrie se přenáší po USB.

![Fintr Deck — PC konzole](docs/images/app-main.png)

## Rychlý start

1. **Stáhni** [nejnovější release](../../releases/latest):
   - **`FintrDeck-Setup-1.5.0.exe`** — doporučený instalátor (Windows 10/11 x64,
     bez admina, jen pro aktuálního uživatele). Vytvoří zástupce na ploše
     a v Start menu, přidá „Flash firmware (ESP32)“ i odinstalátor.
   - `FintrDeck.zip` — přenosná verze bez instalace (stačí rozbalit a spustit
     `FintrDeck.exe`).
2. Spusť aplikaci. Bez připojené desky naskočí simulace a sám se spustí
   interaktivní průvodce.
3. **Nahraj firmware** (jen při prvním zapojení desky): připoj ESP32 přes USB
   a spusť `flash_firmware.bat` (v instalační složce / Start menu; port najde
   sám, chybějící esptool doinstaluje; stačí Python 3). Firmware jde i ručně:
   ```powershell
   python -m esptool --chip esp32 --port COM7 --baud 460800 write-flash -z 0x0 firmware.bin
   ```
   (starší esptool: `write_flash`).
4. **Připoj a binduj**: konzole sama najde COM port (`LIVE`), v
   **Nastavení → Kalibrace kláves** projdi matici 4×3 (nebo použij „Rychlou opravu mapy“,
   když nesedí krajní řady/sloupce) a přetáhni aplikace z knihovny na klávesy.

Podrobný postup a řešení potíží je v [`docs/START_HERE.txt`](docs/START_HERE.txt)
(stejný soubor je i v instalátoru a zipu).

## Soukromí a bezpečnost

- Aplikace **nemá žádnou telemetrii, reklamy, auto-update ani odesílání dat**.
  Mimo PC spouští jen aplikace/URL, které jí sami přiřadíte.
- Všechna uživatelská data (`bindings.json`, cache tapet) jsou lokálně
  v `%APPDATA%\KeypadApp`; do repa ani release balíčků nepatří.
- Release artefakty procházejí automatickým auditním skriptem
  `tools/audit_bundle.py` (kontrola osobních cest, tokenů a uživatelských
  souborů uvnitř balíčku). Detaily: [docs/SECURITY.md](docs/SECURITY.md).
- Instalátor je per-user (bez UAC), instaluje do
  `%LOCALAPPDATA%\Programs\FintrDeck`; odinstalace uživatelská data nesmaže.

Interaktivní průvodce (spustí se sám při prvním spuštění, znovu v Nastavení):

![Fintr Deck — interaktivní průvodce](docs/images/app-tour.png)

## Funkce

### 12 mechanických kláves (matice 4×3)
- **Spouštění aplikací** — automatická detekce nainstalovaných programů
  ve Windows včetně extrakce ikon; klik = spustit/focus, drag & drop =
  přiřazení ke klávese
- **Hotkey Recorder** — klikni a nahravej klávesovou zkratku
- **Mediální klávesy** — play/stop/next/prev/volume/mute
- **3 profily** (EDIT / MEDIA / CODE) — přepínání z aplikace; stisk klávesy se
  v konzoli rozsvítí s plynulým fade-outem
- **Kalibrace matice** — vestavěný průvodce naučí firmware fyzické rozložení
  tlačítek (mapa se ukládá do NVS v ESP32)
- **Záložní oprava mapy** — v Nastavení jsou rychlé opravy „Řádky 1↔3“,
  „Sloupce 1↔4“ a „Výchozí“: mapa se pošle do ESP (NVS) i uloží do appky
  a po připojení se automaticky obnoví (přežije i přeflashování či výměnu desky)

### Širokoúhlý 2.25" IPS displej ST7789 (284×76 px)
- **Živá telemetrie CPU / GPU / RAM** (1 Hz) — NVIDIA přes NVML, AMD a iGPU
  přes Windows PDH, bez práv správce
- **Ukazatele CPU/GPU/RAM** — každý lze v Nastavení samostatně vypnout;
  skryje se z displeje zařízení i z náhledu (firmware v6 skryté sloupce vůbec nekreslí)
- **HUD firmware v6** — obloukové gaugy E1/E2 vlevo a vpravo, tři sloupce
  telemetrie uprostřed, aktivní profil a stav připojení; kreslí se jen
  dynamické hodnoty přes dirty rects, takže displej nebliká
- **Tapety** — 3 dynamické (Sunrise / Fade / Dual Glow) se přepočítávají
  podle akcentu motivu, 7 pixel-art presetů (Forest, Plains, Space,
  Amethyst Cave, Sunset Mesa, Deep Ocean, Night City) a vlastní obrázky
  (284×76, RGB565, TFT boost pro čitelnost na reálném panelu)
- přenáší se celý design frame (tapeta + statická grafika) → firmware kreslí
  jen měnící se hodnoty

### 2× rotační enkodér EC11
- **E1** — nativní ovládání systémové hlasitosti Windows + mute stiskem
- **E2** — plně konfigurovatelný: hlasitost/mute konkrétní aplikace
  (drag & drop z knihovny), scroll, zoom nebo vlastní hotkey
  (zvlášť pro otáčení vlevo, vpravo a stisk)

### PC konzole (Fintr Deck)
- tmavý design s přizpůsobitelným barevným motivem (presety + vlastní barva,
  akcent se promítne i na displej zařízení)
- **interaktivní průvodce** (Product Tour) — po každé funkci, včetně mini
  průvodce přímo v Nastavení; lze kdykoliv spustit znovu
- auto-detekce portu s ověřením handshake `VER:` na **libovolném COM**
  (i nezámý USB-serial; přežije změnu čísla portu i výměnu desky), ruční výběr v Nastavení
- režim simulace (klikací klávesy + enkodéry bez HW), sériový terminál,
  živý náhled displeje, auto-detekce COM portu (VID/PID), auto-reconnect

## 3D model & konstrukce (Fusion 360)

- 3D tištěné šasi (PLA/PETG), **kouřový plexi/akrylátový horní kryt**
- zadní **výklopné nožičky** se zacvakávacím pantem (printed-in-place)
- parametry, rozměrový přehled a skript pro Fusion 360:
  [hardware/3d_model_fusion360/](hardware/3d_model_fusion360/README.md)

## Seznam součástek (BOM)

| Součástka | Počet |
|-----------|-------|
| ESP32 DevKit v1 (30 pinů) | 1 |
| ST7789 2.25" IPS 76×284 | 1 |
| EC11 enkodér s push tlačítkem | 2 |
| Mechanické spínače (MX kompatibilní) | 12 |
| Keycaps 1u | 12 |
| 3D tištěné šasi + kouřový akrylát 3 mm | 1 |
| M2.5/M3 šrouby, zapojovací vodiče, nepájivé pole (nebo PCB) | dle potřeby |

## Zapojení GPIO (ESP32 DevKit v1)

Schéma: [docs/wiring.svg](docs/wiring.svg)

| Funkce | GPIO | Poznámka |
|--------|------|----------|
| ST7789 SDA (MOSI) | 23 | hardware VSPI |
| ST7789 SCL (SCLK) | 18 | |
| ST7789 CS | 5 | |
| ST7789 DC | 16 | |
| ST7789 RST | 4 | |
| ST7789 BLK (podsvícení) | 17 | aktivní LOW |
| Matice — řádky | 15, **2**, 19, 21 | výstupy (onboard LED na GPIO2 zůstává nízko) |
| Matice — sloupce | 22, **12**, 13 | vstupy s internal pull-up |
| Enkodér E1 — CLK / DT / SW | 32 / 33 / 25 | master volume |
| Enkodér E2 — CLK / DT / SW | 26 / 27 / 14 | konfigurovatelný |

Displej napájej z **3V3** (ne 5 V). Všechny piny jedou na 3,3 V logice.

> ⚠️ GPIO12 je strapping pin (MTDI). S pull-upem na bootu může deska nastavit
> flash napětí na 1,8 V. Na testované sestavě to funguje, ale pokud se deska
> nespustí, zkus GPIO12 přehodit (kalibrace matice si s přesunem poradí).

## Build ze zdrojů

### PC konzole

Na Windows stačí dvojkliknout / spustit `setup.ps1` — vytvoří `.venv`,
nainstaluje závislosti a spustí aplikaci:

```powershell
powershell -ExecutionPolicy Bypass -File setup.ps1
```

Nebo ručně:

```powershell
python -m pip install -r pc_app/requirements.txt
python pc_app/main.py               # auto-detekce portu + auto-connect
python pc_app/main.py --dry-run     # jen logovat akce
```

Release balíček (exe + firmware + flasher + quick start) postavíš:

```powershell
python pc_app/build_release.py      # -> dist/FintrDeck.zip
```

Instalátor (Inno Setup 6, čeština, per-user bez admina) postavíš:

```powershell
powershell -ExecutionPolicy Bypass -File build_installer.ps1
# -> dist/FintrDeck-Setup-1.5.0.exe (+ .sha256)
```

### Test hardwaru (klávesy + enkodéry)

```powershell
python tools\hw_shell_test.py COM7   # nebo dvojklik na tools\hw_test.bat
```

Test sám postupně vyzve k stisku všech 12 kláves a k otočení/stisku obou
enkoderů, na konci vypíše PASS/FAIL. FintrDeck musí být během testu zavřený.

### Firmware

Otevři ve VS Code složku [`firmware/`](firmware/) (PlatformIO projekt) nebo
z příkazové řádky:

```powershell
cd firmware
pio run                 # build
pio run -t upload       # flash (přes USB)
pio device monitor -b 115200
```

Export firmwaru do `firmware/release/` (s MD5 a volitelným uploadem):

```powershell
powershell -ExecutionPolicy Bypass -File firmware/export_firmware.ps1
```

### Simulace ve Wokwi

Projekt obsahuje vlastní Wokwi čip emulující ST7789 76×284 (SPI, RGB565,
MADCTL), takže displej i firmware lze vyvíjet bez reálného panelu:

1. `pio run` ve `firmware/`
2. VS Code → příkaz `Wokwi: Start Simulator` v otevřené složce `firmware/`

Detaily: [docs/technicka-prirucka.md](docs/technicka-prirucka.md).

## Struktura repozitáře

```
setup.ps1                     one-click setup ze zdrojů (.venv + deps + run)
build_installer.ps1           Inno Setup build → dist/FintrDeck-Setup-x.y.z.exe
installer/FintrDeck.iss       skript instalátoru (čeština, per-user bez admina)
pc_app/                       PC konzole (Python + PySide6)
  main.py                     vstupní bod
  version.py                  verze aplikace (1.5.0)
  build_release.py            PyInstaller build → dist/FintrDeck.zip
  flash_firmware.ps1/.bat     flasher firmwaru (auto port, doplní esptool)
  generate_wallpapers.py      generátor 7 pixel-art tapet
  bindings.example.json       výchozí bindingy
firmware/                     PlatformIO projekt (ESP32)
  src/main.cpp                firmware (matice, enkodéry, ST7789, protokol)
  chips/                      vlastní Wokwi čip displeje (C → WASM)
  diagram.json, wokwi.toml    Wokwi simulace
  export_firmware.ps1         export firmware.bin pro release
hardware/
  3d_model_fusion360/         Fusion 360 skript + rozměry + nastavení tisku
  pcb/                        KiCad interface deska (připravuje se)
docs/                         technická příručka, quick start, schéma zapojení, screenshoty
tools/                        pomůcky (ikona, audit balíčku, testy enkodérů)
```

## Uživatelská data

Nastavení se ukládá do `%APPDATA%\KeypadApp\bindings.json` (aplikace si ho
vytvoří sama; při prvním spuštění migruje případný starší `bindings.json`
vedle aplikace). Dynamické tapety a cache jsou ve stejné složce
(`%APPDATA%\KeypadApp\wallpapers`). Do repa ani release balíčků se tato data
nedostanou.

## Licence

MIT — viz [LICENSE](LICENSE).
