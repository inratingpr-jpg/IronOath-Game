# IronOath v212 — PART4 V211.5 mine pass
# Blender: Scripting -> Run Script. Static review helper only.
import bpy
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
terrain=ROOT/'00_Master_V204_Terrain_Recovery'/'Blender_Prep'/'IronOath_v212_PART4_V204_FINAL_WEB_RUNTIME_TERRAIN_16x9km.ply'
proxy=HERE.parent/'Assets'/'IronOath_V211_5_MINE_WORLD_PROXIES.glb'
# clean scene
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
# terrain
bpy.ops.wm.ply_import(filepath=str(terrain))
if bpy.context.selected_objects:
    bpy.context.selected_objects[0].name='IO_WORLD_TERRAIN_V208_BASE'
# mine proxies
bpy.ops.import_scene.gltf(filepath=str(proxy))
for o in bpy.context.selected_objects:
    if 'TUNNEL_VOLUME' in o.name:
        o.display_type='WIRE'; o.show_in_front=True
print('IronOath V211.5 mines loaded. NOTE: tunnel volumes are planning proxies; heightfield is not boolean-cut here.')
