@echo off
setlocal EnableExtensions
set "ROOT=%~dp0\..\..\.."
set "V03=%ROOT%\01_Character\01_Models\Female_B\GameMesh_v210_UE5_SOURCE\IronOath_Female_B_v210_UE5_SOURCE.fbx"
set "V06DIR=%ROOT%\01_Character\01_Models\Female_B\GameMesh_v06_PRODUCTION_CANDIDATE"
set "V06=%V06DIR%\IronOath_Female_Base_B_FIXED_v06_PRODUCTION_CANDIDATE.fbx"
set "V08DIR=%ROOT%\01_Character\01_Models\Female_B\GameMesh_v08_13_CORRECTIVES"
set "V08=%V08DIR%\IronOath_Female_Base_B_FIXED_v08_13_CORRECTIVES.fbx"
set "BLEND=%V08DIR%\IronOath_Female_Base_B_CURRENT_CORRECTIVES.blend"
set "PROFILE=%ROOT%\01_Character\04_Morphs\V176_Corrective_Sculpts\FEMALE_B_CORRECTIVE_SCULPT_PROFILES_V176.json"
set "QA=%ROOT%\07_QA\CURRENT_FEMALE_B"
if not exist "%V06DIR%" mkdir "%V06DIR%"
if not exist "%V08DIR%" mkdir "%V08DIR%"
if not exist "%QA%" mkdir "%QA%"
set BLENDER=
where blender >nul 2>nul && set BLENDER=blender
for %%V in (5.0 4.5 4.4 4.3 4.2 4.1 4.0) do if not defined BLENDER if exist "%ProgramFiles%\Blender Foundation\Blender %%V\blender.exe" set "BLENDER=%ProgramFiles%\Blender Foundation\Blender %%V\blender.exe"
if not defined BLENDER (
 echo [ERROR] Blender not found. Add blender.exe to PATH or install Blender from blender.org.
 pause
 exit /b 2
)
echo [1/3] Building corrected skeleton + 74 base morphs...
"%BLENDER%" --background --python "%~dp003_BUILD_PRODUCTION_CANDIDATE_CURRENT.py" -- --input "%V03%" --output "%V06%" --report "%QA%\FEMALE_B_V06_BUILD_CURRENT.json" --front-sign 1
if errorlevel 1 exit /b %errorlevel%
echo [2/3] Building 13 corrective morphs...
"%BLENDER%" --background --python "%~dp004_AUTHOR_13_CORRECTIVES_CURRENT.py" -- --input "%V06%" --profiles "%PROFILE%" --output-fbx "%V08%" --output-blend "%BLEND%" --report "%QA%\FEMALE_B_V08_BUILD_CURRENT.json"
if errorlevel 1 exit /b %errorlevel%
echo [3/3] Reimport validation...
"%BLENDER%" --background --python "%~dp005_REIMPORT_VALIDATE_CORRECTIVES_CURRENT.py" -- --input "%V08%" --report "%QA%\FEMALE_B_V08_REIMPORT_CURRENT.json"
if errorlevel 1 exit /b %errorlevel%
echo.
echo PASS: %V08%
echo QA: %QA%
pause
