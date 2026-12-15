# Copies the built firmware binary out of the PlatformIO build directory
# (C:/Temp/keypad_build - see platformio.ini) into firmware/release/,
# ready to attach to a GitHub release.
#
# Exports:
#   fintr-deck-firmware-v<N>-<date>.bin        merged FULL image (flash at 0x0)
#   fintr-deck-firmware-v<N>-<date>.bin.md5
#   fintr-deck-firmware-v<N>-<date>-app.bin    application only (flash at 0x10000)
#
# Usage:  powershell -ExecutionPolicy Bypass -File firmware/export_firmware.ps1
#         powershell ... -Upload COM7    # flash via PlatformIO first
param(
    [string]$Upload = ""
)

$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$repo = Split-Path -Parent $here
$build = "C:\Temp\keypad_build\upesy_wroom"
$out = Join-Path $here "release"
Set-Location $here

if ($Upload) {
    & "C:\.platformio\penv\Scripts\pio.exe" run -t upload --upload-port $Upload
    if ($LASTEXITCODE -ne 0) { throw "flash failed" }
}
else {
    & "C:\.platformio\penv\Scripts\pio.exe" run
    if ($LASTEXITCODE -ne 0) { throw "build failed" }
}

$bootApp0 = @(
    "C:\.platformio\packages\framework-arduinoespressif32\tools\partitions\boot_app0.bin",
    (Join-Path $env:USERPROFILE ".platformio\packages\framework-arduinoespressif32\tools\partitions\boot_app0.bin")
) | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $bootApp0) { throw "boot_app0.bin not found in PlatformIO framework package" }

New-Item -ItemType Directory -Force $out | Out-Null
Copy-Item "$build\firmware.elf" "$out\firmware.elf" -Force

$version = (Select-String -Path (Join-Path $here "src\main.cpp") `
    -Pattern '#define FIRMWARE_VERSION (\d+)').Matches[0].Groups[1].Value
$stamp = Get-Date -Format "yyyyMMdd"
$target = "$out\fintr-deck-firmware-v$version-$stamp.bin"
$appTarget = "$out\fintr-deck-firmware-v$version-$stamp-app.bin"

# Application-only image (for PlatformIO / 0x10000).
Copy-Item "$build\firmware.bin" $appTarget -Force
Copy-Item "$build\firmware.bin" "$out\firmware.bin" -Force

# Merged full image: bootloader 0x1000 + partitions 0x8000 + boot_app0 0xE000
# + application 0x10000 -> flash at 0x0 (works on a blank ESP32 too).
python "$repo\tools\merge_firmware.py" $build $bootApp0 $target
if ($LASTEXITCODE -ne 0) { throw "merge_firmware.py failed" }
Copy-Item $target "$out\firmware-full.bin" -Force

$md5 = (Get-FileHash $target -Algorithm MD5).Hash.ToLower()
"$md5  $(Split-Path -Leaf $target)" | Set-Content "$target.md5"

Write-Output "exported:"
Write-Output "  $target  (FULL merged image, flash at 0x0)"
Write-Output "  $target.md5"
Write-Output "  $appTarget  (application only, flash at 0x10000)"
