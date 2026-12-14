# Changelog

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
