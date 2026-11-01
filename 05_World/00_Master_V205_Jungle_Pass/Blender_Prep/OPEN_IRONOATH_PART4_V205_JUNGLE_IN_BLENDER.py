import bpy, os
base=os.path.dirname(__file__)
for name in ["IronOath_v212_PART4_V205_JUNGLE_TREES_POINTS.obj","IronOath_v212_PART4_V205_JUNGLE_UNDERSTORY_POINTS.obj"]:
    path=os.path.join(base,name)
    if os.path.exists(path):
        bpy.ops.wm.obj_import(filepath=path)
print("IronOath PART 4 V205 Jungle Pass loaded")
