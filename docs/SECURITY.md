# Soukromí a bezpečnost

Tento dokument shrnuje, co Fintr Deck dělá s daty a jak jsou ověřované
release artefakty.

## Aplikace (PC konzole)

- **Žádná telemetrie, analytika, reklamy ani auto-update.** Kód neobsahuje
  HTTP/socket klienta; jediné externí akce jsou spuštění aplikací/URL, které
  uživatel sám přiřadí ke klávese nebo enkodéru, a otevření souborů přes
  systémový shell (stejně jako průzkumník).
- **Data zůstávají lokálně:** nastavení `bindings.json`, ruční override
  `manual_apps.json`, dynamické tapety a cache jsou v `%APPDATA%\KeypadApp\`.
  Do instalace, repa ani release balíčků se nedostávají.
- **Skenování knihovny aplikací** čte jen veřejné zdroje na daném PC (Start
  Menu, registry Uninstall/App Paths, `.exe` v instalačních složkách, seznam
  běžících procesů a Store aplikace). Výsledky se nikam neposílají.
- **Žádná elevated práva:** aplikace ani instalátor nevyžadují administrátora.
  Instalátor je per-user do `%LOCALAPPDATA%\Programs\FintrDeck`.
- **Žádné uložené účty, tokeny, klíče ani hesla.**
- **Firmware** komunikuje pouze po sériovém USB portu (115200 baud) lokálním
  protokolem; nemá Wi-Fi/BLE kód.

## Release audit

Každý build projde skriptem `tools/audit_bundle.py`, který kontroluje:

- uživatelské soubory (`bindings.json`, `manual_apps.json`, `rescue.flag`,
  `settings.json`, `.env`, diagnostické exporty, `.git`, `.venv`, `__pycache__`)
  uvnitř ZIP/instalačního balíčku,
- osobní identifikátory build počítače (uživatelské jméno, domovská cesta,
  `C:\Users\...` v našich souborech) – hledané řetězce se odvozují až za běhu
  z prostředí, takže skript sám žádná osobní data neobsahuje,
- vzory tokenů a privátních klíčů (`gho_…`, `github_pat_…`, `sk-…`,
  `-----BEGIN … PRIVATE KEY-----`).

Audit se spouští automaticky na konci `pc_app/build_release.py` a
`build_installer.ps1` (včetně hotového `FintrDeck-Setup-*.exe`). Firmware
binárky a starší release ZIP byly prověřeny samostatně.

## Instalátor a flasher

- Instalátor (Inno Setup 6) je statický skript bez vlastního kódu, bez sítí a
  bez elevace. Odinstalace odstraní aplikaci a zástupce, uživatelská data
  v `%APPDATA%\KeypadApp` ponechá.
- `flash_firmware.ps1` pouze spustí `python -m esptool` s pevně danými
  argumenty; pokud esptool chybí, nainstaluje ho z PyPI (`pip install --user
  esptool`). Žádné uživatelské vstupy nejdou do shellu (`Invoke-Expression`
  se nepoužívá).
- Aplikace ani instalátor nejsou podepsané certifikátem, takže Windows
  SmartScreen může při prvním spuštění zobrazit upozornění. Hashe jsou u
  release souborů (`.sha256`, `.md5` u firmwaru).

## Hlášení problému

Bezpečnostní nález nebo dotaz: založ issue v repozitáři (bez přikládání
osobních diagnostik).
