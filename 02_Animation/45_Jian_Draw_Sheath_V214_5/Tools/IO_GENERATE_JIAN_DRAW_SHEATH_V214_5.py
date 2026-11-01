# IronOath V214.5 — Female B Jian draw/sheath + scabbard fit generator
# Blender 4.x. Non-destructive: source FBX files are never overwritten.
import bpy, math, json, csv
from pathlib import Path
from mathutils import Vector, Quaternion, Matrix

FPS=30
HERE=Path(__file__).resolve()
BUILD=HERE.parents[3]
CHAR_FBX=BUILD/'02_Animation/43_Jian_1H_Animation_Blockout_V204/GeneratorPackage/CharacterSource/FemaleB/IronOath_Female_B_v212_1P_FULL_CHARACTER_PRODUCTION_READY.fbx'
JIAN_FBX=BUILD/'04_Equipment_Environment/07_Weapons/Chinese_Jian_01/Source/SM_IO_Chinese_Jian_01.fbx'
SCABBARD_FBX=BUILD/'04_Equipment_Environment/07_Weapons/Chinese_Jian_01/Scabbard/Source/SM_IO_Chinese_Jian_Scabbard_01.fbx'
CFG=HERE.parents[1]/'Config/JIAN_DRAW_SHEATH_ACTIONS_V214_5.csv'
NOTIFIES=HERE.parents[1]/'Config/JIAN_DRAW_SHEATH_NOTIFY_PLAN_V214_5.csv'
OUT=HERE.parents[1]/'Generated'; OUT_FBX=OUT/'FBX'; OUT.mkdir(exist_ok=True); OUT_FBX.mkdir(exist_ok=True)
SCABBARD_TARGET_M=0.75
SCABBARD_SOURCE_M=0.998046875
SCABBARD_Y_SCALE=SCABBARD_TARGET_M/SCABBARD_SOURCE_M
REQUIRED=['root','pelvis','spine_01','spine_02','spine_03','clavicle_l','clavicle_r','upperarm_l','upperarm_r','lowerarm_l','lowerarm_r','hand_l','hand_r']

def clear_scene():
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)

def import_fbx(path):
    before=set(bpy.context.scene.objects); bpy.ops.import_scene.fbx(filepath=str(path)); return [o for o in bpy.context.scene.objects if o not in before]

def largest_armature(objs):
    a=[o for o in objs if o.type=='ARMATURE'];
    if not a:a=[o for o in bpy.data.objects if o.type=='ARMATURE']
    if not a: raise RuntimeError('Female B armature not found')
    return max(a,key=lambda x:len(x.data.bones))

def char_meshes(arm):
    out=[]
    for o in bpy.data.objects:
        if o.type!='MESH': continue
        if any(m.type=='ARMATURE' and m.object==arm for m in o.modifiers): out.append(o)
    return out

def validate(arm):
    miss=[b for b in REQUIRED if b not in arm.pose.bones]
    if miss: raise RuntimeError('Missing bones: '+','.join(miss))

def bp(arm,n,tail=False):
    b=arm.data.bones[n]; return (b.tail_local if tail else b.head_local).copy()

def axes(arm):
    up=(bp(arm,'head')-bp(arm,'pelvis')).normalized()
    right=(bp(arm,'hand_r')-bp(arm,'hand_l')); right=(right-up*right.dot(up)).normalized()
    f=up.cross(right).normalized(); right=f.cross(up).normalized(); f=up.cross(right).normalized()
    return {'up':up,'right':right,'forward':f}

def local_axis(pb,a): return (pb.bone.matrix_local.to_3x3().inverted()@a).normalized()
def reset(arm):
    for p in arm.pose.bones:
        p.rotation_mode='QUATERNION'; p.rotation_quaternion=Quaternion((1,0,0,0)); p.location=(0,0,0); p.scale=(1,1,1)
