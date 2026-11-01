import bpy
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
files=[
 ROOT.parent/'00_Master_V211_9_Mine_UE5_Art_Pass/Assets/IronOath_V211_9_22_MINE_ROCK_SHELLS.glb',
 ROOT/'Assets/IronOath_V211_10_PERIOD_TIMBER_SUPPORTS_PROXY.glb',
 ROOT/'Assets/IronOath_V211_10_ORE_WORKFACE_MARKERS_PROXY.glb',
 ROOT/'Assets/IronOath_V211_10_DEBUG_HAZARD_MARKERS.glb']
for f in files:
    if f.exists(): bpy.ops.import_scene.gltf(filepath=str(f))
print('V211.10 art proxy imported.')
print('DEBUG_HAZARD objects are design markers only; do not ship as visible cubes.')
print('One mine = one ore. No surface metal ore nodes. No rope traversal.')
