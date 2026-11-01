import bpy, os, math
from mathutils import Vector
ROOT = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else bpy.path.abspath('//')

def import_obj(path):
    before=set(bpy.data.objects)
    # Blender 4.x operator
    if hasattr(bpy.ops.wm, 'obj_import'):
        bpy.ops.wm.obj_import(filepath=path)
    else:
        bpy.ops.import_scene.obj(filepath=path)
    return [o for o in bpy.data.objects if o not in before]

# New clean scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.unit_settings.length_unit='METERS'
scene.unit_settings.scale_length=1.0

plane=import_obj(os.path.join(ROOT,'IronOath_World_16x9_REFERENCE_PLANE.obj'))
grid=import_obj(os.path.join(ROOT,'IronOath_World_16x9_GRID_1KM.obj'))
roads=import_obj(os.path.join(ROOT,'IronOath_World_ROADS_CENTERLINES_V203.obj'))
for o in plane: o.name='WORLD_REFERENCE_16x9_NOT_TERRAIN'
for o in grid: o.name='WORLD_GRID_1KM'
for o in roads: o.name='WORLD_ROADS_CENTERLINES'

# Top orthographic camera for 16x9 km layout inspection.
bpy.ops.object.camera_add(location=(0,0,18000), rotation=(0,0,0))
cam=bpy.context.object
cam.name='CAM_WORLD_TOP_V203'
cam.rotation_euler=(0,0,0)
# Blender camera points along local -Z; no rotation gives top-down from +Z.
cam.data.type='ORTHO'
cam.data.ortho_scale=18000
scene.camera=cam

# Sun for orientation only.
bpy.ops.object.light_add(type='SUN', location=(0,0,1000))
sun=bpy.context.object
sun.name='SUN_REFERENCE_ONLY'
sun.rotation_euler=(math.radians(25),math.radians(-20),math.radians(25))

print('IRONOATH V203: layout guide loaded.')
print('World bounds: X -8000..8000 m, Y -4500..4500 m.')
print('WARNING: Reference plane is NOT physical terrain. Canonical 16x9 heightmap/mesh is still required for relief QA.')
