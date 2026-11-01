# IronOath v180 — REAL Female B locomotion AnimationSequence builder for Unreal Engine 5.8
# Run INSIDE Unreal Editor 5.8. Python Editor Script Plugin must be enabled.
# This script creates actual UAnimSequence assets. It first retargets compatible Manny clips;
# when a required clip is unavailable it writes per-frame bone tracks directly using AnimationDataController.
import unreal, math

TARGET_MESH = "/Game/IronOath/Characters/Female/SKM_IronOath_Female_B"
OUTPUT_PATH = "/Game/IronOath/Characters/Female/Animations/RealCore"
TARGET_IKRIG_PATH = "/Game/IronOath/Characters/Female/Rigs/IK_IronOath_Female_B"
RETARGETER_PATH = "/Game/IronOath/Characters/Female/Rigs/RTG_Manny_to_IronOath_Female_B"
FPS=30

CLIPS = {
 "idle":       dict(name="A_FemaleB_Idle",frames=120,loop=True,policy="retarget_or_generate"),
 "walkFwd":    dict(name="A_FemaleB_Walk_Fwd",frames=30,loop=True,policy="retarget_or_generate"),
 "walkBack":   dict(name="A_FemaleB_Walk_Back",frames=30,loop=True,policy="generate"),
 "runFwd":     dict(name="A_FemaleB_Run_Fwd",frames=24,loop=True,policy="retarget_or_generate"),
 "sprintFwd":  dict(name="A_FemaleB_Sprint_Fwd",frames=18,loop=True,policy="retarget_or_generate"),
 "strafeLeft": dict(name="A_FemaleB_Strafe_L",frames=24,loop=True,policy="generate"),
 "strafeRight":dict(name="A_FemaleB_Strafe_R",frames=24,loop=True,policy="generate"),
 "jumpStart":  dict(name="A_FemaleB_Jump_Start",frames=15,loop=False,policy="retarget_or_generate"),
 "fallLoop":   dict(name="A_FemaleB_Fall_Loop",frames=30,loop=True,policy="retarget_or_generate"),
 "landSoft":   dict(name="A_FemaleB_Land_Soft",frames=15,loop=False,policy="retarget_or_generate"),
 "landHard":   dict(name="A_FemaleB_Land_Hard",frames=18,loop=False,policy="generate"),
 "crouchIdle": dict(name="A_FemaleB_Crouch_Idle",frames=60,loop=True,policy="generate"),
 "crouchWalk": dict(name="A_FemaleB_Crouch_Walk",frames=36,loop=True,policy="generate"),
 "turnLeft90": dict(name="A_FemaleB_Turn_L_90",frames=21,loop=False,policy="generate"),
 "turnRight90":dict(name="A_FemaleB_Turn_R_90",frames=21,loop=False,policy="generate"),
}
SOURCE_NAMES={
 "idle":["MM_Idle","MF_Idle"],
 "walkFwd":["MM_Walk_Fwd","MF_Walk_Fwd","MM_Walk_InPlace","MM_Walk"],
 "runFwd":["MM_Run_Fwd","MF_Run_Fwd","MM_Jog_Fwd","MM_Run"],
 "sprintFwd":["MM_Sprint_Fwd","MF_Sprint_Fwd","MM_Sprint"],
 "jumpStart":["MM_Jump","MF_Jump","MM_Jump_Start"],
 "fallLoop":["MM_Fall_Loop","MF_Fall_Loop","MM_Fall"],
 "landSoft":["MM_Land","MF_Land","MM_Land_Soft"],
}
SOURCE_IKRIG_CANDIDATES=["/Game/Characters/Mannequins/Rigs/IK_Mannequin"]
SOURCE_MESH_CANDIDATES=["/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple","/Game/Characters/Mannequins/Meshes/SKM_Manny"]
CHAINS=[
    ("Spine","spine_01","spine_03"),("Neck","neck_01","head"),
    ("LeftClavicle","clavicle_l","clavicle_l"),("RightClavicle","clavicle_r","clavicle_r"),
    ("LeftArm","upperarm_l","hand_l"),("RightArm","upperarm_r","hand_r"),
    ("LeftLeg","thigh_l","ball_l"),("RightLeg","thigh_r","ball_r"),
    ("LeftThumb","thumb_01_l","thumb_03_l"),("LeftIndex","index_01_l","index_03_l"),
    ("LeftMiddle","middle_01_l","middle_03_l"),("LeftRing","ring_01_l","ring_03_l"),("LeftPinky","pinky_01_l","pinky_03_l"),
    ("RightThumb","thumb_01_r","thumb_03_r"),("RightIndex","index_01_r","index_03_r"),
    ("RightMiddle","middle_01_r","middle_03_r"),("RightRing","ring_01_r","ring_03_r"),("RightPinky","pinky_01_r","pinky_03_r")
]

