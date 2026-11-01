# IronOath — Jian 1H procedural animation blockout V204
# Run in Blender 4.x. Generates 18 Female B Actions + saves/export FBX clips.
# The 19th pending asset is the UE BlendSpace, described in Generated/JIAN1H_BLENDSPACE_V204.json.
# This is a gameplay blockout, not final mocap-quality production animation.

import bpy, math, json, csv, os, sys
from pathlib import Path
from mathutils import Vector, Quaternion, Matrix

FPS = 30
PACKAGE = Path(__file__).resolve().parents[1]
CHAR_FBX = PACKAGE / 'CharacterSource' / 'FemaleB' / 'IronOath_Female_B_v212_1P_FULL_CHARACTER_PRODUCTION_READY.fbx'
JIAN_FBX = PACKAGE / 'WeaponSource' / 'Jian01' / 'Source' / 'SM_IO_Chinese_Jian_01.fbx'
ACTIONS_CSV = PACKAGE / 'Config' / 'JIAN_1H_ACTIONS_V203.csv'
NOTIFY_CSV = PACKAGE / 'Config' / 'JIAN_1H_NOTIFY_WINDOWS_V203.csv'
OUT = PACKAGE / 'Generated'
OUT_FBX = OUT / 'FBX'
OUT.mkdir(exist_ok=True)
OUT_FBX.mkdir(exist_ok=True)

# UE item-space grip marker, meters after normal Blender FBX import.
GRIP_LOC_M = Vector((-0.021762, 0.842407, 0.008681))
# Marker basis is only for preview. Runtime still uses Grip V2 binding / hand_r socket.
GRIP_ROT_EULER = (math.radians(0), math.radians(-90), math.radians(0))

REQUIRED = ['root','pelvis','spine_01','spine_02','spine_03','clavicle_l','clavicle_r',
            'upperarm_l','upperarm_r','lowerarm_l','lowerarm_r','hand_l','hand_r',
            'thigh_l','thigh_r','calf_l','calf_r','foot_l','foot_r','ball_l','ball_r']

# ---------- scene / import ----------
def clear_scene():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for datablocks in (bpy.data.actions,):
        for x in list(datablocks):
            datablocks.remove(x)

def import_fbx(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=str(path), use_anim=False, automatic_bone_orientation=False)
    return [o for o in bpy.data.objects if o not in before]

def largest_armature(objects):
    arms = [o for o in objects if o.type=='ARMATURE']
    if not arms: arms = [o for o in bpy.data.objects if o.type=='ARMATURE']
    if not arms: raise RuntimeError('Female B armature not found after FBX import')
    return max(arms, key=lambda a: len(a.data.bones))

def character_meshes(arm):
    out=[]
    for o in bpy.data.objects:
        if o.type!='MESH': continue
        for m in o.modifiers:
            if m.type=='ARMATURE' and m.object==arm:
                out.append(o); break
    return out

def validate_rig(arm):
    missing=[b for b in REQUIRED if b not in arm.pose.bones]
    if missing: raise RuntimeError('Female B missing required bones: '+', '.join(missing))

# ---------- axis derivation ----------
def bone_point(arm,name,tail=False):
    b=arm.data.bones[name]
    return (b.tail_local if tail else b.head_local).copy()

def derive_axes(arm):
    up = (bone_point(arm,'head') - bone_point(arm,'pelvis')).normalized()
    right = (bone_point(arm,'hand_r') - bone_point(arm,'hand_l'))
    right = (right - up * right.dot(up)).normalized()
    foot_f = ((bone_point(arm,'ball_l')-bone_point(arm,'foot_l')) + (bone_point(arm,'ball_r')-bone_point(arm,'foot_r'))) * 0.5
    foot_f = foot_f - up * foot_f.dot(up) - right * foot_f.dot(right)
    if foot_f.length < 1e-4:
        forward = up.cross(right).normalized()
    else:
        forward = foot_f.normalized()
    # Re-orthogonalize right to guarantee stable basis.
    right = forward.cross(up).normalized()
    forward = up.cross(right).normalized()
    return {'up':up,'right':right,'forward':forward}

