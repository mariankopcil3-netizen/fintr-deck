# Changelog

## v1.7.0 (2026-12-16)

### Numpad: sekundární operátory a oprava zobrazení záložky
- **Dlouhý stisk (> 400 ms)** v režimu Numpad: tlačítko `−` (`NumSub`) pošle `/`
  (`VK_DIVIDE`), tlačítko `+` (`NumAdd`) pošle `*` (`VK_MULTIPLY`), tlačítko `1`
  (`Num1`) pošle `0` (`VK_NUMPAD0`). V náhledu mají klávesy malý odznak `/`, `*`, `0`.
- Firmware v8: dlouhý stisk pro znaky `4`, `8`, `9` (400 ms, krátký stisk se
  odešle až při uvolnění, dlouhý pošle jen `LONG:<znak>`).
- Oprava zobrazení záložky Numpad: zástupce na ploše spouštěl starý
  `dist\FintrDeck\FintrDeck.exe` (v1.5.0), protože předchozí build nemohl přepsat
  běžící exe. `dist\FintrDeck` se nyní aktualizuje z čerstvého buildu.

## v1.6.0 (2026-12-16)

### Režim Numpad (numerický blok)
- V hlavičce **Device preview** přibyla třetí záložka **Numpad** (vedle Zařízení a Tapety).
  Je to nedestruktivní vrstva: původní profily, makra ani `bindings.json` se nemění
  a po přepnutí zpět na **Zařízení** se okamžitě obnoví.
- Mřížka 3×4 zobrazí velké popisky numerického bloku (7 8 9 − / 4 5 6 + / 1 2 3 Enter);
  odesílají se skutečné PC kódy `VK_NUMPAD0`–`VK_NUMPAD9`, `VK_SUBTRACT`, `VK_ADD`
  a Numpad Enter (`VK_RETURN` + extended scan code), ne znaky horní řady.
- `0` je na stisku enkodéru **E2** a na dlouhém stisku klávesy **Num1** (550 ms);
  v UI je u obou prvků malý odznak `0`.
- Indikátor **MODE** na virtuálním displeji i na fyzickém ST7789 se přepne na `NUMPAD`;
  pravý panel je zamčený proti přetažení aplikací a zobrazí informaci o režimu.
- Firmware v7: příkaz `U:0/1` (indikace `NUMPAD` na displeji), řádek `LONG:<znak>`
  pro dlouhý stisk (Num1 -> 0), odpověď `NUMPAD:0/1`. Stav se synchronizuje po připojení.

## Hardware documentation update (2026-12-16)

- Added the **KiCad 10 Stream Deck keyboard project** (`hardware/pcb/kicad/`):
  `KeyPad.kicad_pro`, `.kicad_sch`, `.kicad_pcb` + bottom-copper PDFs
  (`KeyPad-B_Cu.pdf`, `KeyPad-B_Cu - mirrored.pdf`).
- Added all four printable **Fusion 360 STEP parts** (`hardware/3d_model_fusion360/parts/`):
  `Kryt-klavesnice.step`, `Kryt-enkodery.step`, `Krabicka.step`, `Kryt-display.step`.
- Added complete 3D model preview (`docs/images/3d-model.png`,
  `hardware/3d_model_fusion360/preview.png`) and an English dimensional
  reference (`keypad_v4_dimensions.md`).
- Rewrote the main README and hardware documentation in English; added
  `FintrDeck-Hardware.zip` to the v1.5.0 release.

## v1.5.0 (2026-12-15)

### Ukazatele CPU / GPU / RAM lze vypnout
- V Nastavení → **Ukazatele na displeji** přibyly samostatné checkboxy CPU, GPU, RAM.
  Vypnutý ukazatel zmizí z náhledu displeje i z fyzického displeje (skryje se
  popisek, hodnota i pruh); firmware v6 skryté sloupce vůbec nevykresluje.
- Nový firmware příkaz `O:CPU=1;GPU=0;RAM=1` (odpověď `METRICS:101`), stav se
  posílá při připojení a při každé změně spolu s novým design frame.

### Port na libovolném COM
- Auto-detekce portu již nespoléhá jen na VID/PID: nejdřív ověří poslední/známý
  port handshakem `?` → `VER:` a když neodpoví, projde všechny ne-Bluetooth COM porty.
  Funguje tedy po změně čísla COM, s jiným USB-serial čipem i po výměně desky.
- Ruční výběr libovolného COM v Nastavení zůstává; `--port COMx` funguje dál.

### Firmware v6
- `O:` viditelnost metrik; `renderChrome()` i `drawTelemetryField()` respektují
  skryté ukazatele. Export = merged FULL image na `0x0`.

## v1.4.0 (2026-12-15)

### Záložní oprava mapy kláves (pojistka při prohozených řadách)
- V Nastavení přibyla sekce **Rychlá oprava mapy**:
  - `Řádky 1↔3` -> `M:#84073*62951` (horní a dolní řada prohozené, prostřední sedí),
  - `Sloupce 1↔4` -> `M:15937026*48#` (levý a pravý sloupec prohozené),
  - `Výchozí` -> `M:48#37026*159`.
- Mapa se ukládá do ESP32 (NVS) **i do `bindings.json`** (`keymap`); po každém
  připojení se automaticky pošle znovu, takže přežije přeflashování,
  výměnu desky i reinstalaci aplikace.
- Po dokončení kalibrace se nová mapa automaticky uloží i do appky.
- Kalibrační průvodce má opravené rozložení dlaždic na 3×4 (odpovídá
  fyzické klávesnici v aplikaci).

## v1.3.0 (2026-12-15)

