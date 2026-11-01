# UE5.8 helper for Female B map interaction blockout V205.
# Run after the generator produced Generated/FBX/*.fbx and Female B Skeleton exists.
import unreal, os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..'))
FBX=os.path.join(ROOT,'Generated','FBX')
DEST='/Game/IronOath/Characters/FemaleB/Animations/PhysicalMap_V205'
SKELETON='/Game/IronOath/Characters/FemaleB/SK_FemaleB_Skeleton.SK_FemaleB_Skeleton'
sk=unreal.load_asset(SKELETON)
if not sk: raise RuntimeError('Female B skeleton missing: '+SKELETON)
tools=unreal.AssetToolsHelpers.get_asset_tools()
for fn in sorted(os.listdir(FBX)):
    if not fn.lower().endswith('.fbx'): continue
    task=unreal.AssetImportTask(); task.filename=os.path.join(FBX,fn); task.destination_path=DEST; task.automated=True; task.save=True; task.replace_existing=True
    ui=unreal.FbxImportUI(); ui.import_mesh=False; ui.import_animations=True; ui.skeleton=sk
    ui.anim_sequence_import_data=unreal.FbxAnimSequenceImportData(); task.options=ui
    tools.import_asset_tasks([task])
print('Imported Female B physical map V205 clips to',DEST)
print('Runtime: right hand is primary map anchor; left hand IK follows Grip_L except during annotation.')
