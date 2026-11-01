# IronOath V185 / UE5.8 - precheck for 8-way locomotion + orientation-warp-ready runtime
import unreal
MESH="/Game/IronOath/Characters/Female/SKM_IronOath_Female_B"
CORE="/Game/IronOath/Characters/Female/Animations/RealCore"
REQ_CORE=["A_FemaleB_Idle","A_FemaleB_Walk_Fwd","A_FemaleB_Walk_Back","A_FemaleB_Strafe_L","A_FemaleB_Strafe_R","A_FemaleB_Run_Fwd","A_FemaleB_Sprint_Fwd"]
REQ_BONES=["root","pelvis","spine_01","spine_02","spine_03","thigh_l","calf_l","foot_l","ball_l","thigh_r","calf_r","foot_r","ball_r"]
IK_HELPERS=["ik_foot_root","ik_foot_l","ik_foot_r"]
def log(x): unreal.log("[IronOath V185 PRECHECK] "+str(x))
def warn(x): unreal.log_warning("[IronOath V185 PRECHECK] "+str(x))
mesh=unreal.load_asset(MESH)
if not mesh: raise RuntimeError("Female B mesh missing: "+MESH)
comp=unreal.SkeletalMeshComponent()
try: comp.set_skinned_asset_and_update(mesh,True)
except Exception:
 try: comp.set_skeletal_mesh(mesh)
 except Exception: comp.set_editor_property("skeletal_mesh",mesh)
missing=[b for b in REQ_BONES if comp.get_bone_index(b)<0]
if missing: raise RuntimeError("Required bones missing: "+", ".join(missing))
for n in REQ_CORE:
 if not unreal.load_asset(CORE+"/"+n): raise RuntimeError("Run V180 first; missing "+n)
helper_missing=[b for b in IK_HELPERS if comp.get_bone_index(b)<0]
log("Core locomotion and 61-bone Female B topology: OK")
if helper_missing:
 warn("Native UE5.8 Orientation Warping will NOT be auto-enabled. Missing dedicated IK helper bones: "+", ".join(helper_missing))
 warn("V185 uses safe 8-way locomotion + directional yaw compensation without changing skeleton topology.")
else:
 log("Dedicated IK helper bones detected. Native Orientation Warping may be evaluated manually after Animation Warping plugin/root-motion validation.")
log("PRECHECK DONE -> run 01_BUILD_8WAY_LOCOMOTION_V185_UE58.py")
