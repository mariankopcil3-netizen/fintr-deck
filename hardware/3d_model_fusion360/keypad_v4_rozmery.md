# Keypad V4 — rozměrový přehled krabičky (mm)

Vychází z: `Desktop\all\KeyPad.kicad_pcb` (revize 9.12.2026 19:40), `Downloads\Kryt.3mf`,
`Downloads\Ekoder dublle.3mf`, `Downloads\Keypad v3.3mf` a odpovědí v dotazování.

## 1. Souřadnicový systém

- **X** = délka zařízení (120,5), **Y** = šířka (gallery na −Y), **Z** = výška (nahoru, Fusion Z-up).
- **Počátek** = střed horní paluby (decku). Deck = Kryt (91 × 62) + enkodérová deska (29,5 × 62) vedle sebe, společná strana **62** ✓ (požadavek „delší strana 62“).
- Rozdělení decku: Kryt X −60,25..30,75 | enkodérová deska X 30,75..60,25. Otočení celé sestavy o 180° v rovině prohodí enkodéry/klávesnici; USB-C zůstane na středu zadní stěny.

## 2. PCB (nová revize — úpravy v KiCadu)

Matice z KiCadu (středy klávesových otvorů Ø4): střed **(240,098; 47,080)**, sloupce ±9,525/±28,575 (doporučeno dosadit přesně 19,05 rozteč, současný rozptyl ≤ 0,18), řádky 0, ±19,2.

| Položka | Hodnota |
|---|---|
| Deska | **78 × 61,5 × 1,6** (zúženo z 83,3 × 64,4, ať sloupky krytu nelezou na desku) |
| Edge.Cuts obdélník (KiCad souřadnice) | X 201,098..279,098, Y 16,33..77,83 |
| Montážní otvory **4× Ø2,7 (M2,5)** | (±35,5; ±26,5) od středu matice → KiCad (204,598; 20,58), (204,598; 73,58), (275,598; 20,58), (275,598; 73,58) |
| J1 (1×07, 2 mm) — flip-bezpečná pozice | pady na ose X: X 234,098..246,098 (7 padů, rozteč 2), Y 20,68; otočení 180° → horní hrana, nic tam není |
| Úprava oproti současnému souboru | zúžit Edge.Cuts, 4 nové otvory, přesun J1 na spodní hranu + reroute |

Kontroly: otvory Ø2,7 mají od nejbližšího padu MX ≥ 2,66 mm; J1 pady ≥ 5,25 mm od padů matice a 3,5 mm od okraje. Rohové zářezy nejsou potřeba.

## 3. Krabička (vytiskne se 1×)

| Prvek | Rozměr / pozice |
|---|---|
| Vnější obrys | 120,5 × 94,4, výška stěn 20 (stěny 3, dno 3) |
| Vnitřní prostor | X −57,25..57,25, Y −57,4..31 |
| Čelní lip (Y 31..34) | plná výška 20, s výřezem pro desku X −54,25..24,75, Z 9..20 |
| Zadní stěna (Y −60,4..−57,4) | výška 20, **výřez USB-C X −11..+11, Z 5..15** (kabel vyjde přesně na středu zadní dlouhé stěny; konektor devkitu je na X 0 a kabel udělá uvnitř oblouk) |
| Sloupky PCB (M2,5 heat-set) | 4× Ø5,5, Z 3..9, vložka Ø3,5×4,5 → (−50,25; ±26,5), (20,75; ±26,5) |
| Sloupky Krytu (M3 heat-set) | 4× Ø6,2, Z 3..20, vložka Ø4,2×5 → (−57,25; ±28) v čelních stěnách, (27,75; ±28) |
| Sloupky enkodérové desky (M3 heat-set) | 8× Ø6,2, Z 3..20, vložka Ø4,2×5 → (34,25; ±28), (56,75; ±28), (34,25; ±6,75), (56,75; ±6,75) |
| Podpora enkodérových těles | těla EC11 sestupují do Z 9..20, pod nimi volno (dno v Z 3) |
| DevKit zarážka | žebro X −4..−2, Y −31..−57,4, Z 3..6 |
| DevKit svorkovací sloupky | 2× Ø6 → (51,5; −34), (51,5; −55), vložka Ø4,2×5 |
| Vratko DevKit (tiskne se zvlášť) | 8 × 26 × 3, X 47..55, Y −57,5..−31,5, Z 14,2..17,2, otvory Ø3,4 |

## 4. Kryt klávesnice (nový, čistý — nahrazuje Kryt.3mf)

91 × 62 × 5, 12 výřezů **14,2 × 16,2** na přesné rozteči 19,05 (sloupce ±9,525/±28,575, řádky 0/±19,2 od středu), 4× otvor **Ø3,2** na (±42,5; ±28). Plně 180° symetrický (původní Kryt.3mf měl řádky rozjitěné až o 1,5 mm — po překlopení desky by se keycapy zařezávaly).

## 5. Enkodérová deska (nová, čistá — nahrazuje Ekoder dublle)

29,5 × 62 × 6, 2 výřezy **14,2 × 26** pro těla EC11 na (X 0, Y ±15,5), 8× otvor **Ø3,5** (podle tvého „aspoň 3,5“) na (±11,5; ±28) a (±11,5; ±6,75). Plně 180° symetrická — původní deska měla otvory jen na jedné straně.

## 6. ESP32 DevKit (25,4 × 48,3)

- Leží v **zadní galerii** (Y −31,8..−57,2), X 0..48,3, USB-C hrana přesně na **X 0** (střed zadní stěny) → po otočení sestavy zůstává USB-C uprostřed.
- Drží ho zarážka + vratko šroubované na 2 sloupky. Dráty se pájejí na piny shora, vedou nad devkitem (Z ≤ 17) pod zadní hranou paluby (Y −31) k J1.

## 7. Výškový stoh

dno 0..3 → distanční sloupky 3..9 → PCB 9..10,6 → spínače do 22,2 → paluba (Kryt) 20..25, keycapy ~30 → enkodérová deska 20..26.

## 8. Zbytky / vůle

- Vůle kolem desky 0,25–0,4 mm, kolem devkitu 0,2–1 mm, keycap ve výřezu ~1 mm.
- Fusion skript: `keypad_v4_case.py` (stejná složka) — vygeneruje krabičku + obě destičky + referenční těla PCB a DevKitu.
- Displej: zatím vyřešeno není dle dohody; čelní lip (horní plocha Z 20, Y 31..34) je připravený jako nástavební plocha.
