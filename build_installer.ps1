# Build the Windows installer (Inno Setup) for Fintr Deck.
#
#   powershell -ExecutionPolicy Bypass -File build_installer.ps1
#   powershell -ExecutionPolicy Bypass -File build_installer.ps1 -SkipBuild
#
# Output: dist\FintrDeck-Setup-<version>.exe (+ .sha256)
param(
    [switch]$SkipBuild,
    [string]$Iscc = ""
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

$versionFile = Join-Path $PSScriptRoot "pc_app\version.py"
$match = Select-String -Path $versionFile -Pattern 'APP_VERSION\s*=\s*"([^"]+)"'
if (-not $match) { throw "APP_VERSION not found in pc_app/version.py" }
$version = $match.Matches[0].Groups[1].Value

if (-not $Iscc) {
    $candidates = @(
        "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe",
        "C:\Program Files (x86)\Inno Setup 6\ISCC.exe",
        "C:\Program Files\Inno Setup 6\ISCC.exe"
    )
    $Iscc = $candidates | Where-Object { Test-Path $_ } | Select-Object -First 1
}
if (-not $Iscc -or -not (Test-Path $Iscc)) {
    throw "Inno Setup 6 (ISCC.exe) nenalezen. Nainstaluj: winget install --id JRSoftware.InnoSetup -e"
}
Write-Host "ISCC: $Iscc" -ForegroundColor Cyan

if (-not $SkipBuild) {
    Write-Host "1/3 Build aplikace a balicku..." -ForegroundColor Cyan
    python pc_app\build_release.py
    if ($LASTEXITCODE -ne 0) { throw "build_release.py selhal" }
}

$stage = Join-Path $PSScriptRoot "build\release\FintrDeck\FintrDeck.exe"
if (-not (Test-Path $stage)) {
    throw "Chybi build\release\FintrDeck\FintrDeck.exe - spust build bez -SkipBuild."
}

Write-Host "2/3 Sestavuji instalator v$version..." -ForegroundColor Cyan
$iss = Join-Path $PSScriptRoot "installer\FintrDeck.iss"
& $Iscc "/DAppVersion=$version" "/DAppVersion4=$version.0" $iss
if ($LASTEXITCODE -ne 0) { throw "ISCC selhal" }

$setup = Join-Path $PSScriptRoot "dist\FintrDeck-Setup-$version.exe"
if (-not (Test-Path $setup)) { throw "Instalator nevznikl: $setup" }
$hash = (Get-FileHash $setup -Algorithm SHA256).Hash.ToLower()
"$hash  FintrDeck-Setup-$version.exe" | Set-Content -Encoding ascii "$setup.sha256"

Write-Host "3/3 Privacy/security audit..." -ForegroundColor Cyan
python tools\audit_bundle.py $setup
if ($LASTEXITCODE -ne 0) { throw "Audit selhal - artefakt nepushuj!" }

$size = [math]::Round((Get-Item $setup).Length / 1MB, 1)
Write-Host "Hotovo: $setup ($size MB)" -ForegroundColor Green
Write-Host "SHA256: $hash"
