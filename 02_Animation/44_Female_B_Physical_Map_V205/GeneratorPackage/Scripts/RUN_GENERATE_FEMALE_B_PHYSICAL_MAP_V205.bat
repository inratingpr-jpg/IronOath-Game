@echo off
setlocal
cd /d "%~dp0"
set "SCRIPT=IO_GENERATE_FEMALE_B_PHYSICAL_MAP_V205.py"
for %%B in ("C:\Program Files\Blender Foundation\Blender 4.5\blender.exe" "C:\Program Files\Blender Foundation\Blender 4.4\blender.exe" "C:\Program Files\Blender Foundation\Blender 4.3\blender.exe" "C:\Program Files\Blender Foundation\Blender 4.2\blender.exe" "C:\Program Files\Blender Foundation\Blender 4.1\blender.exe" "C:\Program Files\Blender Foundation\Blender 4.0\blender.exe") do (
 if exist %%B (
   echo Launching %%B
   %%B --python "%SCRIPT%"
   goto :done
 )
)
echo Blender 4.x not found in default Program Files locations.
echo Open Blender manually ^> Scripting ^> Open IO_GENERATE_FEMALE_B_PHYSICAL_MAP_V205.py ^> Run Script.
:done
pause
