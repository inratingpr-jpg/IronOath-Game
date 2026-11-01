@echo off
setlocal
if "%BLENDER_EXE%"=="" (
  echo Set BLENDER_EXE to your blender.exe path, for example:
  echo set BLENDER_EXE=C:\Program Files\Blender Foundation\Blender 4.5\blender.exe
  pause
  exit /b 1
)
"%BLENDER_EXE%" --python "%~dp0OPEN_IRONOATH_WORLD_V213_9_PREBLENDER.py"
endlocal
