# IronOath Female B v148 -- adds breast_l / breast_r bones only.
# It intentionally assigns NO vertex weights. Run only on a copy/working .blend, visually inspect placement,
# then paint weights manually and validate stress poses before export.
import bpy
from mathutils import Vector

mesh=max((o for o in bpy.context.scene.objects if o.type=='MESH'),key=lambda o:len(o.data.vertices))
arm=next((o for o in bpy.context.scene.objects if o.type=='ARMATURE'),None)
if arm is None: raise RuntimeError('No armature found')
# source-specific normalized coordinates established by v148 geometry audit
bbox=[mesh.matrix_world @ Vector(c) for c in mesh.bound_box]
minx,maxx=min(p.x for p in bbox),max(p.x for p in bbox)
miny,maxy=min(p.y for p in bbox),max(p.y for p in bbox)
minz,maxz=min(p.z for p in bbox),max(p.z for p in bbox)
h=maxz-minz; cx=(minx+maxx)/2; cy=(miny+maxy)/2
placements={
 'breast_l':((cx+0.047*h,cy-0.030*h,minz+0.755*h),(cx+0.047*h,cy-0.074*h,minz+0.755*h)),
 'breast_r':((cx-0.047*h,cy-0.030*h,minz+0.755*h),(cx-0.047*h,cy-0.074*h,minz+0.755*h)),
}
bpy.context.view_layer.objects.active=arm; arm.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
parent=arm.data.edit_bones.get('spine_03')
if parent is None: raise RuntimeError('spine_03 not found')
for name,(head,tail) in placements.items():
    if arm.data.edit_bones.get(name): continue
    b=arm.data.edit_bones.new(name); b.head=arm.matrix_world.inverted() @ Vector(head); b.tail=arm.matrix_world.inverted() @ Vector(tail); b.parent=parent; b.use_connect=False
bpy.ops.object.mode_set(mode='OBJECT')
print('IRONOATH_V148_SECONDARY_BONES_ADDED_NO_WEIGHTS')
