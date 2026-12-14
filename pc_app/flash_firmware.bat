@echo off
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0flash_firmware.ps1" %*
echo.
pause
