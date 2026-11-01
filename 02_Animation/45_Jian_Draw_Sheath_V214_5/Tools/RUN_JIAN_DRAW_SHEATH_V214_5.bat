@echo off
setlocal
where blender >nul 2>nul
if errorlevel 1 (
  echo Blender not found in PATH. Open Blender and run IO_GENERATE_JIAN_DRAW_SHEATH_V214_5.py from Scripting workspace.
  pause
  exit /b 1
)
blender --background --python "%~dp0IO_GENERATE_JIAN_DRAW_SHEATH_V214_5.py"
pause
