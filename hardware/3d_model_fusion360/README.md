# Mechanical design (Autodesk Fusion 360)

3D model šasi a 3D tisk pro **Fintr Deck** (revize V4).

## Obsah složky

| Soubor | Popis |
|--------|-------|
| `keypad_v4_case.py` | Fusion 360 skript (Python API) — generuje vanu, galerii pro ESP32, kryt klávesnice, enkodérovou desku, vratko DevKitu a referenční těla PCB/DevKitu |
| `keypad_v4_rozmery.md` | Rozměrový přehled krabičky, PCB, krytu a stohu (mm) |

Skript se pouští v Fusion 360: **Utilities → Scripts and Add-Ins → +**
→ vybrat `keypad_v4_case.py` → **Run**. Jednotky jsou mm, skript si je
interně převádí na cm. Všechny rozměry jsou parametry v horní části skriptu.

Hotové exporty (`.f3d`, `exports/step/*.step`, `exports/stl/*.stl`) se do
repa neukládají — vygeneruj je přímo z Fusion 360 (File → Export / 3D Print).

## Konstrukce

- **Krabička** — tisknutelná z PLA/PETG (120,5 × 94,4 × 20 mm), dno 3 mm,
  stěny 3 mm; výřez na USB-C uprostřed zadní stěny, galerie pro ESP32 DevKit
  s držákem a vratkem, sloupky pro PCB (M2,5) a heat-set vložky M3.
- **Kryt klávesnice** — 91 × 62 × 5 mm se 12 otvory 14,2 × 16,2 mm na rozteči
  19,05 mm (sloupce ±9,525 / ±28,575; řádky 0 / ±19,2 od středu matice).
- **Enkodérová deska** — 29,5 × 62 × 6 mm, 2 výřezy 14,2 × 26 mm pro těla EC11.
- **Horní kryt** — kouřový akrylát/plexisklo 3 mm (není součástí skriptu).
- **Výklopné nožičky** (kickstand feet) — zadní packy na zacvakávacím pantu
  (printed-in-place live hinge), na skriptu se pracuje.

## Doporučené nastavení tisku

| Parametr | Hodnota |
|----------|---------|
| Materiál | PLA (levný, tuhý) nebo PETG (odolnější) |
| Vrstva | 0,2 mm |
| Výplň | 20 % (gyroid/grid) |
| Perimetry | 3–4 stěny |
| Podpory | jen pod výřezem enkodérů / převisy dle potřeby |
| Tolerance | **0,2 mm** na čepy pacek a zacvakávací pant |

## Sestavení

- M2.5/M3 šrouby do tavených závitů nebo heat-insertů
- lepidlo/šrouby pro horní akrylátové sklo
- zapojení dle [docs/wiring.svg](../../docs/wiring.svg) a
  [docs/technicka-prirucka.md](../../docs/technicka-prirucka.md)
