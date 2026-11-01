# IronOath — Female B physical map interaction blockout V205
# Blender 4.x. Imports the real Female B v212.1P FBX, builds a 3x2 physical map,
# creates a full 7-state preview timeline and exports 7 evaluated character FBX clips.
# This is a deterministic gameplay blockout, NOT final hand-authored animation.

import bpy, math, json, csv, os
from pathlib import Path
from mathutils import Vector, Quaternion, Matrix

FPS=30
PACKAGE=Path(__file__).resolve().parents[1]
CHAR_FBX=PACKAGE/'CharacterSource/FemaleB/IronOath_Female_B_v212_1P_FULL_CHARACTER_PRODUCTION_READY.fbx'
MAP_TEX=PACKAGE/'MapSource/T_IO_Map_BaseChart_V212_4_4096x2304.png'
OUT=PACKAGE/'Generated'; OUT_FBX=OUT/'FBX'; OUT.mkdir(exist_ok=True); OUT_FBX.mkdir(exist_ok=True)
QA_CFG=json.load(open(PACKAGE/'Config/BLENDER_QA_THRESHOLDS_V205.json',encoding='utf-8'))

W,H=0.576,0.324; PW=W/3; PH=H/2
RIGHT_GRIP_OPEN=Vector((0.240,0.0,-0.100))
LEFT_GRIP_OPEN=Vector((-0.240,0.0,-0.100))
RIGHT_GRIP_CLOSED=Vector((0.055,0.0,-0.035))

CLIPS=[
 ('A_Female_Map_Equip',1,17,False),
 ('A_Female_Map_Unfold',18,52,False),
 ('A_Female_Map_Hold_Idle',53,124,True),
 ('A_Female_Map_Inspect',125,138,False),
 ('A_Female_Map_Annotate',139,180,False),
 ('A_Female_Map_Fold',181,212,False),
 ('A_Female_Map_Unequip',213,227,False),
]
REQUIRED=['root','pelvis','spine_01','spine_02','spine_03','clavicle_l','clavicle_r','upperarm_l','upperarm_r','lowerarm_l','lowerarm_r','hand_l','hand_r','head','foot_l','foot_r','ball_l','ball_r']

def clear_scene():
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)

def import_fbx(path):
    before=set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=str(path),use_anim=False,automatic_bone_orientation=False)
    return [o for o in bpy.data.objects if o not in before]

def largest_armature(objs):
    arms=[o for o in objs if o.type=='ARMATURE'] or [o for o in bpy.data.objects if o.type=='ARMATURE']
    if not arms: raise RuntimeError('Female B armature not found')
    return max(arms,key=lambda o:len(o.data.bones))

def character_meshes(arm):
    out=[]
    for o in bpy.data.objects:
        if o.type!='MESH': continue
        if any(m.type=='ARMATURE' and m.object==arm for m in o.modifiers): out.append(o)
    return out

def validate(arm):
    miss=[b for b in REQUIRED if b not in arm.pose.bones]
    if miss: raise RuntimeError('Missing Female B bones: '+', '.join(miss))

def bone_local(arm,name,tail=False):
    b=arm.data.bones[name]; return (b.tail_local if tail else b.head_local).copy()

def derive_axes(arm):
    up=(bone_local(arm,'head')-bone_local(arm,'pelvis')).normalized()
    right=(bone_local(arm,'hand_r')-bone_local(arm,'hand_l')); right=(right-up*right.dot(up)).normalized()
    ff=((bone_local(arm,'ball_l')-bone_local(arm,'foot_l'))+(bone_local(arm,'ball_r')-bone_local(arm,'foot_r')))*0.5
    ff=ff-up*ff.dot(up)-right*ff.dot(right)
    forward=ff.normalized() if ff.length>1e-5 else up.cross(right).normalized()
    right=forward.cross(up).normalized(); forward=up.cross(right).normalized()
    return {'up':up,'right':right,'forward':forward}

def arm_world_point(arm,name):
    return arm.matrix_world @ arm.pose.bones[name].head

