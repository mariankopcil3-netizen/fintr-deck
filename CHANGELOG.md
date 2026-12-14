# Changelog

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
- Soukromý Rescue režim (aktivní jen s `%APPDATA%\KeypadApp\rescue.flag`):
  export diagnostiky scanu do JSON, ruční přidání/odebrání `.exe` (uloží se do
  `manual_apps.json` a vždy se zobrazí v knihovně), vynucený rescan.
  Aktivace: `Ctrl+Alt+Shift+R` nebo `--rescue`; veřejně nezdokumentováno.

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