ANIM_BONES=["root","pelvis","spine_01","spine_02","spine_03","neck_01","head","clavicle_l","clavicle_r","upperarm_l","upperarm_r","lowerarm_l","lowerarm_r","hand_l","hand_r","thigh_l","thigh_r","calf_l","calf_r","foot_l","foot_r","ball_l","ball_r"]

def log(x): unreal.log("[IronOath v180] "+str(x))
def warn(x): unreal.log_warning("[IronOath v180] "+str(x))
def clamp(v,a,b): return max(a,min(b,v))
def smooth01(t): t=clamp(t,0.0,1.0); return t*t*(3-2*t)

def quat_mul(a,b):
    ax,ay,az,aw=a; bx,by,bz,bw=b
    return (aw*bx+ax*bw+ay*bz-az*by,
            aw*by-ax*bz+ay*bw+az*bx,
            aw*bz+ax*by-ay*bx+az*bw,
            aw*bw-ax*bx-ay*by-az*bz)

def axis_quat(xdeg=0,ydeg=0,zdeg=0):
    # intrinsic local XYZ delta; deliberately small/moderate for robust skeleton-independent motion
    rx,ry,rz=[math.radians(v)*0.5 for v in (xdeg,ydeg,zdeg)]
    qx=(math.sin(rx),0,0,math.cos(rx)); qy=(0,math.sin(ry),0,math.cos(ry)); qz=(0,0,math.sin(rz),math.cos(rz))
    return quat_mul(quat_mul(qz,qy),qx)

def quat_norm(q):
    l=math.sqrt(sum(v*v for v in q))
    return q if l < 1e-8 else tuple(v/l for v in q)

def uq(q):
    q=quat_norm(q)
    return unreal.Quat(q[0],q[1],q[2],q[3])
def uv(v): return unreal.Vector(v[0],v[1],v[2])

def get_ref(mesh):
    comp=unreal.SkeletalMeshComponent()
    try: comp.set_skeletal_mesh(mesh)
    except Exception:
        try: comp.set_skinned_asset_and_update(mesh, True)
        except Exception: comp.set_editor_property("skeletal_mesh",mesh)
    out={}
    for b in ANIM_BONES:
        idx=comp.get_bone_index(b)
        if idx < 0: continue
        t=comp.get_ref_pose_transform(idx)
        loc=t.translation; rot=t.rotation; scl=t.scale3d
        out[b]=((loc.x,loc.y,loc.z),(rot.x,rot.y,rot.z,rot.w),(scl.x,scl.y,scl.z))
    return out

