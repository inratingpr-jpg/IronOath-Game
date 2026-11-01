@echo off
setlocal
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0PatchTools\APPLY_FIX_01.ps1" -ProjectRoot "%CD%"
echo.
pause
