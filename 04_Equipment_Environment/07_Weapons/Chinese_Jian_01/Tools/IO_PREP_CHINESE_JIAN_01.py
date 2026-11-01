import bpy, os, math
from mathutils import Vector

# Run in a clean Blender file. Change SOURCE_FBX if needed.
HERE = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd()
SOURCE_FBX = os.path.normpath(os.path.join(HERE, '..', 'Source', 'SM_IO_Chinese_Jian_01.fbx'))

# clear scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

bpy.ops.import_scene.fbx(filepath=SOURCE_FBX, automatic_bone_orientation=False)
meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
if not meshes:
    raise RuntimeError('No mesh objects imported')

# deterministic names from source part IDs; part_0 is the long blade section by measured FBX bounds.
name_map={
 'tripo_part_0':'SM_IO_Jian_Blade',
 'tripo_part_1':'SM_IO_Jian_Hilt_A',
 'tripo_part_2':'SM_IO_Jian_Hilt_B',
 'tripo_part_3':'SM_IO_Jian_Guard',
 'tripo_part_4':'SM_IO_Jian_Hilt_C',
 'tripo_part_5':'SM_IO_Jian_Hilt_D',
}
for o in meshes:
    for key,new in name_map.items():
        if key in o.name:
            o.name=new; break

# world bounding helpers
def world_bbox(obj):
    pts=[obj.matrix_world @ Vector(c) for c in obj.bound_box]
    lo=Vector((min(p.x for p in pts),min(p.y for p in pts),min(p.z for p in pts)))
    hi=Vector((max(p.x for p in pts),max(p.y for p in pts),max(p.z for p in pts)))
    return lo,hi

blade=next((o for o in meshes if o.name=='SM_IO_Jian_Blade'), max(meshes,key=lambda o:max((world_bbox(o)[1]-world_bbox(o)[0]))))
hilt=[o for o in meshes if o!=blade]

blo,bhi=world_bbox(blade)
# Identify blade long axis by largest world extent.
ext=bhi-blo
axis=max(range(3),key=lambda i:ext[i])
# Hilt center from all non-blade bounds.
hpts=[]
for o in hilt:
    lo,hi=world_bbox(o);hpts.extend([lo,hi])
hc=Vector(tuple((min(p[i] for p in hpts)+max(p[i] for p in hpts))/2 for i in range(3)))
# Two blade endpoints; the endpoint closer to hilt is Trace_Base.
center=(blo+bhi)*0.5
p0=center.copy();p1=center.copy();p0[axis]=blo[axis];p1[axis]=bhi[axis]
base=p0 if (p0-hc).length < (p1-hc).length else p1
tip=p1 if base==p0 else p0
# pull Trace_Base slightly inside blade, Trace_Tip slightly inside the point
sign=1.0 if tip[axis]>base[axis] else -1.0
base[axis]+=sign*0.01*ext[axis]
tip[axis]-=sign*0.005*ext[axis]

def empty(name,loc):
    e=bpy.data.objects.new(name,None);e.empty_display_type='ARROWS';e.empty_display_size=0.04;e.location=loc;bpy.context.collection.objects.link(e);return e
empty('Grip_R',hc)
empty('Trace_Base',base)
empty('Trace_Tip',tip)
empty('Sheath_Mouth',base)

# root collection and friendly scene markers
root=bpy.data.objects.new('SM_IO_Chinese_Jian_01_ROOT',None);bpy.context.collection.objects.link(root)
for o in meshes:
    # retain imported transforms; parenting preserves world transform
    mw=o.matrix_world.copy();o.parent=root;o.matrix_world=mw
for n in ['Grip_R','Trace_Base','Trace_Tip','Sheath_Mouth']:
    o=bpy.data.objects.get(n);mw=o.matrix_world.copy();o.parent=root;o.matrix_world=mw

print('IronOath Jian prep complete')
print('Mesh objects:',len(meshes))
print('Trace_Base:',tuple(round(v,4) for v in base))
print('Trace_Tip:',tuple(round(v,4) for v in tip))
print('Grip_R:',tuple(round(v,4) for v in hc))
print('NEXT: visually calibrate Grip_R in Female B hand and export FBX with empties as sockets if your pipeline supports it.')
