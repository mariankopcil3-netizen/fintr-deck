# One-click setup for running Fintr Deck from source.
#
#   powershell -ExecutionPolicy Bypass -File setup.ps1
#   powershell -ExecutionPolicy Bypass -File setup.ps1 -DryRun
#   powershell -ExecutionPolicy Bypass -File setup.ps1 -Port COM5
#
# Creates .venv, installs pc_app/requirements.txt and launches the app.
param(
    [string]$Port = "",
    [switch]$DryRun,
    [switch]$NoRun
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

$py = Get-Command python -ErrorAction SilentlyContinue
if (-not $py) { $py = Get-Command py -ErrorAction SilentlyContinue }
if (-not $py) {
    Write-Host "Python 3 nenalezen. Nainstaluj ho z https://www.python.org/downloads/ (Add python.exe to PATH)." -ForegroundColor Red
    exit 1
}

$venv = Join-Path $PSScriptRoot ".venv"
$venvPy = Join-Path $venv "Scripts\python.exe"
if (-not (Test-Path $venvPy)) {
    Write-Host "Vytvarim virtualni prostredi .venv..." -ForegroundColor Cyan
    if ($py.Name -eq "py") { & $py.Source -3 -m venv $venv } else { & $py.Source -m venv $venv }
    if ($LASTEXITCODE -ne 0) { Write-Host "Vytvoreni .venv selhalo." -ForegroundColor Red; exit 1 }
}

Write-Host "Instaluji zavislosti (PySide6, pyserial, pycaw, ...)..." -ForegroundColor Cyan
& $venvPy -m pip install --disable-pip-version-check -q -r pc_app\requirements.txt
if ($LASTEXITCODE -ne 0) { Write-Host "Instalace zavislosti selhala." -ForegroundColor Red; exit 1 }

if ($NoRun) {
    Write-Host "Hotovo. Spust: .venv\Scripts\python.exe pc_app\main.py" -ForegroundColor Green
    exit 0
}

$appArgs = @("pc_app\main.py")
if ($Port) { $appArgs += @("--port", $Port) }
if ($DryRun) { $appArgs += "--dry-run" }
Write-Host "Spoustim Fintr Deck..." -ForegroundColor Green
& $venvPy @appArgs
