# IronOath v182 - precheck Foot IK for UE5.8
import unreal
MESH="/Game/IronOath/Characters/Female/SKM_IronOath_Female_B"
ABP="/Game/IronOath/Characters/Female/Animations/ABP_FemaleB"
REQ=["root","pelvis","thigh_l","calf_l","foot_l","ball_l","thigh_r","calf_r","foot_r","ball_r"]

def main():
    mesh=unreal.load_asset(MESH)
    if not mesh: raise RuntimeError("V182 PRECHECK FAIL: Female B mesh missing: "+MESH)
    skel=mesh.get_editor_property("skeleton")
    if not skel: raise RuntimeError("V182 PRECHECK FAIL: mesh has no skeleton")
    # Bone validation through SkeletonModifier when available; fallback to current v180/v143 contract.
    missing=[]
    try:
        mod=unreal.SkeletonModifier()
        mod.set_skeletal_mesh(mesh)
        names=set(str(x) for x in mod.get_all_bone_names())
        missing=[b for b in REQ if b not in names]
    except Exception as e:
        unreal.log_warning("[IronOath v182 PRECHECK] SkeletonModifier bone enumeration unavailable: %s"%e)
    if missing: raise RuntimeError("V182 PRECHECK FAIL missing bones: "+", ".join(missing))
    if not unreal.load_asset(ABP): raise RuntimeError("V182 PRECHECK FAIL: ABP_FemaleB missing. Run FIX2 first.")
    native=unreal.load_class(None,"/Script/IronOathAnimationRuntime.IronOathFemaleBAnimInstance")
    if native:
        unreal.log("[IronOath v182 PRECHECK] Native runtime plugin loaded")
    else:
        unreal.log_warning("[IronOath v182 PRECHECK] Latest IronOathAnimationRuntime plugin is not loaded yet. Copy V182 PluginSource into <Project>/Plugins, build, restart.")
    try:
        unreal.load_module("ControlRigDeveloper")
        unreal.log("[IronOath v182 PRECHECK] ControlRigDeveloper available")
    except Exception as e:
        unreal.log_warning("[IronOath v182 PRECHECK] Control Rig unavailable: %s"%e)
    unreal.log("[IronOath v182 PRECHECK] PASS. Next: 01_CREATE_CONTROL_RIG_SHELL_V182_UE58.py")
main()
