# IronOath v212 — PART4 V211.6 Natural Cave Pass
# Blender: Scripting -> Run Script. Static placement/proportion review helper.
import bpy
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
terrain=ROOT/'00_Master_V204_Terrain_Recovery'/'Blender_Prep'/'IronOath_v212_PART4_V204_FINAL_WEB_RUNTIME_TERRAIN_16x9km.ply'
caves=HERE.parent/'Assets'/'IronOath_V211_6_NATURAL_CAVE_WORLD_PROXIES.glb'
mines=ROOT/'00_Master_V211_5_Mine_Resource_Pass'/'Assets'/'IronOath_V211_5_MINE_WORLD_PROXIES.glb'
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
bpy.ops.wm.ply_import(filepath=str(terrain))
if bpy.context.selected_objects: bpy.context.selected_objects[0].name='IO_WORLD_TERRAIN_V208_BASE'
bpy.ops.import_scene.gltf(filepath=str(caves))
if mines.exists(): bpy.ops.import_scene.gltf(filepath=str(mines))
for o in bpy.context.scene.objects:
    if 'TERRAIN_CUTTER' in o.name or 'VOLUME' in o.name or 'HAZARD' in o.name or 'ZONE' in o.name:
        o.display_type='WIRE'; o.show_in_front=True
print('IronOath V211.6 natural caves loaded with V211.5 mine proxies. Caves contain NO metal ore nodes. Terrain boolean/visibility cut is still a final integration task.')