# ---------- pose math ----------
def reset_pose(arm):
    for pb in arm.pose.bones:
        pb.rotation_mode='QUATERNION'
        pb.rotation_quaternion=Quaternion((1,0,0,0))
        pb.location=(0,0,0)
        pb.scale=(1,1,1)

def local_axis(pb, arm_axis):
    M = pb.bone.matrix_local.to_3x3()
    v = M.inverted() @ arm_axis
    return v.normalized()

def apply_armature_axis_rot(pb, axes, rotations):
    q=Quaternion((1,0,0,0))
    for axis_name, deg in rotations:
        if abs(deg)<1e-6: continue
        ax=local_axis(pb, axes[axis_name])
        q = q @ Quaternion(ax, math.radians(deg))
    pb.rotation_quaternion=q

def translate_bone_armature(pb, vec_arm):
    M=pb.bone.matrix_local.to_3x3()
    pb.location = M.inverted() @ vec_arm

def key_bone(pb, frame):
    pb.keyframe_insert('rotation_quaternion',frame=frame,group=pb.name)
    pb.keyframe_insert('location',frame=frame,group=pb.name)

def interp_action(action, mode='BEZIER'):
    try:
        for fc in action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation=mode
                if mode=='BEZIER':
                    kp.handle_left_type='AUTO_CLAMPED'; kp.handle_right_type='AUTO_CLAMPED'
    except Exception:
        pass

# ---------- pose recipes ----------
BASE_GUARD = {
 'pelvis':[('up',-8)], 'spine_01':[('up',3)], 'spine_02':[('up',6)], 'spine_03':[('up',7),('right',-2)],
 'clavicle_r':[('up',12),('forward',-5)], 'upperarm_r':[('up',52),('forward',-24)],
 'lowerarm_r':[('up',24),('forward',-58)], 'hand_r':[('up',-10),('right',-8)],
 'clavicle_l':[('up',-3)], 'upperarm_l':[('up',18),('forward',6)], 'lowerarm_l':[('up',10),('forward',-12)],
 'hand_l':[('up',6)]
}

ALERT_DELTA = {'spine_03':[('right',-4)], 'upperarm_r':[('forward',-8)], 'lowerarm_r':[('forward',-12)], 'hand_r':[('right',-6)]}
GUARDED_DELTA = {'pelvis':[('up',-4)], 'spine_02':[('up',-3)], 'upperarm_r':[('up',-10),('forward',-8)], 'lowerarm_r':[('up',-8),('forward',-10)]}

CONTROL_BONES = ['root','pelvis','spine_01','spine_02','spine_03','clavicle_l','clavicle_r','upperarm_l','upperarm_r','lowerarm_l','lowerarm_r','hand_l','hand_r','thigh_l','thigh_r','calf_l','calf_r','foot_l','foot_r']

def merge_pose(*dicts):
    out={}
    for d in dicts:
        for b,rots in d.items(): out.setdefault(b,[]).extend(rots)
    return out

def apply_pose(arm,axes,pose,frame,root_forward_m=0.0,root_side_m=0.0,root_up_m=0.0):
    reset_pose(arm)
    for b,rots in pose.items():
        if b in arm.pose.bones: apply_armature_axis_rot(arm.pose.bones[b],axes,rots)
    if 'root' in arm.pose.bones:
        delta=axes['forward']*root_forward_m + axes['right']*root_side_m + axes['up']*root_up_m
        translate_bone_armature(arm.pose.bones['root'],delta)
    for b in CONTROL_BONES:
        if b in arm.pose.bones: key_bone(arm.pose.bones[b],frame)

def action_new(arm,name,end_frame,loop=False):
    a=bpy.data.actions.get(name) or bpy.data.actions.new(name)
    a.use_fake_user=True
    arm.animation_data_create(); arm.animation_data.action=a
    bpy.context.scene.frame_start=1; bpy.context.scene.frame_end=end_frame
    a['io_blockout_version']='V204_JIAN1H_FEMALE_B'
    a['io_loop']=bool(loop)
    return a

