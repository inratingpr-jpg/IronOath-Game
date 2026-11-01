# IronOath V214.5 UE5.8 import/setup helper for Jian draw/sheath foundation
import unreal
from pathlib import Path
THIS=Path(__file__).resolve(); BUILD=THIS.parents[3]
GEN=BUILD/'02_Animation/45_Jian_Draw_Sheath_V214_5/Generated'
ANIM_DIR='/Game/IronOath/Characters/FemaleB/Animations/Jian1H/DrawSheath'
SCAB_DIR='/Game/IronOath/Weapons/Jian01'
required=[GEN/'SM_IO_Chinese_Jian_Scabbard_01_FIT.fbx']+[GEN/'FBX'/n for n in ['A_Female_Jian1H_Draw.fbx','A_Female_Jian1H_Sheath.fbx','A_Female_Jian1H_Draw_Fast.fbx','A_Female_Jian1H_Sheath_Fast.fbx']]
missing=[str(p) for p in required if not p.exists()]
if missing: raise RuntimeError('Run Blender V214.5 generator first. Missing: '+str(missing))
unreal.log('V214.5 generated FBX files found. Import is intentionally not auto-bound to a skeleton until the project Female B skeleton asset path is supplied/verified in UE5.8.')
unreal.log('Next: import scabbard static mesh, import four animation FBXs onto Female B skeleton, add AnimNotify_IronOathWeaponAttach at normalized times from JIAN_DRAW_SHEATH_NOTIFY_PLAN_V214_5.csv, then validate montage/socket switching in PIE.')