def delta_profile(state, bone, phase, u):
    # Return position delta (cm) and local Euler delta degrees.
    s=math.sin(phase); c=math.cos(phase); s2=math.sin(phase*2.0)
    pos=(0,0,0); rot=(0,0,0)
    if state=="idle":
        breath=math.sin(phase)*1.0
        if bone=="pelvis": pos=(0,0,0.25*breath)
        elif bone=="spine_02": rot=(0.7*breath,0,0)
        elif bone=="spine_03": rot=(0.5*breath,0,0)
        elif bone=="upperarm_l": rot=(0,0,0.8*s)
        elif bone=="upperarm_r": rot=(0,0,-0.8*s)
    elif state in ("walkFwd","walkBack","runFwd","sprintFwd"):
        amp={"walkFwd":25,"walkBack":20,"runFwd":42,"sprintFwd":55}[state]
        arm={"walkFwd":20,"walkBack":17,"runFwd":34,"sprintFwd":48}[state]
        bob={"walkFwd":1.4,"walkBack":1.1,"runFwd":2.5,"sprintFwd":3.2}[state]
        lean={"walkFwd":1.5,"walkBack":-1.5,"runFwd":5.0,"sprintFwd":10.0}[state]
        direction=-1 if state=="walkBack" else 1
        if bone=="pelvis": pos=(0,0,bob*abs(s2)); rot=(0,2.0*s,0)
        elif bone=="spine_01": rot=(0,0,lean)
        elif bone=="spine_03": rot=(0,3.0*s,0)
        elif bone=="thigh_l": rot=(0,direction*amp*s,0)
        elif bone=="thigh_r": rot=(0,-direction*amp*s,0)
        elif bone=="calf_l": rot=(0,max(0,-s)*amp*0.85,0)
        elif bone=="calf_r": rot=(0,max(0,s)*amp*0.85,0)
        elif bone=="foot_l": rot=(0,-8*s,0)
        elif bone=="foot_r": rot=(0,8*s,0)
        elif bone=="ball_l": rot=(0,max(0,s)*10,0)
        elif bone=="ball_r": rot=(0,max(0,-s)*10,0)
        elif bone=="head": rot=(0,-1.0*s,0)
        elif bone=="upperarm_l": rot=(0,-direction*arm*s,0)
        elif bone=="upperarm_r": rot=(0,direction*arm*s,0)
        elif bone=="lowerarm_l": rot=(0,max(0,s)*15,0)
        elif bone=="lowerarm_r": rot=(0,max(0,-s)*15,0)
    elif state in ("strafeLeft","strafeRight"):
        side=1 if state=="strafeLeft" else -1; amp=28
        if bone=="pelvis": pos=(0,side*0.8*s2,1.2*abs(s2)); rot=(side*2.5,0,0)
        elif bone=="spine_02": rot=(-side*4,0,0)
        elif bone=="thigh_l": rot=(side*amp*s,10*s,0)
        elif bone=="thigh_r": rot=(-side*amp*s,-10*s,0)
        elif bone=="calf_l": rot=(0,max(0,-s)*25,0)
        elif bone=="calf_r": rot=(0,max(0,s)*25,0)
        elif bone=="upperarm_l": rot=(-side*12*s,0,0)
        elif bone=="upperarm_r": rot=(side*12*s,0,0)
    elif state=="crouchIdle":
        breath=math.sin(phase)
        if bone=="pelvis": pos=(0,0,-24+0.3*breath); rot=(0,0,-8)
        elif bone in ("thigh_l","thigh_r"): rot=(0,42,0)
        elif bone in ("calf_l","calf_r"): rot=(0,-72,0)
        elif bone in ("foot_l","foot_r"): rot=(0,24,0)
        elif bone=="spine_01": rot=(0,0,8)
    elif state=="crouchWalk":
        if bone=="pelvis": pos=(0,0,-23+0.8*abs(s2)); rot=(0,1.5*s,-8)
        elif bone=="spine_01": rot=(0,0,9)
        elif bone=="thigh_l": rot=(0,42+15*s,0)
        elif bone=="thigh_r": rot=(0,42-15*s,0)
        elif bone=="calf_l": rot=(0,-70+18*max(0,-s),0)
        elif bone=="calf_r": rot=(0,-70+18*max(0,s),0)
        elif bone=="upperarm_l": rot=(0,-15*s,0)
        elif bone=="upperarm_r": rot=(0,15*s,0)
    elif state=="jumpStart":
        # anticipation first 40%, explosive extension afterwards
        if u<0.4:
            a=smooth01(u/0.4)
            if bone=="pelvis": pos=(0,0,-16*a)
            elif bone in ("thigh_l","thigh_r"): rot=(0,32*a,0)
            elif bone in ("calf_l","calf_r"): rot=(0,-55*a,0)
            elif bone=="spine_01": rot=(0,0,8*a)
            elif bone in ("upperarm_l","upperarm_r"): rot=(0,-18*a if bone.endswith('_l') else 18*a,0)
        else:
            a=smooth01((u-0.4)/0.6)
            if bone=="pelvis": pos=(0,0,-16*(1-a)+7*a)
            elif bone in ("thigh_l","thigh_r"): rot=(0,32*(1-a)-8*a,0)
            elif bone in ("calf_l","calf_r"): rot=(0,-55*(1-a)+10*a,0)
            elif bone=="spine_01": rot=(0,0,8*(1-a)-4*a)
            elif bone=="upperarm_l": rot=(0,-18*(1-a)-35*a,0)
            elif bone=="upperarm_r": rot=(0,18*(1-a)+35*a,0)
    elif state=="fallLoop":
        if bone=="pelvis": pos=(0,0,-2+0.6*s); rot=(0,2*s,0)
        elif bone=="spine_01": rot=(0,0,-6)
        elif bone=="thigh_l": rot=(0,10+4*s,0)
        elif bone=="thigh_r": rot=(0,10-4*s,0)
        elif bone=="calf_l": rot=(0,-18+4*s,0)
        elif bone=="calf_r": rot=(0,-18-4*s,0)
        elif bone=="upperarm_l": rot=(0,-38,12+3*s)
        elif bone=="upperarm_r": rot=(0,38,-12-3*s)
    elif state=="landSoft":
        # start slightly extended, compress near 45%, recover by end
        a=math.sin(math.pi*u)
        if bone=="pelvis": pos=(0,0,-22*a)
        elif bone in ("thigh_l","thigh_r"): rot=(0,38*a,0)
        elif bone in ("calf_l","calf_r"): rot=(0,-68*a,0)
        elif bone in ("foot_l","foot_r"): rot=(0,20*a,0)
        elif bone=="spine_01": rot=(0,0,10*a)
        elif bone=="upperarm_l": rot=(0,-15*a,0)
        elif bone=="upperarm_r": rot=(0,15*a,0)
    elif state=="landHard":
        # stronger compression and torso counter-motion; still in-place for CharacterMovement-driven gameplay
        a=math.sin(math.pi*u)
        recoil=math.sin(math.pi*clamp((u-0.18)/0.82,0.0,1.0))
        if bone=="pelvis": pos=(0,0,-34*a)
        elif bone in ("thigh_l","thigh_r"): rot=(0,52*a,0)
        elif bone in ("calf_l","calf_r"): rot=(0,-86*a,0)
        elif bone in ("foot_l","foot_r"): rot=(0,28*a,0)
        elif bone in ("ball_l","ball_r"): rot=(0,-12*a,0)
        elif bone=="spine_01": rot=(0,0,15*a-4*recoil)
        elif bone=="spine_03": rot=(0,0,-8*recoil)
        elif bone=="upperarm_l": rot=(0,-24*a,5*recoil)
        elif bone=="upperarm_r": rot=(0,24*a,-5*recoil)
        elif bone=="head": rot=(0,0,-4*recoil)
    elif state in ("turnLeft90","turnRight90"):
        side=1 if state=="turnLeft90" else -1
        a=smooth01(u)
        # in-place visual turn on pelvis/spine; Character controller can drive actor yaw
        if bone=="pelvis": rot=(0,side*45*a,0)
        elif bone=="spine_01": rot=(0,side*25*a,0)
        elif bone=="spine_03": rot=(0,side*20*a,0)
        elif bone=="thigh_l": rot=(0,side*(12*math.sin(math.pi*u)),0)
        elif bone=="thigh_r": rot=(0,-side*(12*math.sin(math.pi*u)),0)
        elif bone=="upperarm_l": rot=(0,-side*12*math.sin(math.pi*u),0)
        elif bone=="upperarm_r": rot=(0,side*12*math.sin(math.pi*u),0)
    return pos,rot

