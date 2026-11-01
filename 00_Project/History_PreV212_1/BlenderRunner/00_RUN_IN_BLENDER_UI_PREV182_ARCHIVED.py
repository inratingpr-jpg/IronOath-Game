# IronOath v182 — Blender UI runner for Female B CURRENT pipeline.
# Usage in Blender 5.x: Scripting -> Open this file -> Alt+P / Run Script.
# No command-line arguments are required.

import bpy
import sys
import runpy
import traceback
from pathlib import Path


def get_this_file():
    # When an external .py is opened in Blender Text Editor, filepath is retained here.
    try:
        txt = bpy.context.space_data.text
        if txt and txt.filepath:
            return Path(bpy.path.abspath(txt.filepath)).resolve()
    except Exception:
        pass
    try:
        return Path(__file__).resolve()
    except Exception:
        raise RuntimeError(
            "Cannot determine script path. Open 00_RUN_IN_BLENDER_UI_CURRENT.py from disk, then run it."
        )


def popup(title, message, icon='INFO'):
    def draw(self, context):
        for line in str(message).splitlines():
            self.layout.label(text=line[:180])
    try:
        bpy.context.window_manager.popup_menu(draw, title=title, icon=icon)
    except Exception:
        pass


def run_cli_script(script_path, args):
    old_argv = list(sys.argv)
    try:
        sys.argv = [str(script_path), '--'] + [str(x) for x in args]
        print("\n" + "=" * 80)
        print("IRONOATH RUN:", script_path.name)
        print("ARGS:", " ".join(sys.argv[2:]))
        print("=" * 80)
        runpy.run_path(str(script_path), run_name='__main__')
    finally:
        sys.argv = old_argv


def main():
    me = get_this_file()
    here = me.parent
    project_root = here.parents[2]

    v03 = project_root / '01_Character/99_SourceArchive/Female_B_v210_UE5_SOURCE_BACKUP/IronOath_Female_B_v210_UE5_SOURCE.fbx'
    v06dir = project_root / '01_Character/01_Models/Female_B/GameMesh_v06_PRODUCTION_CANDIDATE'
    v06 = v06dir / 'IronOath_Female_Base_B_FIXED_v06_PRODUCTION_CANDIDATE.fbx'
    v08dir = project_root / '01_Character/01_Models/Female_B/GameMesh_v08_13_CORRECTIVES'
    v08 = v08dir / 'IronOath_Female_Base_B_FIXED_v08_13_CORRECTIVES.fbx'
    blend = v08dir / 'IronOath_Female_Base_B_CURRENT_CORRECTIVES.blend'
    profile = project_root / '01_Character/04_Morphs/V176_Corrective_Sculpts/FEMALE_B_CORRECTIVE_SCULPT_PROFILES_V176.json'
    qa = project_root / '07_QA/CURRENT_FEMALE_B'

    required = [
        v03,
        profile,
        here / '01_HAND_SKELETON_POLISH_CURRENT.py',
        here / '02_BASE_MORPHS_CURRENT.py',
        here / '03_BUILD_PRODUCTION_CANDIDATE_CURRENT.py',
        here / '04_AUTHOR_13_CORRECTIVES_CURRENT.py',
        here / '05_REIMPORT_VALIDATE_CORRECTIVES_CURRENT.py',
    ]
    missing = [p for p in required if not p.exists()]
    if missing:
        raise FileNotFoundError('Missing required files:\n' + '\n'.join(str(p) for p in missing))

    v06dir.mkdir(parents=True, exist_ok=True)
    v08dir.mkdir(parents=True, exist_ok=True)
    qa.mkdir(parents=True, exist_ok=True)

    print("IRONOATH FEMALE B — BLENDER UI PIPELINE")
    print("Blender:", bpy.app.version_string)
    print("Project root:", project_root)
    print("Source v03:", v03)

    # Step 1: finger-rest skeleton correction + 74 real base shape keys -> v06 FBX.
    run_cli_script(
        here / '03_BUILD_PRODUCTION_CANDIDATE_CURRENT.py',
        ['--input', v03, '--output', v06,
         '--report', qa / 'FEMALE_B_V06_BUILD_CURRENT.json',
         '--front-sign', '1', '--threshold', '10.0']
    )
    if not v06.exists() or v06.stat().st_size <= 0:
        raise RuntimeError('Step 1 did not produce v06 FBX')
    try:
        import json
        step1=json.loads((qa / 'FEMALE_B_V06_BUILD_CURRENT.json').read_text(encoding='utf-8'))
        print('Finger pairs corrected this source:', step1.get('correctedFingerPairsActual'))
        print('Finger tolerance:', step1.get('fingerPairTolerancePct'), '%')
    except Exception as e:
        print('WARN: could not read Step 1 QA summary:', e)

    # Step 2: author 13 non-zero corrective shape keys -> v08 FBX + blend scene.
    run_cli_script(
        here / '04_AUTHOR_13_CORRECTIVES_CURRENT.py',
        ['--input', v06, '--profiles', profile,
         '--output-fbx', v08, '--output-blend', blend,
         '--report', qa / 'FEMALE_B_V08_BUILD_CURRENT.json']
    )
    if not v08.exists() or v08.stat().st_size <= 0:
        raise RuntimeError('Step 2 did not produce v08 FBX')

    # Step 3: reimport v08 and validate vertex/morph geometry.
    run_cli_script(
        here / '05_REIMPORT_VALIDATE_CORRECTIVES_CURRENT.py',
        ['--input', v08, '--report', qa / 'FEMALE_B_V08_REIMPORT_CURRENT.json']
    )

    print("\nIRONOATH FEMALE B CURRENT PIPELINE: PASS")
    print("FINAL FBX:", v08)
    print("BLEND FILE:", blend)
    print("QA FOLDER:", qa)
    popup(
        'IronOath Female B — PASS',
        'Готово. Создан v08 FBX с 74 базовыми + 13 corrective morphs.\n'
        f'FBX: {v08.name}\nQA: 07_QA/CURRENT_FEMALE_B',
        'CHECKMARK'
    )


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        print("\nIRONOATH FEMALE B CURRENT PIPELINE: ERROR")
        traceback.print_exc()
        popup(
            'IronOath Female B — ERROR',
            f'{type(exc).__name__}: {exc}\nПодробности остаются в консоли Blender.',
            'ERROR'
        )
        raise
