@echo off
setlocal
cd /d "%~dp0"
set SCRIPT=%~dp0IO_GENERATE_JIAN1H_19_BLOCKOUT_V204.py
set BLENDER=
for %%P in (
  "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe"
  "C:\Program Files\Blender Foundation\Blender 4.4\blender.exe"
  "C:\Program Files\Blender Foundation\Blender 4.3\blender.exe"
  "C:\Program Files\Blender Foundation\Blender 4.2\blender.exe"
  "C:\Program Files\Blender Foundation\Blender\blender.exe"
) do if exist %%P set BLENDER=%%~P
if not defined BLENDER set BLENDER=blender

echo [IronOath] Generating Female B Jian1H V204 blockout...
"%BLENDER%" --background --python "%SCRIPT%"
if errorlevel 1 (
  echo ERROR: Blender generation failed. Run the .py manually from Blender Scripting and send me the error.
  pause
  exit /b 1
)
echo DONE. Open ..\Generated\IronOath_FemaleB_Jian1H_V204_BLOCKOUT.blend
pause