def build_sequence(mesh,state,cfg,overwrite=True):
    path=OUTPUT_PATH+"/"+cfg['name']
    if overwrite and unreal.EditorAssetLibrary.does_asset_exist(path): unreal.EditorAssetLibrary.delete_asset(path)
    skeleton=mesh.get_editor_property("skeleton")
    factory=unreal.AnimSequenceFactory()
    factory.set_editor_property("target_skeleton",skeleton)
    factory.set_editor_property("preview_skeletal_mesh",mesh)
    tools=unreal.AssetToolsHelpers.get_asset_tools()
    seq=tools.create_asset(cfg['name'],OUTPUT_PATH,unreal.AnimSequence,factory)
    if not seq: raise RuntimeError("Cannot create "+path)
    try: seq.create_animation(mesh)
    except Exception as e: warn("create_animation ref pose: "+str(e))
    seq.set_editor_property("loop",bool(cfg['loop']))
    seq.set_editor_property("enable_root_motion",False)
    ctrl=seq.controller
    ref=get_ref(mesh)
    duration_frames=int(cfg['frames'])
    sample_count=duration_frames+1
    ctrl.open_bracket("IronOath v180 real procedural animation")
    try:
        try: ctrl.set_frame_rate(unreal.FrameRate(FPS,1),False)
        except Exception: ctrl.set_frame_rate(unreal.FrameRate(numerator=FPS,denominator=1),False)
        try: ctrl.set_number_of_frames(unreal.FrameNumber(duration_frames),False)
        except Exception: ctrl.set_number_of_frames(duration_frames,False)
        existing=set(str(x) for x in seq.get_editor_property("animation_track_names"))
        for bone in ANIM_BONES:
            if bone not in ref: continue
            base_pos,base_rot,base_scl=ref[bone]
            poss=[]; rots=[]; scls=[]
            for i in range(sample_count):
                u=i/duration_frames if duration_frames>0 else 0
                phase=2*math.pi*u
                dp,de=delta_profile(state,bone,phase,u)
                pos=(base_pos[0]+dp[0],base_pos[1]+dp[1],base_pos[2]+dp[2])
                dq=axis_quat(*de)
                q=quat_mul(base_rot,dq)
                poss.append(uv(pos)); rots.append(uq(q)); scls.append(uv(base_scl))
            if bone not in existing:
                try: ctrl.add_bone_track(bone,False)
                except Exception as exc: warn("add track %s: %s"%(bone,exc))
            ok=ctrl.set_bone_track_keys(bone,poss,rots,scls,False)
            if not ok: warn("set_bone_track_keys failed: "+bone)
    finally:
        ctrl.close_bracket()
    unreal.EditorAssetLibrary.save_loaded_asset(seq)
    log("GENERATED REAL UAnimSequence %s (%d playable frames, %d sampled keys)"%(path,duration_frames,sample_count))
    return seq