def add_notifies(action,state,end_frame,notify_map):
    items=notify_map.get(state,[])
    action['io_notifies_json']=json.dumps(items)
    try:
        for it in items:
            m=action.pose_markers.new(it['notify'])
            m.frame=max(1,min(end_frame,round(it['normalized_time']*end_frame)))
    except Exception:
        pass

def sec_frames(sec, fallback=30):
    if not sec or sec<=0: return fallback
    return max(2,round(sec*FPS))

# ---------- builders ----------
def build_idle(arm,axes,name='A_Female_Jian1H_Idle',variant='base'):
    end=30; a=action_new(arm,name,end,True)
    base=BASE_GUARD
    if variant=='alert': base=merge_pose(BASE_GUARD,ALERT_DELTA)
    if variant=='guarded': base=merge_pose(BASE_GUARD,GUARDED_DELTA)
    apply_pose(arm,axes,base,1)
    breathe=merge_pose(base, {'spine_02':[('right',1.5)],'spine_03':[('right',1.0)]})
    apply_pose(arm,axes,breathe,15)
    apply_pose(arm,axes,base,30)
    interp_action(a)
    return a,end

def build_move(arm,axes,name,direction):
    end=30; a=action_new(arm,name,end,True)
    # In-place locomotion sample. Actor translation remains gameplay-driven.
    if direction in ('F','B'):
        sign=1 if direction=='F' else -1
        p1=merge_pose(BASE_GUARD, {'thigh_l':[('right',22*sign)],'thigh_r':[('right',-22*sign)],'calf_l':[('right',12)],'calf_r':[('right',20)]})
        p2=merge_pose(BASE_GUARD, {'thigh_l':[('right',-22*sign)],'thigh_r':[('right',22*sign)],'calf_l':[('right',20)],'calf_r':[('right',12)]})
    else:
        sign=1 if direction=='R' else -1
        p1=merge_pose(BASE_GUARD, {'pelvis':[('forward',3*sign)],'thigh_l':[('forward',12*sign)],'thigh_r':[('forward',-12*sign)],'calf_l':[('right',8)],'calf_r':[('right',8)]})
        p2=merge_pose(BASE_GUARD, {'pelvis':[('forward',-3*sign)],'thigh_l':[('forward',-12*sign)],'thigh_r':[('forward',12*sign)],'calf_l':[('right',8)],'calf_r':[('right',8)]})
    apply_pose(arm,axes,p1,1); apply_pose(arm,axes,p2,8); apply_pose(arm,axes,p1,16); apply_pose(arm,axes,p2,23); apply_pose(arm,axes,p1,30)
    interp_action(a)
    return a,end

