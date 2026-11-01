import bpy, math, os
from mathutils import Vector
# IronOath V212.4 physical map prop generator. Creates 6 rigid paper panels + armature and basic fold/unfold actions.
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
W,H=0.576,0.324; COLS,ROWS=3,2; PW,PH=W/COLS,H/ROWS
# Armature
bpy.ops.object.armature_add(enter_editmode=True, location=(0,0,0))
arm=bpy.context.object; arm.name='SK_IO_PhysicalMap_V212_4'
eb=arm.data.edit_bones; root=eb[0]; root.name='map_root'; root.head=(0,0,-.02); root.tail=(0,0,.02)
for r in range(ROWS):
  for c in range(COLS):
    name=f'panel_{r}_{c}'
    b=eb.new(name)
    x=-W/2+c*PW+PW/2; z=H/2-r*PH-PH/2
    b.head=(x,0,z-PH*.15); b.tail=(x,0,z+PH*.15); b.parent=root
bpy.ops.object.mode_set(mode='OBJECT')
# panels as rigid skinned quads
for r in range(ROWS):
  for c in range(COLS):
    x0=-W/2+c*PW; x1=x0+PW; z1=H/2-r*PH; z0=z1-PH
    verts=[(x0,0,z0),(x1,0,z0),(x1,0,z1),(x0,0,z1)]
    mesh=bpy.data.meshes.new(f'M_panel_{r}_{c}'); mesh.from_pydata(verts,[],[(0,1,2,3)]); mesh.update()
    o=bpy.data.objects.new(f'panel_{r}_{c}',mesh); bpy.context.collection.objects.link(o)
    mod=o.modifiers.new('Armature','ARMATURE'); mod.object=arm
    vg=o.vertex_groups.new(name=f'panel_{r}_{c}'); vg.add([0,1,2,3],1.0,'REPLACE')
    # UV into 3x2 atlas
    uv=mesh.uv_layers.new(name='UVMap'); poly=mesh.polygons[0]
    u0,u1=c/COLS,(c+1)/COLS; v0,v1=1-(r+1)/ROWS,1-r/ROWS
    coords=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
    for li,co in zip(poly.loop_indices,coords): uv.data[li].uv=co
# Helpers
bpy.context.view_layer.objects.active=arm; arm.select_set(True); bpy.ops.object.mode_set(mode='POSE')
for pb in arm.pose.bones: pb.rotation_mode='XYZ'
def key(action_name, frames):
  act=bpy.data.actions.new(action_name); arm.animation_data_create(); arm.animation_data.action=act
  for fr,poses in frames:
    bpy.context.scene.frame_set(fr)
    for bn,rot in poses.items():
      pb=arm.pose.bones.get(bn)
      if pb: pb.rotation_euler=rot; pb.keyframe_insert('rotation_euler',frame=fr)
  return act
# Blockout fold: side columns accordion toward center + top row folds down. Exact collision/paper bending to polish in Blender.
closed={}
for r in range(ROWS):
  closed[f'panel_{r}_0']=(0,0, math.radians(168 if r==0 else -168))
  closed[f'panel_{r}_1']=(0,0,0)
  closed[f'panel_{r}_2']=(0,0, math.radians(-168 if r==0 else 168))
for c in range(COLS): closed[f'panel_0_{c}']=(math.radians(170),0,closed.get(f'panel_0_{c}',(0,0,0))[2])
open_pose={f'panel_{r}_{c}':(0,0,0) for r in range(ROWS) for c in range(COLS)}
key('A_IO_MapProp_Unfold',[(1,closed),(12,closed),(42,open_pose)])
key('A_IO_MapProp_Fold',[(1,open_pose),(30,closed)])
key('A_IO_MapProp_Hold',[(1,open_pose),(60,open_pose)])
bpy.ops.object.mode_set(mode='OBJECT')
bpy.context.scene.frame_start=1; bpy.context.scene.frame_end=60
out=os.path.join(os.path.dirname(bpy.data.filepath) if bpy.data.filepath else os.getcwd(),'IronOath_PhysicalMap_V212_4.blend')
bpy.ops.wm.save_as_mainfile(filepath=out)
print('V212.4 physical map prop generated:',out)