def first_asset(paths):
    for p in paths:
        a=unreal.load_asset(p)
        if a: return a
    return None

def setup_retarget(target_mesh):
    source_ikr=first_asset(SOURCE_IKRIG_CANDIDATES); source_mesh=first_asset(SOURCE_MESH_CANDIDATES)
    if not source_ikr or not source_mesh: return None,None,None
    target_ikr=unreal.load_asset(TARGET_IKRIG_PATH)
    if not target_ikr:
        tools=unreal.AssetToolsHelpers.get_asset_tools(); pkg,name=TARGET_IKRIG_PATH.rsplit('/',1)
        target_ikr=tools.create_asset(name,pkg,unreal.IKRigDefinition,unreal.IKRigDefinitionFactory())
        ctl=unreal.IKRigController.get_controller(target_ikr); ctl.set_skeletal_mesh(target_mesh); ctl.set_retarget_root("pelvis")
        for n,s,e in CHAINS:
            try: ctl.add_retarget_chain(n,s,e,"")
            except Exception: pass
        unreal.EditorAssetLibrary.save_loaded_asset(target_ikr)
    rtg=unreal.load_asset(RETARGETER_PATH)
    if not rtg:
        tools=unreal.AssetToolsHelpers.get_asset_tools(); pkg,name=RETARGETER_PATH.rsplit('/',1)
        rtg=tools.create_asset(name,pkg,unreal.IKRetargeter,unreal.IKRetargetFactory())
    ctl=unreal.IKRetargeterController.get_controller(rtg)
    ctl.set_ik_rig(unreal.RetargetSourceOrTarget.SOURCE,source_ikr); ctl.set_ik_rig(unreal.RetargetSourceOrTarget.TARGET,target_ikr)
    ctl.set_preview_mesh(unreal.RetargetSourceOrTarget.SOURCE,source_mesh); ctl.set_preview_mesh(unreal.RetargetSourceOrTarget.TARGET,target_mesh)
    try: ctl.auto_map_chains(unreal.AutoMapChainType.FUZZY,True)
    except Exception: pass
    unreal.EditorAssetLibrary.save_loaded_asset(rtg)
    return source_mesh,source_ikr,rtg