def build_attack(arm,axes,name,duration,kind,root_dist=0.0):
    end=sec_frames(duration); a=action_new(arm,name,end,False)
    f0=1; fw=max(2,round(end*0.23)); fs=max(fw+1,round(end*0.52)); fr=max(fs+1,round(end*0.78)); fe=end
    if kind=='light1':
        wind=merge_pose(BASE_GUARD, {'pelvis':[('up',-5)],'spine_02':[('up',-10)],'spine_03':[('up',-12)],'upperarm_r':[('up',-20),('forward',-12)],'lowerarm_r':[('up',-20)],'hand_r':[('up',-28),('right',-12)]})
        strike=merge_pose(BASE_GUARD, {'pelvis':[('up',12)],'spine_02':[('up',18)],'spine_03':[('up',22)],'upperarm_r':[('up',34),('forward',10)],'lowerarm_r':[('up',28),('forward',18)],'hand_r':[('up',52),('right',14)]})
    elif kind=='light2':
        wind=merge_pose(BASE_GUARD, {'pelvis':[('up',10)],'spine_02':[('up',16)],'spine_03':[('up',18)],'upperarm_r':[('up',28),('forward',4)],'lowerarm_r':[('up',24)],'hand_r':[('up',44),('right',8)]})
        strike=merge_pose(BASE_GUARD, {'pelvis':[('up',-10)],'spine_02':[('up',-18)],'spine_03':[('up',-22)],'upperarm_r':[('up',-30),('forward',-4)],'lowerarm_r':[('up',-20),('forward',8)],'hand_r':[('up',-50),('right',-12)]})
    elif kind in ('thrust','counter'):
        mult=0.7 if kind=='counter' else 1.0
        wind=merge_pose(BASE_GUARD, {'spine_02':[('up',-4)],'upperarm_r':[('up',-12),('forward',4)],'lowerarm_r':[('up',-18),('forward',10)],'hand_r':[('right',4)]})
        strike=merge_pose(BASE_GUARD, {'spine_02':[('right',-5*mult)],'spine_03':[('right',-5*mult)],'upperarm_r':[('up',10),('forward',16)],'lowerarm_r':[('up',34),('forward',26)],'hand_r':[('up',8),('right',6)]})
    elif kind=='heavy':
        wind=merge_pose(BASE_GUARD, {'pelvis':[('up',-8)],'spine_01':[('up',-8)],'spine_02':[('up',-16)],'spine_03':[('up',-20)],'upperarm_r':[('up',-32),('forward',-25)],'lowerarm_r':[('up',-22),('forward',-15)],'hand_r':[('up',-38),('right',-16)],'thigh_r':[('right',-8)],'thigh_l':[('right',8)]})
        strike=merge_pose(BASE_GUARD, {'pelvis':[('up',18)],'spine_01':[('up',12)],'spine_02':[('up',24)],'spine_03':[('up',28)],'upperarm_r':[('up',44),('forward',12)],'lowerarm_r':[('up',32),('forward',20)],'hand_r':[('up',58),('right',18)],'thigh_l':[('right',16)],'calf_l':[('right',8)]})
    elif kind=='lunge':
        wind=merge_pose(BASE_GUARD, {'pelvis':[('right',-2)],'spine_02':[('right',3)],'upperarm_r':[('up',-10)],'lowerarm_r':[('up',-14)],'thigh_r':[('right',-10)],'thigh_l':[('right',8)]})
        strike=merge_pose(BASE_GUARD, {'pelvis':[('right',-7)],'spine_02':[('right',-8)],'spine_03':[('right',-7)],'upperarm_r':[('up',12),('forward',16)],'lowerarm_r':[('up',38),('forward',24)],'hand_r':[('up',8)],'thigh_l':[('right',28)],'calf_l':[('right',-8)],'thigh_r':[('right',-18)]})
    else: raise ValueError(kind)
    apply_pose(arm,axes,BASE_GUARD,f0,0)
    apply_pose(arm,axes,wind,fw,root_dist*0.08)
    apply_pose(arm,axes,strike,fs,root_dist*0.86)
    apply_pose(arm,axes,merge_pose(BASE_GUARD,{'spine_02':[('right',-2)]}),fr,root_dist)
    apply_pose(arm,axes,BASE_GUARD,fe,root_dist)
    interp_action(a)
    return a,end

def build_transition(arm,axes,name,duration,kind):
    end=sec_frames(duration); a=action_new(arm,name,end,False)
    if kind=='anticipation':
        p=merge_pose(BASE_GUARD,{'pelvis':[('right',-3)],'spine_02':[('up',-6)],'upperarm_r':[('up',-8)]})
        apply_pose(arm,axes,BASE_GUARD,1); apply_pose(arm,axes,p,round(end*.55)); apply_pose(arm,axes,BASE_GUARD,end)
    elif kind=='recovery':
        p=merge_pose(BASE_GUARD,{'spine_02':[('up',10)],'upperarm_r':[('up',18)],'lowerarm_r':[('up',12)]})
        apply_pose(arm,axes,p,1); apply_pose(arm,axes,BASE_GUARD,end)
    elif kind=='recoil':
        p=merge_pose(BASE_GUARD,{'pelvis':[('right',4)],'spine_02':[('right',7)],'upperarm_r':[('up',-12),('forward',-8)],'lowerarm_r':[('up',-14)],'hand_r':[('right',-10)]})
        apply_pose(arm,axes,BASE_GUARD,1); apply_pose(arm,axes,p,round(end*.42)); apply_pose(arm,axes,BASE_GUARD,end)
    elif kind in ('turnL','turnR'):
        s=1 if kind=='turnR' else -1
        p=merge_pose(BASE_GUARD,{'pelvis':[('up',18*s)],'spine_01':[('up',8*s)],'thigh_l':[('forward',5*s)],'thigh_r':[('forward',-5*s)]})
        apply_pose(arm,axes,BASE_GUARD,1); apply_pose(arm,axes,p,round(end*.55)); apply_pose(arm,axes,BASE_GUARD,end)
    else: raise ValueError(kind)
    interp_action(a)
    return a,end

