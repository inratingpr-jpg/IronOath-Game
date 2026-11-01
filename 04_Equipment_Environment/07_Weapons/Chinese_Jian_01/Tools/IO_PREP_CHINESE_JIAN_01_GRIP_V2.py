import bpy, os
from mathutils import Vector
HERE=os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd()
SOURCE_FBX=os.path.normpath(os.path.join(HERE,'..','Source','SM_IO_Chinese_Jian_01.fbx'))
FEMALE_B_FBX=os.environ.get('IRONOATH_FEMALE_B_FBX','')

bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.fbx(filepath=SOURCE_FBX, automatic_bone_orientation=False)
meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
if not meshes: raise RuntimeError('Jian mesh not imported')
name_map={'tripo_part_0':'SM_IO_Jian_Blade','tripo_part_1':'SM_IO_Jian_Hilt_A','tripo_part_2':'SM_IO_Jian_Grip','tripo_part_3':'SM_IO_Jian_Guard','tripo_part_4':'SM_IO_Jian_Pommel','tripo_part_5':'SM_IO_Jian_Hilt_D'}
for o in meshes:
    for key,new in name_map.items():
        if key in o.name: o.name=new; break

def wb(o):
    pts=[o.matrix_world@Vector(c) for c in o.bound_box]
    return Vector((min(p.x for p in pts),min(p.y for p in pts),min(p.z for p in pts))), Vector((max(p.x for p in pts),max(p.y for p in pts),max(p.z for p in pts)))

def mk(name,loc,size=.035):
    e=bpy.data.objects.new(name,None);e.empty_display_type='ARROWS';e.empty_display_size=size;e.location=loc;bpy.context.collection.objects.link(e);return e

grip=next((o for o in meshes if o.name=='SM_IO_Jian_Grip'),None)
blade=next((o for o in meshes if o.name=='SM_IO_Jian_Blade'),None)
if grip is None or blade is None: raise RuntimeError('Expected blade/grip parts not found')
glo,ghi=wb(grip); grip_center=(glo+ghi)*0.5
blo,bhi=wb(blade); ext=bhi-blo; axis=max(range(3),key=lambda i:ext[i])
center=(blo+bhi)*0.5
# blade endpoint nearer grip is base
p0=center.copy();p1=center.copy();p0[axis]=blo[axis];p1[axis]=bhi[axis]
near=p0 if (p0-grip_center).length<(p1-grip_center).length else p1
far=p1 if near==p0 else p0
sign=1 if far[axis]>near[axis] else -1
base=near.copy(); base[axis]+=sign*0.067*ext[axis]  # move ~5 cm away from guard on this asset
# Tip inset slightly from geometry point
tip=far.copy(); tip[axis]-=sign*0.008*ext[axis]
mk('Grip_R',grip_center,.045);mk('Trace_Base',base,.035);mk('Trace_Tip',tip,.035)
root=bpy.data.objects.new('SM_IO_Chinese_Jian_01_ROOT',None);bpy.context.collection.objects.link(root)
for o in meshes+[bpy.data.objects['Grip_R'],bpy.data.objects['Trace_Base'],bpy.data.objects['Trace_Tip']]:
    mw=o.matrix_world.copy();o.parent=root;o.matrix_world=mw

print('JIAN V2 markers created')
print('Grip_R world:',tuple(round(v,5) for v in grip_center))
print('Trace_Base:',tuple(round(v,5) for v in base),'Trace_Tip:',tuple(round(v,5) for v in tip))
if FEMALE_B_FBX and os.path.exists(FEMALE_B_FBX):
    # Keep sword selected-independent; import character for visual QA only.
    bpy.ops.import_scene.fbx(filepath=FEMALE_B_FBX, automatic_bone_orientation=False)
    arm=next((o for o in bpy.context.scene.objects if o.type=='ARMATURE'),None)
    if arm and 'hand_r' in arm.data.bones:
        print('Female B imported; hand_r bone found. Perform visual palm/finger QA before locking SCK_Hand_R_Primary.')
    else:
        print('Female B imported but hand_r was not found; inspect skeleton mapping.')
else:
    print('Female B FBX not supplied. Item-space grip is calibrated; character-side visual calibration remains pending.')