def rot(pb,ax,seq):
    q=Quaternion((1,0,0,0))
    for an,d in seq:q=q@Quaternion(local_axis(pb,ax[an]),math.radians(d))
    pb.rotation_quaternion=q
def key(pb,f): pb.keyframe_insert('rotation_quaternion',frame=f,group=pb.name); pb.keyframe_insert('location',frame=f,group=pb.name)
CONTROL=REQUIRED

def pose(arm,ax,p,f):
    reset(arm)
    for b,seq in p.items():
        if b in arm.pose.bones: rot(arm.pose.bones[b],ax,seq)
    for b in CONTROL:
        if b in arm.pose.bones:key(arm.pose.bones[b],f)

def merge(*ds):
    o={}
    for d in ds:
        for b,v in d.items():o.setdefault(b,[]).extend(v)
    return o

# Poses are intentionally compact. Final wrist/finger polish must be visually QA'd.
RELAX={'spine_02':[('right',1)],'upperarm_l':[('up',5),('forward',2)],'upperarm_r':[('up',-4),('forward',2)],'lowerarm_l':[('up',3)],'lowerarm_r':[('up',-3)]}
REACH_HIP={'pelvis':[('up',-5)],'spine_01':[('up',-4)],'spine_02':[('up',-7),('right',-4)],'spine_03':[('up',-9),('right',-4)],'clavicle_r':[('up',-10),('forward',-7)],'upperarm_r':[('up',-54),('forward',-27)],'lowerarm_r':[('up',-45),('forward',-38)],'hand_r':[('up',-24),('right',-10)],'clavicle_l':[('up',-8)],'upperarm_l':[('up',-34),('forward',-18)],'lowerarm_l':[('up',-34),('forward',-28)],'hand_l':[('up',-12)]}
PULL_HALF={'pelvis':[('up',4)],'spine_02':[('up',5)],'spine_03':[('up',7)],'upperarm_r':[('up',8),('forward',-12)],'lowerarm_r':[('up',20),('forward',-28)],'hand_r':[('up',14),('right',-4)],'upperarm_l':[('up',-30),('forward',-17)],'lowerarm_l':[('up',-32),('forward',-24)]}
GUARD={'pelvis':[('up',-8)],'spine_01':[('up',3)],'spine_02':[('up',6)],'spine_03':[('up',7),('right',-2)],'clavicle_r':[('up',12),('forward',-5)],'upperarm_r':[('up',52),('forward',-24)],'lowerarm_r':[('up',24),('forward',-58)],'hand_r':[('up',-10),('right',-8)],'upperarm_l':[('up',18),('forward',6)],'lowerarm_l':[('up',10),('forward',-12)]}
ALIGN_MOUTH={'pelvis':[('up',2)],'spine_02':[('up',-3),('right',-3)],'spine_03':[('up',-4),('right',-3)],'upperarm_r':[('up',-18),('forward',-14)],'lowerarm_r':[('up',-38),('forward',-32)],'hand_r':[('up',-16),('right',-6)],'upperarm_l':[('up',-31),('forward',-18)],'lowerarm_l':[('up',-34),('forward',-25)]}

def action(arm,name,end):
    a=bpy.data.actions.new(name); a.use_fake_user=True; arm.animation_data_create(); arm.animation_data.action=a; bpy.context.scene.frame_start=1; bpy.context.scene.frame_end=end; a['io_version']='V214_5_JIAN_DRAW_SHEATH'; return a

def interp(a):
    for fc in a.fcurves:
        for k in fc.keyframe_points:k.interpolation='BEZIER'; k.handle_left_type='AUTO_CLAMPED'; k.handle_right_type='AUTO_CLAMPED'

def add_markers(a,state,end,plan):
    for row in plan.get(state,[]):
        m=a.pose_markers.new(row['notify']); m.frame=max(1,min(end,round(float(row['normalized_time'])*end)))
    a['io_notifies_json']=json.dumps(plan.get(state,[]))

