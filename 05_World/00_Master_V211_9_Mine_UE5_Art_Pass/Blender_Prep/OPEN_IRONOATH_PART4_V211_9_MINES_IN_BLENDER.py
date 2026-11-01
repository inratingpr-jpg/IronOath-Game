import bpy, os
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
# Clear scene
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
for fn in [
    ROOT/'Assets/IronOath_V211_9_22_MINE_ROCK_SHELLS.glb',
    ROOT/'Assets/IronOath_V211_9_22_TERRAIN_CUTTERS.glb',
    ROOT/'Assets/IronOath_V211_9_22_MINE_COLLISION_PROXIES.glb',
    ROOT/'Assets/IronOath_V211_9_22_NAVMESH_FLOOR_PROXIES.glb']:
    bpy.ops.import_scene.gltf(filepath=str(fn))
print('V211.9 imported. Units are meters. Terrain cutters are BOOLEAN/VISIBILITY GUIDES; do not ship them.')
print('No rope traversal. One mine = one ore. Surface metal ore gathering remains disabled.')
