@echo off
chcp 65001 >nul
cd /d "%~dp0.."
python tools\hw_shell_test.py %*
echo.
pause
