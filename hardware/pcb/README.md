# PCB design (KiCad)

Interface deska, která nahradí zapojení na nepájivém poli: patice/footprint pro
ESP32 DevKit v1, FPC/hlavička pro ST7789 2.25", matice tlačítek, dva EC11
enkodéry a napájení.

Stav: **připravuje se** (v repu zatím nejsou zdrojové soubory KiCadu).

## Plánovaný obsah

- `*.kicad_pro`, `*.kicad_sch`, `*.kicad_pcb` — KiCad projekt
- `gerbers/` — výrobní soubory (Gerber, vrty, pick&place)
- `bom.csv` — nákupní seznam

Pin mapování je v [README.md](../../README.md) a
[technicka-prirucka.md](../../docs/technicka-prirucka.md).
Rozměry a pozice děr pro V4 jsou v
[keypad_v4_rozmery.md](../3d_model_fusion360/keypad_v4_rozmery.md).