# ---------- sword preview ----------
def attach_jian_preview(arm, imported_weapon):
    meshes=[o for o in imported_weapon if o.type=='MESH']
    if not meshes: return None
    hand_anchor=bpy.data.objects.new('IO_HandR_Anchor',None); bpy.context.collection.objects.link(hand_anchor)
    hand_anchor.parent=arm; hand_anchor.parent_type='BONE'; hand_anchor.parent_bone='hand_r'
    hand_anchor.location=(0,0,0); hand_anchor.rotation_euler=(0,0,0)
    sword_root=bpy.data.objects.new('IO_JianRoot_GripV2',None); bpy.context.collection.objects.link(sword_root); sword_root.parent=hand_anchor
    # Invert item grip so Grip_R sits at hand anchor. Orientation remains provisional visual preview.
    gripM=Matrix.Translation(GRIP_LOC_M) @ Matrix.Euler(GRIP_ROT_EULER,'XYZ').to_matrix().to_4x4()
    sword_root.matrix_local=gripM.inverted()
    for o in meshes:
        mw=o.matrix_world.copy(); o.parent=sword_root; o.matrix_world=mw
    return sword_root

# ---------- export ----------
def load_csvs():
    actions=[]
    with open(ACTIONS_CSV,encoding='utf-8-sig',newline='') as f:
        for r in csv.DictReader(f):
            if r['status']=='ANIMATION_ASSET_PENDING': actions.append(r)
    notify={}
    with open(NOTIFY_CSV,encoding='utf-8-sig',newline='') as f:
        for r in csv.DictReader(f):
            notify.setdefault(r['state'],[]).append({'notify':r['notify'],'normalized_time':float(r['normalized_time'])})
    return actions,notify

def export_action_fbx(arm,meshes,action,path):
    bpy.ops.object.select_all(action='DESELECT')
    arm.select_set(True)
    for m in meshes: m.select_set(True)
    bpy.context.view_layer.objects.active=arm
    arm.animation_data.action=action
    bpy.context.scene.frame_start=int(action.frame_range[0]); bpy.context.scene.frame_end=int(action.frame_range[1])
    bpy.ops.export_scene.fbx(filepath=str(path), use_selection=True, object_types={'ARMATURE','MESH'}, add_leaf_bones=False,
        bake_anim=True, bake_anim_use_all_actions=False, bake_anim_use_nla_strips=False, bake_anim_force_startend_keying=True,
        use_armature_deform_only=True, path_mode='AUTO')

