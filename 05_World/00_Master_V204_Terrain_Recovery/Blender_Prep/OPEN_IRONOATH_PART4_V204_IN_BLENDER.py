# IronOath v212 PART 4 / V204 Terrain Recovery
# Run in Blender: Scripting -> Open -> Run Script
import bpy, os, json
from mathutils import Vector
BASE=os.path.dirname(os.path.abspath(__file__))

def clean():
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)

def mat(name, rgba, rough=0.8, alpha=1.0):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color=(*rgba[:3],alpha); m.roughness=rough
    return m

def import_ply(fn,name,material=None):
    path=os.path.join(BASE,fn)
    try: bpy.ops.wm.ply_import(filepath=path)
    except Exception:
        bpy.ops.import_mesh.ply(filepath=path)
    ob=bpy.context.object; ob.name=name
    if material: ob.data.materials.append(material)
    return ob

def import_obj(fn):
    path=os.path.join(BASE,fn)
    try: bpy.ops.wm.obj_import(filepath=path)
    except Exception: bpy.ops.import_scene.obj(filepath=path)

clean()
scene=bpy.context.scene
scene.unit_settings.system='METRIC'; scene.unit_settings.scale_length=1.0
terrain=import_ply('IronOath_v212_PART4_V204_FINAL_WEB_RUNTIME_TERRAIN_16x9km.ply','IO_V204_FinalTerrain',mat('Terrain',(0.34,0.29,0.22,1)))
water=import_ply('IronOath_v212_PART4_V204_WATER_SURFACE.ply','IO_V204_Water',mat('Water',(0.08,0.28,0.50,1),rough=.25,alpha=.65))
water.show_transparent=True
import_obj('IronOath_v212_PART4_V204_ROADS_FINAL_CENTERLINES.obj')
# make imported road curves/edges visible in viewport when possible
for o in bpy.context.selected_objects:
    if o.name.startswith('road_') and hasattr(o,'show_in_front'): o.show_in_front=True
# Add scale markers
for x,y,label in [(0,0,'WORLD_CENTER'),(-8000,-4500,'SW'),(8000,4500,'NE')]:
    bpy.ops.object.empty_add(type='PLAIN_AXES',location=(x,y,0)); bpy.context.object.name=label
# organize camera
bpy.ops.object.camera_add(location=(0,-11500,10500),rotation=(0.72,0,0))
cam=bpy.context.object; cam.name='IO_V204_QA_Camera'; scene.camera=cam
print('IRONOATH V204 loaded: 16x9 km final WebPreview terrain + water + road centerlines.')
