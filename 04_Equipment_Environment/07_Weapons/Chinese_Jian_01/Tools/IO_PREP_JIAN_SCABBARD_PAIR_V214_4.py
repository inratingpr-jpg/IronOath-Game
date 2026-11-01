# IronOath V214.4 — Jian + Scabbard pairing helper
# Run in Blender after extracting the project. It does NOT overwrite either source FBX.
import bpy, os
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) if '__file__' in globals() else r"C:\\IronOath\\04_Equipment_Environment\\07_Weapons\\Chinese_Jian_01"
SWORD_FBX = os.path.join(ROOT, 'Source', 'SM_IO_Chinese_Jian_01.fbx')
SCABBARD_FBX = os.path.join(ROOT, 'Scabbard', 'Source', 'SM_IO_Chinese_Jian_Scabbard_01.fbx')
APPLY_PROVISIONAL_LENGTH_FIX = False
PROVISIONAL_SCABBARD_Y_SCALE = 0.751468
SWORD_SHEATH_MOUTH_Y_M = 0.704


def import_fbx(path):
    before=set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=path)
    return [o for o in bpy.data.objects if o not in before]

sword=import_fbx(SWORD_FBX)
scab=import_fbx(SCABBARD_FBX)
for o in sword:o['IronOathRole']='Jian_Source'
for o in scab:o['IronOathRole']='Scabbard_Source'

# Do not uniformly scale: the source opening/cross-section is already close to blade width.
# Only the long axis is a candidate for correction, and only after visual inspection.
if APPLY_PROVISIONAL_LENGTH_FIX:
    for o in scab:
        if o.type=='MESH':
            o.scale.y *= PROVISIONAL_SCABBARD_Y_SCALE

# QA markers. Source scabbard tip is near local Y=0; mouth candidate is near local +Y end.
def empty(name, loc):
    e=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(e);e.empty_display_type='AXES';e.empty_display_size=.04;e.location=loc;return e
empty('IO_Jian_Sheath_Mouth_Target',(0,SWORD_SHEATH_MOUTH_Y_M,0))
empty('IO_Scabbard_Tip_Candidate',(0,0,0))
empty('IO_Scabbard_Mouth_Candidate',(0,0.998046875,0))
print('IronOath V214.4: Jian/scabbard sources imported. Visual QA required before applying length correction or exporting game-ready FBX.')