def build_clip(arm,ax,row):
    end=max(2,round(float(row['duration_s'])*FPS)); a=action(arm,row['clip_target'],end); role=row['role']
    if role in ('draw','draw_fast'):
        fast=role=='draw_fast';
        fs=[(1,RELAX),(round(end*(.14 if fast else .16)),REACH_HIP),(round(end*(.23 if fast else .28)),REACH_HIP),(round(end*(.56 if fast else .58)),PULL_HALF),(round(end*(.82 if fast else .84)),GUARD),(end,GUARD)]
    else:
        fast=role=='sheath_fast'
        fs=[(1,GUARD),(round(end*(.20 if fast else .24)),ALIGN_MOUTH),(round(end*(.32 if fast else .36)),ALIGN_MOUTH),(round(end*(.75 if fast else .77)),REACH_HIP),(round(end*(.88 if fast else .90)),RELAX),(end,RELAX)]
    for f,p in fs:pose(arm,ax,p,max(1,f))
    interp(a); a['io_state']=row['state']; a['io_role']=role; return a,end

def fit_scabbard(objs):
    S=Matrix.Diagonal((1.0,SCABBARD_Y_SCALE,1.0,1.0))
    meshes=[o for o in objs if o.type=='MESH']
    for o in meshes:o.matrix_world=S@o.matrix_world
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes:o.select_set(True)
    bpy.context.view_layer.objects.active=meshes[0]
    bpy.ops.export_scene.fbx(filepath=str(OUT/'SM_IO_Chinese_Jian_Scabbard_01_FIT.fbx'),use_selection=True,object_types={'MESH'},add_leaf_bones=False,path_mode='AUTO')
    return meshes

def export_action(arm,meshes,a,path):
    bpy.ops.object.select_all(action='DESELECT'); arm.select_set(True)
    for m in meshes:m.select_set(True)
    bpy.context.view_layer.objects.active=arm; arm.animation_data.action=a
    bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=True,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,bake_anim_force_startend_keying=True,use_armature_deform_only=True,path_mode='AUTO')

def main():
    for p in (CHAR_FBX,JIAN_FBX,SCABBARD_FBX,CFG,NOTIFIES):
        if not p.exists():raise FileNotFoundError(p)
    clear_scene(); bpy.context.scene.render.fps=FPS
    char=import_fbx(CHAR_FBX); arm=largest_armature(char); validate(arm); meshes=char_meshes(arm); ax=axes(arm)
    sword=import_fbx(JIAN_FBX); scab=import_fbx(SCABBARD_FBX); fit_scabbard(scab)
    rows=list(csv.DictReader(CFG.open(encoding='utf-8-sig')))
    plan={}
    for r in csv.DictReader(NOTIFIES.open(encoding='utf-8-sig')):plan.setdefault(r['state'],[]).append(r)
    created=[]
    for r in rows:
        a,end=build_clip(arm,ax,r); add_markers(a,r['state'],end,plan); export_action(arm,meshes,a,OUT_FBX/(a.name+'.fbx')); created.append({'state':r['state'],'action':a.name,'frames':end})
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'IronOath_FemaleB_Jian_DrawSheath_V214_5_BLOCKOUT.blend'))
    qa={'version':'V214.5','status':'GENERATED_IN_BLENDER_BLOCKOUT_VISUAL_QA_REQUIRED','actions':created,'scabbardFitLengthCm':75.0,'sourceFilesUntouched':True,'warnings':['Verify blade actually enters scabbard without wall clipping','Calibrate left-hip relative transforms','Verify hand/grip world transforms at attachment notify frames','Do not promote to production without visual QA']}
    (OUT/'QA_GENERATED_V214_5.json').write_text(json.dumps(qa,indent=2),encoding='utf-8')
    print(json.dumps(qa,indent=2))
if __name__=='__main__':main()
