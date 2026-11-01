@echo off
setlocal
cd /d "%~dp0"
echo IronOath V213 - In-game Historical Map Patch V2
echo.
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0apply_v213_ingame_historical_map_v2.ps1"
echo.
pause
