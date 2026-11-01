# IronOath v181 - PRECHECK Female B locomotion system for Unreal Engine 5.8
import unreal
MESH="/Game/IronOath/Characters/Female/SKM_IronOath_Female_B"
CORE="/Game/IronOath/Characters/Female/Animations/RealCore"
REQUIRED=[
"A_FemaleB_Idle","A_FemaleB_Walk_Fwd","A_FemaleB_Walk_Back","A_FemaleB_Run_Fwd",
"A_FemaleB_Sprint_Fwd","A_FemaleB_Strafe_L","A_FemaleB_Strafe_R","A_FemaleB_Jump_Start",
"A_FemaleB_Fall_Loop","A_FemaleB_Land_Soft","A_FemaleB_Land_Hard","A_FemaleB_Crouch_Idle",
"A_FemaleB_Crouch_Walk","A_FemaleB_Turn_L_90","A_FemaleB_Turn_R_90"]

def main():
    mesh=unreal.load_asset(MESH)
    if not mesh: raise RuntimeError("V181 PRECHECK FAIL: missing Female B mesh: "+MESH)
    skel=mesh.get_editor_property("skeleton")
    if not skel: raise RuntimeError("V181 PRECHECK FAIL: Female B has no Skeleton")
    missing=[n for n in REQUIRED if not unreal.load_asset(CORE+"/"+n)]
    if missing:
        raise RuntimeError("V181 PRECHECK FAIL: run V180 builder first. Missing: "+", ".join(missing))
    unreal.log("[IronOath v181 PRECHECK] PASS - Female B mesh/skeleton and 15 V180 core clips are present")
    unreal.log("[IronOath v181 PRECHECK] Next: 01_CREATE_BLENDSPACES_V181_UE58.py")
main()