### Opravy
- **Ikona ve Start menu / taskbaru**: `app_icon.ico` se uz zapisuje jako
  klasicke 32bitove BMP/DIB framy (PNG-in-ICO male velikosti Windows shell
  necte -> prazdna ikona). Týka se exe, zástupců v Start menu, plochy i tray.
- **Drag & drop z knihovny aplikací**: první tažení po otevření/načtení
  seznamu uz nepropadá - startDrag bere položku pod kurzorem, obnovení
  seznamu se odkládá po celou dobu držení myši / dragu.
- **Kalibrace kláves**: doplněn chybějící import `QWidget` (dialog dřív
  spadl při otevření); signál bridge se odpojí při zavření.
- **Flash firmware**: release `firmware.bin` je nyní **merged full image**
  (bootloader 0x1000 + partitions 0x8000 + boot_app0 0xE000 + app 0x10000)
  a flashuje se na `0x0` - funguje i na úplně prázdné ESP32. Původní
  instrukce posílaly app-only bin na 0x1000 (přepsaný bootloader -> boot loop).
- Firmware **v5**: bring-up diagnostika (E = raw echo enkoderů, W = watch
  pinů, B = toggle podsvícení).

### Test hardwaru
- `tools/hw_shell_test.py` + `tools/hw_test.bat`: automatický časovaný test
  12 kláves (po řadě), rotace a tlačítek obou enkoderů; na konci PASS/FAIL
  tabulka a počet RAW přechodů. Funguje bez interaktivního zadávání.
- `tools/encoder_test_arduino/`: samostatný .ino test enkoderů pro Arduino IDE.

## v1.2.0 (2026-12-15)

### Ikona a vzhled
- Nová ikona podle Bulbosaur fan-artu (multi-size `.ico` 16–256 px; malé
  velikosti používají výřez na obličej, aby byla čitelná v taskbaru/tray).
- Verze aplikace se zobrazuje v titulku okna, tray tooltipu a v Nastavení.

### Instalátor
- `FintrDeck-Setup-1.2.0.exe` (Inno Setup, čeština): per-user instalace bez
  admina do `%LOCALAPPDATA%\Programs\FintrDeck`, zástupce na ploše a ve Start
  menu, volitelný autostart, zkratky „Flash firmware (ESP32)“, quick start a
  schéma zapojení, odinstalátor.
- `build_installer.ps1` sestaví aplikaci, instalátor, `.sha256` a spustí
  privacy/security audit.

### Data a soukromí
- `bindings.json` se přesunul do `%APPDATA%\KeypadApp\` (starší soubor se při
  prvním spuštění automaticky migruje; update/odinstalace nastavení nesmaže).
- Atomický zápis konfigurace (tmp + replace), bezpečnější chybový stav při
  poškozeném JSON.
- Automatický audit `tools/audit_bundle.py` kontroluje release balíčky a
  instalátor na osobní cesty, jména, tokeny a uživatelské soubory; dokumentace
  v `docs/SECURITY.md`.
- Z repozitáře odstraněn `FintrDeck.spec` s absolutní cestou; licence bez
  osobního jména.
- Firmware binárky i starší release zipy prověřeny – neobsahují osobní data.

### Knihovna aplikací
- Robustnější scan: selhání jednoho zdroje (registry / Start Menu / Store /
  běžící procesy) už neshodí celý scan; diagnostika se ukládá pro Rescue.
- Interní diagnostický nástroj pro ladění scanu (mimo veřejné UI, dostupný
  jen s lokálním osobním klíčem): export diagnostiky scanu, ruční přidání
  chybějící aplikace a vynucený rescan.

## v1.1.0 (2026-12-14)

### PC konzole
- Nová generace displejového design frame (HUD firmware v4): obloukové gaugy
  E1/E2 vlevo a vpravo, tři sloupce telemetrie (CPU / GPU / RAM) a profil
  uprostřed; firmware kreslí jen dynamické hodnoty.
- Tapety: 7 nových pixel-art presetů (Forest, Plains, Space, Amethyst Cave,
  Sunset Mesa, Deep Ocean, Night City) + 3 dynamické tapety (Sunrise, Fade,
  Dual Glow) přepočítávané podle akcentu motivu, TFT boost pro reálný panel.
- Knihovna aplikací: hledání s debounce, scroll po pixelech, bezpečný
  drag & drop (přestavba seznamu až po dokončení dragu).
- Audio: enumerace aplikací běží ve worker vlákně (UI nezamrzá), E1 karta
  popisuje systémovou hlasitost.
- Kompaktní segmentové ovládání, čištění GIF/PNG ikon.

### Firmware (v4)
- Přepracované vykreslování displeje s minimálním překreslováním
  (dirty rects, bez blikání), vyhlazené pozadí a nové HUD.
- Kratší doba zvýraznění stisku klávesy, přesnější refresh telemetrie.
- Úvodní obrazovka enkodérů bez falešných 0 % před prvním paketem z PC.

### Distribuce
- `build_release.py` sestaví jeden `FintrDeck.zip`: aplikace + `firmware.bin`
  + `flash_firmware.bat` (auto-detekce portu, doplní esptool) + `START_HERE.txt`
  + `wiring.svg`.
- `setup.ps1` pro one-click spuštění ze zdrojů.
- Schéma zapojení `docs/wiring.svg`, quick start `docs/START_HERE.txt`.

## v1.0.0 (2026-11-27)
- První veřejné vydání: firmware ESP32 (matice 4×3, 2× EC11, ST7789 284×76,
  protokol v3), PC konzole PySide6 (profily, hotkey recorder, knihovna
  aplikací, audio mixer, tapety, telemetrie, průvodce, kalibrace, simulace).
