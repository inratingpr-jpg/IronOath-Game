import bpy, json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
proxy=HERE.parent/'Assets'/'IronOath_V211_8_22_MINE_ENTRANCE_INTERIOR_PROXIES.glb'
cuts=HERE.parent/'Assets'/'IronOath_V211_8_22_MINE_TERRAIN_CUT_GUIDES.glb'
# Clear scene
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=str(proxy))
for o in bpy.context.selected_objects: o['IronOathRole']='MineEntranceInteriorProxy'
bpy.ops.import_scene.gltf(filepath=str(cuts))
for o in bpy.context.selected_objects:
    o['IronOathRole']='LandscapeVisibilityCutGuide'
    o.display_type='WIRE'
print('IronOath V211.8: 22 mine structural proxies + terrain cut guides loaded.')
