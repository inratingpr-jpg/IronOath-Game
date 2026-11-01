# IronOath v180 - non-destructive precheck before building Female B real animations in UE5.8
import unreal
TARGET_MESH="/Game/IronOath/Characters/Female/SKM_IronOath_Female_B"
MANNY_RIG="/Game/Characters/Mannequins/Rigs/IK_Mannequin"
MANNY_MESHES=["/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple","/Game/Characters/Mannequins/Meshes/SKM_Manny"]
REQUIRED_BONES=["root","pelvis","spine_01","spine_02","spine_03","neck_01","head","clavicle_l","clavicle_r","upperarm_l","upperarm_r","lowerarm_l","lowerarm_r","hand_l","hand_r","thigh_l","thigh_r","calf_l","calf_r","foot_l","foot_r","ball_l","ball_r"]

def main():
    mesh=unreal.load_asset(TARGET_MESH)
    if not mesh:
        raise RuntimeError("PRECHECK FAIL: Female B Skeletal Mesh missing: "+TARGET_MESH)
    comp=unreal.SkeletalMeshComponent()
    try: comp.set_skinned_asset_and_update(mesh,True)
    except Exception:
        try: comp.set_skeletal_mesh(mesh)
        except Exception: comp.set_editor_property("skeletal_mesh",mesh)
    missing=[b for b in REQUIRED_BONES if comp.get_bone_index(b)<0]
    unreal.log("[IronOath v180 PRECHECK] Female B mesh OK")
    if missing:
        unreal.log_warning("[IronOath v180 PRECHECK] Missing optional/core bones: "+", ".join(missing))
    else:
        unreal.log("[IronOath v180 PRECHECK] Core animation bones OK: %d"%len(REQUIRED_BONES))
    source_rig=unreal.load_asset(MANNY_RIG)
    source_mesh=next((unreal.load_asset(p) for p in MANNY_MESHES if unreal.load_asset(p)),None)
    if source_rig and source_mesh:
        unreal.log("[IronOath v180 PRECHECK] Manny source available: retarget-first mode enabled")
    else:
        unreal.log_warning("[IronOath v180 PRECHECK] Manny source not found. Builder will use procedural fallback clips.")
    unreal.log("[IronOath v180 PRECHECK] PASS - safe to run 01_BUILD_REAL_ANIMSEQUENCES_V180_UE58.py")
main()
