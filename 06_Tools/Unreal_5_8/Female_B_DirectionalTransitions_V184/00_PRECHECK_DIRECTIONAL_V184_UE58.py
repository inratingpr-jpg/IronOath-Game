# IronOath v184 - directional transition precheck for Unreal Engine 5.8
import unreal
MESH="/Game/IronOath/Characters/Female/SKM_IronOath_Female_B"
CORE="/Game/IronOath/Characters/Female/Animations/RealCore"
REQ=["A_FemaleB_Idle","A_FemaleB_Walk_Fwd","A_FemaleB_Run_Fwd","A_FemaleB_Strafe_L","A_FemaleB_Strafe_R"]
def log(x): unreal.log("[IronOath v184 PRECHECK] "+str(x))
def main():
    mesh=unreal.load_asset(MESH)
    if not mesh: raise RuntimeError("Female B mesh missing: "+MESH)
    missing=[n for n in REQ if not unreal.load_asset(CORE+"/"+n)]
    if missing: raise RuntimeError("Run V180 first. Missing core clips: "+", ".join(missing))
    skel=mesh.get_editor_property("skeleton")
    log("Female B OK: "+mesh.get_name())
    log("Skeleton: "+(skel.get_name() if skel else "NONE"))
    log("Core locomotion prerequisites OK: %d"%len(REQ))
    log("Next: 01_BUILD_TRANSITION_ANIMS_V184_UE58.py")
main()
