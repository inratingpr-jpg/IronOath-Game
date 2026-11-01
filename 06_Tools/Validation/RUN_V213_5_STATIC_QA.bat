@echo off
setlocal
cd /d "%~dp0"
py -3 validate_v213_5_runtime_integration.py
if errorlevel 1 (
  echo.
  echo V213.5 STATIC QA FAILED
  pause
  exit /b 1
)
echo.
echo V213.5 STATIC QA PASSED
pause
