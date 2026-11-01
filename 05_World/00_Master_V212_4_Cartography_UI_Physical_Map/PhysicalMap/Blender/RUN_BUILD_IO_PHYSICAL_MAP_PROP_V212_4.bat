@echo off
setlocal
cd /d "%~dp0"
set "SCRIPT=BUILD_IO_PHYSICAL_MAP_PROP_V212_4.py"
for %%B in ("C:\Program Files\Blender Foundation\Blender 4.5\blender.exe" "C:\Program Files\Blender Foundation\Blender 4.4\blender.exe" "C:\Program Files\Blender Foundation\Blender 4.3\blender.exe" "C:\Program Files\Blender Foundation\Blender 4.2\blender.exe" "C:\Program Files\Blender Foundation\Blender 4.1\blender.exe" "C:\Program Files\Blender Foundation\Blender 4.0\blender.exe") do (
 if exist %%B (%%B --python "%SCRIPT%" & goto :done)
)
echo Blender 4.x not found in default Program Files locations. Open Blender manually and run the script from Scripting.
:done
pause
