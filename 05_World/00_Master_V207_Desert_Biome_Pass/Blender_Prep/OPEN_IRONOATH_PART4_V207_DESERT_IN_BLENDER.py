import bpy, os
base=os.path.dirname(__file__)
for name in ["IronOath_v212_PART4_V207_DESERT_CACTUS_POINTS.obj","IronOath_v212_PART4_V207_DESERT_SCRUB_POINTS.obj"]:
    p=os.path.join(base,name)
    if os.path.exists(p): bpy.ops.wm.obj_import(filepath=p)
print("IronOath PART 4 V207 Desert Biome Pass loaded")