def source_registry():
    reg=unreal.AssetRegistryHelpers.get_asset_registry(); items=[]
    for root in ["/Game/Characters/Mannequins/Animations/Manny","/Game/Characters/Mannequins/Animations"]:
        try: items+=list(reg.get_assets_by_path(root,recursive=True))
        except Exception: pass
    return {str(a.asset_name):a for a in items}

def try_retarget(state,cfg,target_mesh,source_mesh,rtg,registry):
    if not source_mesh or not rtg or state not in SOURCE_NAMES: return False
    source=None
    for n in SOURCE_NAMES[state]:
        if n in registry: source=registry[n]; break
    if not source: return False
    # UE5.8 prefers RunBatchRetarget(inputs). Keep deprecated call only as a compatibility fallback.
    try:
        inputs=unreal.IKRetargetBatchOperationInputs()
        values={
            "assets_to_retarget":[source], "source_mesh":source_mesh, "target_mesh":target_mesh,
            "ik_retarget_asset":rtg, "search":str(source.asset_name), "replace":cfg['name'],
            "prefix":"", "suffix":"", "target_path":OUTPUT_PATH, "use_source_path":False,
            "include_referenced_assets":False, "overwrite_existing_files":True, "retain_additive_flags":True
        }
        for key,val in values.items():
            try: inputs.set_editor_property(key,val)
            except Exception: pass
        out=unreal.IKRetargetBatchOperation.run_batch_retarget(inputs)
        if out:
            log("RETARGETED REAL source %s -> %s via RunBatchRetarget"%(source.asset_name,cfg['name'])); return True
    except Exception as exc:
        warn("RunBatchRetarget %s: %s"%(state,exc))
    try:
        out=unreal.IKRetargetBatchOperation.duplicate_and_retarget([source],source_mesh,target_mesh,rtg,
            search=str(source.asset_name),replace=cfg['name'],prefix="",suffix="",target_path=OUTPUT_PATH,
            use_source_path=False,include_referenced_assets=False,overwrite_existing_files=True)
        if out:
            log("RETARGETED REAL source %s -> %s via legacy fallback"%(source.asset_name,cfg['name'])); return True
    except Exception as exc:
        warn("legacy retarget %s: %s"%(state,exc))
    return False

def main():
    mesh=unreal.load_asset(TARGET_MESH)
    if not mesh: raise RuntimeError("Import Female B first: "+TARGET_MESH)
    unreal.EditorAssetLibrary.make_directory(OUTPUT_PATH)
    source_mesh,source_ikr,rtg=setup_retarget(mesh)
    registry=source_registry() if source_mesh else {}
    made=[]
    for state,cfg in CLIPS.items():
        used=False
        if cfg['policy']=="retarget_or_generate": used=try_retarget(state,cfg,mesh,source_mesh,rtg,registry)
        if not used: build_sequence(mesh,state,cfg,True)
        made.append(cfg['name'])
    unreal.EditorAssetLibrary.save_directory(OUTPUT_PATH,only_if_is_dirty=False,recursive=True)
    log("DONE. Actual core AnimationSequence assets: %d"%len(made))
    log("Run 02_VALIDATE_REAL_ANIMSEQUENCES_V180_UE58.py next")
main()