# ---------- main ----------
def main():
    if not CHAR_FBX.exists(): raise FileNotFoundError(CHAR_FBX)
    if not JIAN_FBX.exists(): raise FileNotFoundError(JIAN_FBX)
    clear_scene(); bpy.context.scene.render.fps=FPS
    char_objs=import_fbx(CHAR_FBX); arm=largest_armature(char_objs); validate_rig(arm); meshes=character_meshes(arm); axes=derive_axes(arm)
    # Import weapon only for preview. It is deliberately excluded from animation FBX export.
    weapon_objs=import_fbx(JIAN_FBX); attach_jian_preview(arm,weapon_objs)
    actions_cfg,notify_map=load_csvs()
    created={}

    def reg(state, result):
        a,end=result; add_notifies(a,state,end,notify_map); a['io_state']=state; created[state]=a

    reg('combatIdleJian', build_idle(arm,axes))
    reg('jianStanceAlert', build_idle(arm,axes,'A_Female_Jian1H_Stance_Alert','alert'))
    reg('jianStanceGuarded', build_idle(arm,axes,'A_Female_Jian1H_Stance_Guarded','guarded'))
    reg('jianMoveForward', build_move(arm,axes,'A_Female_Jian1H_Move_F','F'))
    reg('jianMoveBack', build_move(arm,axes,'A_Female_Jian1H_Move_B','B'))
    reg('jianMoveLeft', build_move(arm,axes,'A_Female_Jian1H_Move_L','L'))
    reg('jianMoveRight', build_move(arm,axes,'A_Female_Jian1H_Move_R','R'))
    reg('jianLight1', build_attack(arm,axes,'A_Female_Jian1H_Light_01_Diag_RL',0.62,'light1'))
    reg('jianLight2', build_attack(arm,axes,'A_Female_Jian1H_Light_02_Diag_LR',0.66,'light2'))
    reg('jianLight3', build_attack(arm,axes,'A_Female_Jian1H_Light_03_Thrust',0.58,'thrust'))
    reg('jianHeavy', build_attack(arm,axes,'A_Female_Jian1H_Heavy_StepCut',0.90,'heavy',0.28))
    reg('jianLunge', build_attack(arm,axes,'A_Female_Jian1H_Lunge_Thrust',0.86,'lunge',0.65))
    reg('jianCounterThrust', build_attack(arm,axes,'A_Female_Jian1H_Counter_Thrust',0.52,'counter'))
    reg('jianAnticipation', build_transition(arm,axes,'A_Female_Jian1H_Anticipation',0.34,'anticipation'))
    reg('jianRecovery', build_transition(arm,axes,'A_Female_Jian1H_Recovery',0.38,'recovery'))
    reg('jianTurnLeft', build_transition(arm,axes,'A_Female_Jian1H_Turn_L',0.42,'turnL'))
    reg('jianTurnRight', build_transition(arm,axes,'A_Female_Jian1H_Turn_R',0.42,'turnR'))
    reg('jianRecoil', build_transition(arm,axes,'A_Female_Jian1H_Recoil',0.36,'recoil'))

    # Confirm every clip target except BlendSpace has a generated action.
    expected={r['state']:r for r in actions_cfg if not r['clip_target'].startswith('BS_')}
    missing=[s for s in expected if s not in created]
    if missing: raise RuntimeError('Generated action coverage incomplete: '+str(missing))

    blendspace={
      'asset':'BS_Female_Jian1H_CombatMove','type':'BlendSpace2D','axes':{'X':'DirectionRight','Y':'DirectionForward'},
      'samples':[
        {'x':0,'y':0,'clip':'A_Female_Jian1H_Idle'},
        {'x':0,'y':1,'clip':'A_Female_Jian1H_Move_F'},
        {'x':0,'y':-1,'clip':'A_Female_Jian1H_Move_B'},
        {'x':-1,'y':0,'clip':'A_Female_Jian1H_Move_L'},
        {'x':1,'y':0,'clip':'A_Female_Jian1H_Move_R'}],
      'status':'BLOCKOUT_BLENDSPACE_PLAN_READY'
    }
    (OUT/'JIAN1H_BLENDSPACE_V204.json').write_text(json.dumps(blendspace,indent=2),encoding='utf-8')

    # Save authored scene before per-action exports.
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'IronOath_FemaleB_Jian1H_V204_BLOCKOUT.blend'))
    for state,a in created.items():
        export_action_fbx(arm,meshes,a,OUT_FBX/(a.name+'.fbx'))

    qa={
      'version':'V204_JIAN1H_BLOCKOUT','status':'GENERATED_IN_BLENDER','femaleBArmature':arm.name,'boneCount':len(arm.data.bones),
      'generatedActionCount':len(created),'blendSpaceCount':1,'pendingScabbardClips':['A_Female_Jian1H_Equip','A_Female_Jian1H_Unequip'],
      'fingerPolicy':'Do not bake fingers; existing V188 sword1H Finger Grip remains additive at runtime.',
      'warning':'Procedural blockout requires visual polish/QA before production signoff.'
    }
    (OUT/'QA_GENERATED_V204.json').write_text(json.dumps(qa,indent=2),encoding='utf-8')
    print('IronOath Jian1H V204 complete:',qa)

if __name__=='__main__': main()
