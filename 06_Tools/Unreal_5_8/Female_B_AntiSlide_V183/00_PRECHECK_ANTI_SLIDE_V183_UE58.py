# IronOath v183 - precheck Anti-Slide / Foot Lock for Unreal Engine 5.8
import unreal

MESH="/Game/IronOath/Characters/Female/SKM_IronOath_Female_B"
ABP="/Game/IronOath/Characters/Female/Animations/ABP_FemaleB"
CORE="/Game/IronOath/Characters/Female/Animations/RealCore"
REQ=["A_FemaleB_Idle","A_FemaleB_Walk_Fwd","A_FemaleB_Walk_Back","A_FemaleB_Run_Fwd","A_FemaleB_Sprint_Fwd","A_FemaleB_Strafe_L","A_FemaleB_Strafe_R","A_FemaleB_Crouch_Idle","A_FemaleB_Crouch_Walk"]

def log(x): unreal.log("[IronOath v183 PRECHECK] "+str(x))
def warn(x): unreal.log_warning("[IronOath v183 PRECHECK] "+str(x))

def main():
    mesh=unreal.load_asset(MESH)
    if not mesh: raise RuntimeError("Female B mesh missing: "+MESH)
    skel=mesh.get_editor_property("skeleton")
    comp=unreal.SkeletalMeshComponent()
    try: comp.set_skeletal_mesh(mesh)
    except Exception:
        try: comp.set_skinned_asset_and_update(mesh,True)
        except Exception: comp.set_editor_property("skeletal_mesh",mesh)
    for b in ("pelvis","thigh_l","calf_l","foot_l","ball_l","thigh_r","calf_r","foot_r","ball_r"):
        if comp.get_bone_index(b)<0: raise RuntimeError("Required bone missing: "+b)
    missing=[]
    for n in REQ:
        if not unreal.load_asset(CORE+"/"+n): missing.append(n)
    if missing: raise RuntimeError("Run V180 builder first. Missing: "+", ".join(missing))
    if not unreal.load_asset(ABP): warn("ABP_FemaleB missing. Run V181 before wiring V183 runtime outputs.")
    log("Female B skeleton OK: "+str(skel.get_name()))
    log("Core locomotion assets OK: %d"%len(REQ))
    log("No ik_foot_* bones are required by FIX4.")
    log("PASS. Next run 01_ADD_FOOT_PLANT_CURVES_V183_UE58.py")
main()
