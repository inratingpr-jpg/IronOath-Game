# UE5.8 helper — imports generated Female B Jian1H blockout FBXs.
# Run in Unreal Python after the Female B production Skeleton exists.
import unreal, os, json
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
FBX_DIR = os.path.join(ROOT, 'Generated', 'FBX')
DEST = '/Game/IronOath/Characters/FemaleB/Animations/Jian1H_Blockout_V204'
SKELETON_PATH = '/Game/IronOath/Characters/FemaleB/SK_FemaleB_Skeleton.SK_FemaleB_Skeleton'

skeleton = unreal.load_asset(SKELETON_PATH)
if not skeleton:
    raise RuntimeError('Female B skeleton not found: '+SKELETON_PATH)
assets = unreal.AssetToolsHelpers.get_asset_tools()
for fn in sorted(os.listdir(FBX_DIR)):
    if not fn.lower().endswith('.fbx'): continue
    task=unreal.AssetImportTask(); task.filename=os.path.join(FBX_DIR,fn); task.destination_path=DEST; task.automated=True; task.save=True; task.replace_existing=True
    ui=unreal.FbxImportUI(); ui.import_mesh=False; ui.import_animations=True; ui.skeleton=skeleton; ui.anim_sequence_import_data=unreal.FbxAnimSequenceImportData()
    task.options=ui
    assets.import_asset_tasks([task])
print('Imported Jian1H blockout animations to',DEST)
print('Create BS_Female_Jian1H_CombatMove from Generated/JIAN1H_BLENDSPACE_V204.json (F/B/L/R + Idle).')
