# Flash Fintr Deck firmware to an ESP32 over USB.
#
# Usage:
#   powershell -ExecutionPolicy Bypass -File flash_firmware.ps1
#   powershell -ExecutionPolicy Bypass -File flash_firmware.ps1 -Port COM7
#   powershell -ExecutionPolicy Bypass -File flash_firmware.ps1 -Firmware C:\path\to\firmware.bin
#
# Looks for firmware.bin next to this script (release bundle), then for the
# newest export in ../firmware/release/ (repository checkout).
param(
    [string]$Port = "",
    [string]$Firmware = ""
)

$ErrorActionPreference = "Stop"

function Fail([string]$Message) {
    Write-Host ""
    Write-Host "CHYBA: $Message" -ForegroundColor Red
    exit 1
}

function Find-Python {
    foreach ($name in @("python", "py")) {
        $cmd = Get-Command $name -ErrorAction SilentlyContinue
        if ($cmd) {
            $exe = $cmd.Source
            if ($name -eq "py") {
                & $exe -3 -c "import sys" 2>$null
                if ($LASTEXITCODE -eq 0) { return @($exe, "-3") }
            } else {
                & $exe -c "import sys" 2>$null
                if ($LASTEXITCODE -eq 0) { return @($exe) }
            }
        }
    }
    return $null
}

$py = @(Find-Python)
if ($py.Count -eq 0 -or -not $py[0]) {
    Fail "Python 3 nenalezen. Nainstaluj ho z https://www.python.org/downloads/ (zaskrtni 'Add python.exe to PATH') a spust skript znovu."
}
$pyExe = $py[0]
$pyArgs = @()
if ($py.Count -gt 1) { $pyArgs = @($py[1]) }

function Invoke-Py {
    param([string[]]$Arguments)
    & $pyExe @pyArgs @Arguments
}

if (-not $Firmware) {
    $local = Join-Path $PSScriptRoot "firmware.bin"
    if (Test-Path $local) {
        $Firmware = $local
    } else {
        $release = Join-Path (Split-Path -Parent $PSScriptRoot) "firmware\release"
        $candidate = Get-ChildItem $release -Filter "fintr-deck-firmware-v*.bin" -ErrorAction SilentlyContinue |
            Sort-Object LastWriteTime -Descending | Select-Object -First 1
        if ($candidate) {
            $Firmware = $candidate.FullName
        } elseif (Test-Path (Join-Path $release "firmware.bin")) {
            $Firmware = Join-Path $release "firmware.bin"
        }
    }
}
if (-not $Firmware -or -not (Test-Path $Firmware)) {
    Fail "firmware.bin nenalezen. Poloz ho vedle tohoto skriptu nebo pouzij -Firmware <cesta>."
}
$Firmware = (Resolve-Path $Firmware).Path

# esptool is needed for flashing; install it into the user's Python if missing.
Invoke-Py @("-m", "esptool", "version") *> $null
if ($LASTEXITCODE -ne 0) {
    Write-Host "Instaluji esptool (jen poprve)..." -ForegroundColor Yellow
    Invoke-Py @("-m", "pip", "install", "--user", "esptool")
    if ($LASTEXITCODE -ne 0) { Fail "Instalace esptool selhala. Zkus: python -m pip install esptool" }
    Invoke-Py @("-m", "esptool", "version") *> $null
    if ($LASTEXITCODE -ne 0) { Fail "esptool se nenainstaloval spravne." }
}

# Auto-detect the CP210x / CH340 / Espressif / FTDI USB-serial bridge.
if (-not $Port) {
    $detect = @"
import sys
try:
    from serial.tools import list_ports
except Exception:
    sys.exit(2)
known = {(0x10C4, 0xEA60), (0x1A86, 0x7523), (0x1A86, 0x55D4), (0x303A, 0x1001), (0x0403, 0x6001)}
found, other = [], []
for p in list_ports.comports():
    vid = getattr(p, 'vid', None)
    pid = getattr(p, 'pid', None)
    label = '%s|%s|%s' % (p.device, getattr(p, 'description', ''), '%04x:%04x' % (vid or 0, pid or 0))
    (found if (vid, pid) in known else other).append(label)
for line in found + other:
    print(line)
sys.exit(0 if found else 1)
"@
    $out = Invoke-Py @("-c", $detect)
    $lines = @($out | Where-Object { $_ -and $_.ToString().Trim() -ne "" })
    if ($LASTEXITCODE -eq 2) {
        Write-Host "Instaluji pyserial..." -ForegroundColor Yellow
        Invoke-Py @("-m", "pip", "install", "--user", "pyserial")
        if ($LASTEXITCODE -ne 0) { Fail "Instalace pyserial selhala." }
        $out = Invoke-Py @("-c", $detect)
        $lines = @($out | Where-Object { $_ -and $_.ToString().Trim() -ne "" })
    }
    if ($LASTEXITCODE -ne 0 -or $lines.Count -eq 0) {
        $lines = @()
        Write-Host "Zadny ESP32 serial port nenalezen." -ForegroundColor Yellow
        Write-Host "Zkontroluj: USB kabel (data, ne jen nabijeni), ovladac CP210x/CH340, a ze je deska pripojena."
        $manual = Read-Host "Zadej COM port rucne (napr. COM7), nebo Enter pro ukonceni"
        if (-not $manual) { exit 1 }
        $Port = $manual.Trim()
    } elseif ($lines.Count -eq 1) {
        $Port = ($lines[0] -split '\|')[0]
        Write-Host "Nalezen port $Port ($(($lines[0] -split '\|')[1]))"
    } else {
        Write-Host "Nalezeno vice portu:"
        for ($i = 0; $i -lt $lines.Count; $i++) {
            $parts = $lines[$i] -split '\|'
            Write-Host ("  [{0}] {1}  {2}  ({3})" -f ($i + 1), $parts[0], $parts[1], $parts[2])
        }
        $pick = Read-Host "Vyber cislo portu [1]"
        if (-not $pick) { $pick = "1" }
        $idx = [int]$pick - 1
        if ($idx -lt 0 -or $idx -ge $lines.Count) { Fail "Neplatna volba." }
        $Port = ($lines[$idx] -split '\|')[0]
    }
}

# esptool v5 renamed write_flash -> write-flash; keep both working.
$verLine = (Invoke-Py @("-m", "esptool", "version") 2>$null | Select-Object -First 1)
$flashCmd = "write_flash"
if ($verLine -match "v(\d+)\." -and [int]$Matches[1] -ge 5) { $flashCmd = "write-flash" }

Write-Host ""
Write-Host "Firmware: $Firmware"
Write-Host "Port:     $Port"
Write-Host "Flashuji... (nerozpojuj kabel)" -ForegroundColor Cyan
$flashArgs = @("-m", "esptool", "--chip", "esp32", "--port", $Port, "--baud", "460800",
               $flashCmd, "-z", "0x1000", $Firmware)
Invoke-Py $flashArgs
if ($LASTEXITCODE -ne 0) {
    Write-Host "Zkousim pomalejsi rychlost 115200..." -ForegroundColor Yellow
    $flashArgs[7] = "115200"
    Invoke-Py $flashArgs
    if ($LASTEXITCODE -ne 0) { Fail "Flash selhal. Zkontroluj port, kabel a drz pri startu tlacitko BOOT, pokud se deska nechyta." }
}

Write-Host ""
Write-Host "HOTOVO - firmware je nahrany." -ForegroundColor Green
Write-Host "Odpoj a znovu pripoj ESP32, spust FintrDeck.exe a pockej na auto-pripojeni (LIVE)."
