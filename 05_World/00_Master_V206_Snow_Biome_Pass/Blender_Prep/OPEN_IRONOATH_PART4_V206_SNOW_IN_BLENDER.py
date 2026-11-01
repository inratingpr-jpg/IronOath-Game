import bpy, os
base=os.path.dirname(__file__)
for n in ["IronOath_v212_PART4_V206_SNOW_CONIFERS_POINTS.obj","IronOath_v212_PART4_V206_SNOW_SHRUBS_POINTS.obj"]:
    p=os.path.join(base,n)
    if os.path.exists(p): bpy.ops.wm.obj_import(filepath=p)
print("IronOath PART 4 V206 Snow Biome Pass loaded")
