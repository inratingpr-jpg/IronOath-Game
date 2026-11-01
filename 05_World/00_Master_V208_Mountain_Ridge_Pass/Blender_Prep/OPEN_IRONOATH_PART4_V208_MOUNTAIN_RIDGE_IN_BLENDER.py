import bpy, os
base=os.path.dirname(__file__)
p=os.path.join(base,"IronOath_v212_PART4_V208_RIDGE_POINTS.obj")
if os.path.exists(p): bpy.ops.wm.obj_import(filepath=p)
print("IronOath PART 4 V208 Mountain Ridge points loaded")