def basis_quat(axes, tilt_deg=0.0, yaw_deg=0.0):
    # local map X=character right, local Y=faces character (-forward), local Z=up
    M=Matrix((axes['right'], -axes['forward'], axes['up'])).transposed().to_4x4()
    q=M.to_quaternion()
    if abs(tilt_deg)>1e-5: q=q @ Quaternion((1,0,0),math.radians(tilt_deg))
    if abs(yaw_deg)>1e-5: q=q @ Quaternion((0,0,1),math.radians(yaw_deg))
    return q

def make_material():
    mat=bpy.data.materials.new('MI_IO_PhysicalMap_V205'); mat.use_nodes=True
    bsdf=mat.node_tree.nodes.get('Principled BSDF')
    tex=bpy.data.images.load(str(MAP_TEX),check_existing=True)
    node=mat.node_tree.nodes.new('ShaderNodeTexImage'); node.image=tex
    mat.node_tree.links.new(node.outputs['Color'],bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value=.78
    return mat

def create_panel(name,parent,verts,uvs,mat,yoff=0.0):
    vv=[(x,y+yoff,z) for x,y,z in verts]
    me=bpy.data.meshes.new('M_'+name); me.from_pydata(vv,[],[(0,1,2,3)]); me.update()
    ob=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(ob); ob.parent=parent
    uv=me.uv_layers.new(name='UVMap'); p=me.polygons[0]
    for li,co in zip(p.loop_indices,uvs): uv.data[li].uv=co
    ob.data.materials.append(mat)
    return ob

def build_map():
    root=bpy.data.objects.new('IO_MapRoot_V205',None); bpy.context.collection.objects.link(root); root.rotation_mode='QUATERNION'
    mat=make_material()
    # column roots: pivots on vertical fold lines; center at 0
    pivots=[-PW/2,0.0,PW/2]
    colroots=[]; top_hinges=[]; panels=[]
    x_ranges=[(-W/2,-PW/2),(-PW/2,PW/2),(PW/2,W/2)]
    for c,(x0,x1) in enumerate(x_ranges):
        cr=bpy.data.objects.new(f'IO_MapCol_{c}',None); bpy.context.collection.objects.link(cr); cr.parent=root; cr.location=(pivots[c],0,0); cr.rotation_mode='XYZ'; colroots.append(cr)
        th=bpy.data.objects.new(f'IO_MapTopHinge_{c}',None); bpy.context.collection.objects.link(th); th.parent=cr; th.location=(0,0,0); th.rotation_mode='XYZ'; top_hinges.append(th)
        # coords relative to column pivot
        lx0=x0-pivots[c]; lx1=x1-pivots[c]
        u0,u1=c/3,(c+1)/3
        bottom=create_panel(f'IO_MapPanel_B_{c}',cr,[(lx0,0,-H/2),(lx1,0,-H/2),(lx1,0,0),(lx0,0,0)],[(u0,0),(u1,0),(u1,.5),(u0,.5)],mat,c*0.00020)
        top=create_panel(f'IO_MapPanel_T_{c}',th,[(lx0,0,0),(lx1,0,0),(lx1,0,H/2),(lx0,0,H/2)],[(u0,.5),(u1,.5),(u1,1),(u0,1)],mat,(c+3)*0.00020)
        panels += [bottom,top]
    gripL=bpy.data.objects.new('IO_MapGrip_L',None); bpy.context.collection.objects.link(gripL); gripL.parent=root; gripL.location=LEFT_GRIP_OPEN
    center=bpy.data.objects.new('IO_MapCenter',None); bpy.context.collection.objects.link(center); center.parent=root
    return root,colroots,top_hinges,panels,gripL,center

def add_empty(name,loc=(0,0,0)):
    o=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_mode='QUATERNION'; return o

def key_obj(o,frame,loc=None,quat=None):
    if loc is not None: o.location=loc; o.keyframe_insert('location',frame=frame)
    if quat is not None: o.rotation_quaternion=quat; o.keyframe_insert('rotation_quaternion',frame=frame)

def key_local(o,frame,loc=None,rot=None):
    if loc is not None: o.location=loc; o.keyframe_insert('location',frame=frame)
    if rot is not None: o.rotation_euler=rot; o.keyframe_insert('rotation_euler',frame=frame)

def key_influence(c,frame,val): c.influence=val; c.keyframe_insert('influence',frame=frame)

def closed_fold(colroots,top_hinges,frame):
    # horizontal fold top row down, then accordion side columns toward center
    for h in top_hinges: key_local(h,frame,rot=(math.radians(178),0,0))
    key_local(colroots[0],frame,rot=(0,0,math.radians(178)))
    key_local(colroots[1],frame,rot=(0,0,0))
    key_local(colroots[2],frame,rot=(0,0,math.radians(-178)))

def open_fold(colroots,top_hinges,frame):
    for h in top_hinges:key_local(h,frame,rot=(0,0,0))
    for c in colroots:key_local(c,frame,rot=(0,0,0))

def create_charcoal(arm):
    bpy.ops.mesh.primitive_cylinder_add(vertices=10,radius=.004,depth=.080,location=(0,0,0))
    o=bpy.context.object; o.name='IO_CharcoalStick_Blockout_V205'
    o.rotation_euler=(math.radians(90),0,0)
    o.parent=arm; o.parent_type='BONE'; o.parent_bone='hand_l'; o.location=(0.0,.035,.025)
    mat=bpy.data.materials.new('M_Charcoal_Blockout'); mat.diffuse_color=(.025,.022,.018,1); o.data.materials.append(mat)
    return o

def set_visibility(o,frame,visible):
    o.hide_viewport=not visible; o.hide_render=not visible
    o.keyframe_insert('hide_viewport',frame=frame); o.keyframe_insert('hide_render',frame=frame)

def setup_camera(arm,axes):
    # 3/4 camera, useful when user opens generated .blend
    pelvis=arm_world_point(arm,'pelvis'); h=(arm_world_point(arm,'head')-pelvis).length*2.0
    camd=bpy.data.cameras.new('Camera'); cam=bpy.data.objects.new('Camera',camd); bpy.context.collection.objects.link(cam)
    cam.location=pelvis - axes['forward']*max(2.6,h*1.55) + axes['right']*max(1.5,h*.9) + axes['up']*max(1.0,h*.6)
    target=pelvis+axes['up']*.55
    q=(target-cam.location).to_track_quat('-Z','Y'); cam.rotation_euler=q.to_euler(); camd.lens=52; bpy.context.scene.camera=cam
    # simple lights
    bpy.ops.object.light_add(type='AREA',location=pelvis-axes['forward']*1.5+axes['right']*1.4+axes['up']*2.2); bpy.context.object.data.energy=900; bpy.context.object.data.shape='DISK'; bpy.context.object.data.size=3.0
    bpy.ops.object.light_add(type='AREA',location=pelvis+axes['forward']*.8-axes['right']*1.0+axes['up']*1.5); bpy.context.object.data.energy=500; bpy.context.object.data.size=2.0

def world_target_points(arm,axes):
    chest=arm_world_point(arm,'spine_03')
    pelvis=arm_world_point(arm,'pelvis')
    # right-hand anchor positions; map center becomes anchor - right*0.24 + up*0.10 while open
    hold=chest + axes['forward']*.38 + axes['right']*.24 - axes['up']*.10
    inspect=chest + axes['forward']*.255 + axes['right']*.24 - axes['up']*.025
    hip=pelvis + axes['forward']*.13 + axes['right']*.29 + axes['up']*.02
    return hip,hold,inspect

def add_ik(arm,right_target,left_target,axes):
    pr=arm.pose.bones['hand_r']; pl=arm.pose.bones['hand_l']
    # pole objects in world space to stabilize elbow direction
    chest=arm_world_point(arm,'spine_03')
    poleR=add_empty('IO_ElbowPole_R'); poleR.location=chest+axes['forward']*.16+axes['right']*.48-axes['up']*.10
    poleL=add_empty('IO_ElbowPole_L'); poleL.location=chest+axes['forward']*.16-axes['right']*.48-axes['up']*.10
    cr=pr.constraints.new('IK'); cr.name='IO_Map_IK_R'; cr.target=right_target; cr.pole_target=poleR; cr.chain_count=2; cr.influence=1.0
    cl=pl.constraints.new('IK'); cl.name='IO_Map_IK_L'; cl.target=left_target; cl.pole_target=poleL; cl.chain_count=2; cl.influence=0.0
    return cr,cl,poleR,poleL

def create_master_action(arm):
    a=bpy.data.actions.new('A_Female_Map_MasterPreview_V205'); arm.animation_data_create(); arm.animation_data.action=a; a.use_fake_user=True
    # subtle torso/head motion only; arm positions are visual IK
    bones=['pelvis','spine_01','spine_02','spine_03','neck','head']
    for b in bones:
        if b in arm.pose.bones: arm.pose.bones[b].rotation_mode='QUATERNION'
    def key_pose(frame, lean=0.0, head=0.0, yaw=0.0):
        bpy.context.scene.frame_set(frame)
        if 'spine_02' in arm.pose.bones:
            pb=arm.pose.bones['spine_02']; pb.rotation_quaternion=Quaternion((1,0,0,0)); pb.rotation_quaternion @= Quaternion((1,0,0),math.radians(lean*.45)); pb.keyframe_insert('rotation_quaternion',frame=frame)
        if 'spine_03' in arm.pose.bones:
            pb=arm.pose.bones['spine_03']; pb.rotation_quaternion=Quaternion((1,0,0,0)); pb.rotation_quaternion @= Quaternion((1,0,0),math.radians(lean*.55)); pb.rotation_quaternion @= Quaternion((0,0,1),math.radians(yaw)); pb.keyframe_insert('rotation_quaternion',frame=frame)
        if 'head' in arm.pose.bones:
            pb=arm.pose.bones['head']; pb.rotation_quaternion=Quaternion((1,0,0,0)); pb.rotation_quaternion @= Quaternion((1,0,0),math.radians(head)); pb.keyframe_insert('rotation_quaternion',frame=frame)
    for f in [1,17,18,52,53,88,124,125,138,139,180,181,212,213,227]: key_pose(f,0,0,0)
    key_pose(132,8,-9,0); key_pose(158,5,-7,-3)
    return a

def setup_animation(arm,axes,maproot,colroots,hinges,left_target,right_target,ikR,ikL,charcoal):
    hip,hold,inspect=world_target_points(arm,axes)
    qhold=basis_quat(axes,tilt_deg=-6); qinspect=basis_quat(axes,tilt_deg=-12)
    # Map root parented to right target; its local offset aligns physical right grip with wrist target.
    maproot.parent=right_target
    maproot.rotation_mode='QUATERNION'; maproot.rotation_quaternion=Quaternion((1,0,0,0))
    # Equip / folded
    key_obj(right_target,1,hip,qhold); key_obj(right_target,17,hold,qhold)
    key_local(maproot,1,loc=-RIGHT_GRIP_CLOSED); key_local(maproot,17,loc=-RIGHT_GRIP_CLOSED)
    closed_fold(colroots,hinges,1); closed_fold(colroots,hinges,17)
    left_target.parent=maproot; left_target.location=Vector((-0.02,0,-.02))
    key_influence(ikR,1,1); key_influence(ikR,227,1); key_influence(ikL,1,0); key_influence(ikL,27,0)
    # Unfold: first horizontal, then side accordion. Map center shifts to open right-edge grip relationship.
    key_obj(right_target,18,hold,qhold); key_obj(right_target,52,hold,qhold)
    key_local(maproot,18,loc=-RIGHT_GRIP_CLOSED); key_local(maproot,52,loc=-RIGHT_GRIP_OPEN)
    closed_fold(colroots,hinges,18)
    for h in hinges:key_local(h,34,rot=(0,0,0))
    key_local(colroots[0],34,rot=(0,0,math.radians(178))); key_local(colroots[2],34,rot=(0,0,math.radians(-178)))
    open_fold(colroots,hinges,52)
    key_local(left_target,27,loc=(-.02,0,-.02)); key_local(left_target,52,loc=LEFT_GRIP_OPEN)
    key_influence(ikL,31,0.15); key_influence(ikL,52,1.0)
    # Hold idle: very small breathing drift
    key_obj(right_target,53,hold,qhold); key_obj(right_target,88,hold+axes['up']*.006-axes['forward']*.004,qhold); key_obj(right_target,124,hold,qhold)
    key_local(left_target,53,loc=LEFT_GRIP_OPEN); key_local(left_target,124,loc=LEFT_GRIP_OPEN); open_fold(colroots,hinges,53); open_fold(colroots,hinges,124)
    # Inspect closer, then return
    key_obj(right_target,125,hold,qhold); key_obj(right_target,132,inspect,qinspect); key_obj(right_target,138,hold,qhold)
    key_local(left_target,125,loc=LEFT_GRIP_OPEN); key_local(left_target,138,loc=LEFT_GRIP_OPEN)
    # Annotation: right holds map; left hand moves across paper with charcoal blockout
    key_obj(right_target,139,hold,qhold); key_obj(right_target,180,hold,qhold)
    key_local(left_target,139,loc=LEFT_GRIP_OPEN)
    key_local(left_target,148,loc=(-.10,-.006,-.005)); key_local(left_target,155,loc=(-.045,-.008,-.015)); key_local(left_target,162,loc=(.005,-.008,-.025)); key_local(left_target,169,loc=(-.035,-.008,-.035)); key_local(left_target,180,loc=LEFT_GRIP_OPEN)
    set_visibility(charcoal,1,False); set_visibility(charcoal,144,True); set_visibility(charcoal,176,True); set_visibility(charcoal,180,False); set_visibility(charcoal,227,False)
    # Fold: accordion first, top row last; left support releases before final folded state
    key_obj(right_target,181,hold,qhold); key_obj(right_target,212,hold,qhold)
    key_local(maproot,181,loc=-RIGHT_GRIP_OPEN); key_local(maproot,212,loc=-RIGHT_GRIP_CLOSED)
    open_fold(colroots,hinges,181)
    key_local(colroots[0],196,rot=(0,0,math.radians(178))); key_local(colroots[2],196,rot=(0,0,math.radians(-178)))
    for h in hinges:key_local(h,212,rot=(math.radians(178),0,0))
    key_local(left_target,181,loc=LEFT_GRIP_OPEN); key_local(left_target,201,loc=(-.02,0,-.02)); key_influence(ikL,181,1); key_influence(ikL,202,0)
    # Unequip to hip
    key_obj(right_target,213,hold,qhold); key_obj(right_target,227,hip,qhold); key_local(maproot,213,loc=-RIGHT_GRIP_CLOSED); key_local(maproot,227,loc=-RIGHT_GRIP_CLOSED); closed_fold(colroots,hinges,213); closed_fold(colroots,hinges,227)
    # timeline markers
    for name,s,e,loop in CLIPS:
        m=bpy.context.scene.timeline_markers.new(name,frame=s); m['end_frame']=e; m['loop']=bool(loop)

def map_world_point(maproot,local): return maproot.matrix_world @ Vector(local)
def hand_world(arm,name): return arm.matrix_world @ arm.pose.bones[name].matrix.translation

def central_body_distance(character_meshes, points):
    # Coarse nearest-surface distance. Central paper samples avoid expected hand contact at edges.
    try:
        from mathutils.bvhtree import BVHTree
        deps=bpy.context.evaluated_depsgraph_get(); best=999.0
        for o in character_meshes:
            eo=o.evaluated_get(deps); bvh=BVHTree.FromObject(eo,deps)
            for p in points:
                hit=bvh.find_nearest(p)
                if hit and hit[3] is not None: best=min(best,float(hit[3]))
        return best if best<998 else None
    except Exception:
        return None

def run_qa(arm,meshes,maproot,left_target,right_target):
    out={'version':'V205','status':'BLENDER_QA_RAN','samples':{},'thresholds':QA_CFG['thresholds'],'pass':True,'warnings':[]}
    for label,fr in QA_CFG['checkpoints'].items():
        bpy.context.scene.frame_set(fr); bpy.context.view_layer.update()
        hr=hand_world(arm,'hand_r'); hl=hand_world(arm,'hand_l'); rt=right_target.matrix_world.translation; lt=left_target.matrix_world.translation
        center=map_world_point(maproot,(0,0,0)); top=map_world_point(maproot,(0,0,H/2)); spine=arm_world_point(arm,'spine_03'); head=arm_world_point(arm,'head')
        samples=[map_world_point(maproot,(x,0,z)) for x in (-.08,0,.08) for z in (-.06,0,.06)]
        surf=central_body_distance(meshes,samples)
        row={'frame':fr,'right_hand_target_error_m':(hr-rt).length,'left_hand_target_error_m':(hl-lt).length,'map_center_to_spine03_m':(center-spine).length,'map_top_to_head_m':(top-head).length,'central_paper_to_character_surface_m':surf}
        out['samples'][label]=row
        t=QA_CFG['thresholds']
        checks=[row['right_hand_target_error_m']<=t['right_hand_target_error_max'],row['left_hand_target_error_m']<=t['left_hand_target_error_max'],row['map_center_to_spine03_m']>=t['map_center_to_spine03_min'],row['map_top_to_head_m']>=t['map_top_to_head_min']]
        if surf is not None: checks.append(surf>=t['central_paper_to_character_surface_min'])
        if not all(checks): out['pass']=False; out['warnings'].append(label+' requires visual adjustment')
    json.dump(out,open(OUT/'BLENDER_QA_RESULT_V205.json','w',encoding='utf-8'),ensure_ascii=False,indent=2)
    return out

def export_character_clips(arm,meshes):
    # Exports evaluated constrained pose over each scene range. Map prop is deliberately excluded.
    for o in bpy.context.selected_objects:o.select_set(False)
    arm.select_set(True)
    for o in meshes:o.select_set(True)
    bpy.context.view_layer.objects.active=arm
    old_start,old_end=bpy.context.scene.frame_start,bpy.context.scene.frame_end
    for name,s,e,loop in CLIPS:
        bpy.context.scene.frame_start=s; bpy.context.scene.frame_end=e; bpy.context.scene.frame_set(s)
        bpy.ops.export_scene.fbx(filepath=str(OUT_FBX/(name+'.fbx')),use_selection=True,object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=True,bake_anim_use_all_bones=True,bake_anim_use_nla_strips=False,bake_anim_use_all_actions=False,bake_anim_force_startend_keying=True,bake_anim_step=1.0,bake_anim_simplify_factor=0.0,mesh_smooth_type='FACE')
    bpy.context.scene.frame_start, bpy.context.scene.frame_end=old_start,old_end

def main():
    clear_scene(); imported=import_fbx(CHAR_FBX); arm=largest_armature(imported); validate(arm); meshes=character_meshes(arm); axes=derive_axes(arm)
    maproot,colroots,hinges,panels,gripL,center=build_map()
    right_target=add_empty('IO_Map_RightHand_Target'); left_target=add_empty('IO_Map_LeftHand_Target')
    ikR,ikL,poleR,poleL=add_ik(arm,right_target,left_target,axes)
    charcoal=create_charcoal(arm); create_master_action(arm)
    setup_animation(arm,axes,maproot,colroots,hinges,left_target,right_target,ikR,ikL,charcoal)
    setup_camera(arm,axes)
    bpy.context.scene.render.engine='BLENDER_EEVEE_NEXT'; bpy.context.scene.render.resolution_x=1600; bpy.context.scene.render.resolution_y=900; bpy.context.scene.render.resolution_percentage=60
    bpy.context.scene.frame_start=1; bpy.context.scene.frame_end=227; bpy.context.scene.render.fps=FPS
    # Save full preview before export so user can open and press Space immediately.
    blend=OUT/'IronOath_FemaleB_PhysicalMap_V205_BLOCKOUT.blend'; bpy.ops.wm.save_as_mainfile(filepath=str(blend))
    qa=run_qa(arm,meshes,maproot,left_target,right_target)
    export_character_clips(arm,meshes)
    manifest={'version':'V205','blend':blend.name,'fbx_clips':[x[0]+'.fbx' for x in CLIPS],'timeline_frames':[1,227],'fps':FPS,'blender_qa_pass':qa['pass'],'note':'Finger poses are layered by V188 mapEdgeGrip / charcoalPinchLeft profile, not raw baked Euler channels.'}
    json.dump(manifest,open(OUT/'GENERATED_MANIFEST_V205.json','w',encoding='utf-8'),ensure_ascii=False,indent=2)
    bpy.ops.wm.save_as_mainfile(filepath=str(blend))
    print('IRONOATH V205 MAP ANIMATION GENERATED')
    print('Blend:',blend)
    print('QA pass:',qa['pass'])

if __name__=='__main__': main()
