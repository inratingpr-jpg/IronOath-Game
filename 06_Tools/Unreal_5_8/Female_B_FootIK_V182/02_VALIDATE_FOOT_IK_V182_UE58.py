# IronOath v182 - validate Foot IK integration assets in UE5.8
import unreal
MESH="/Game/IronOath/Characters/Female/SKM_IronOath_Female_B"
ABP="/Game/IronOath/Characters/Female/Animations/ABP_FemaleB"
RIG="/Game/IronOath/Characters/Female/Animations/IK/CR_FemaleB_FootIK"
NATIVE="/Script/IronOathAnimationRuntime.IronOathFemaleBAnimInstance"
REQ_NATIVE={
    "FootIKAlpha":"foot_ik_alpha",
    "PelvisIKOffsetZ":"pelvis_ik_offset_z",
    "LeftFootIKOffset":"left_foot_ik_offset",
    "RightFootIKOffset":"right_foot_ik_offset",
    "LeftFootIKRotation":"left_foot_ik_rotation",
    "RightFootIKRotation":"right_foot_ik_rotation",
    "bLeftFootGrounded":"b_left_foot_grounded",
    "bRightFootGrounded":"b_right_foot_grounded",
    "GroundSlopeAngle":"ground_slope_angle"
}

def main():
    fail=[]; pending=[]
    if not unreal.load_asset(MESH): fail.append("Female B mesh missing")
    bp=unreal.load_asset(ABP)
    if not bp: fail.append("ABP_FemaleB missing")
    rig=unreal.load_asset(RIG)
    if not rig: fail.append("CR_FemaleB_FootIK missing")
    cls=unreal.load_class(None,NATIVE)
    if not cls:
        fail.append("V182 IronOathAnimationRuntime plugin class not loaded")
    else:
        cdo=unreal.get_default_object(cls)
        for cpp_name, py_name in REQ_NATIVE.items():
            ok=False
            for candidate in (py_name, cpp_name):
                try:
                    cdo.get_editor_property(candidate)
                    ok=True
                    break
                except Exception:
                    pass
            if not ok: fail.append("native property missing: "+cpp_name)
    if bp:
        try:
            parent=unreal.BlueprintEditorLibrary.get_blueprint_parent_class(bp)
            if "IronOathFemaleBAnimInstance" not in str(parent):
                pending.append("ABP_FemaleB is not reparented to IronOathFemaleBAnimInstance")
            unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        except Exception as e: fail.append("ABP compile/check: "+str(e))
        # Best-effort graph node inspection. The graph may be nested or editor API may not expose plugin nodes.
        try:
            found=False
            for g in unreal.BlueprintEditorLibrary.list_graphs(bp):
                nodes=list(g.get_editor_property("nodes"))
                for n in nodes:
                    title=unreal.BlueprintEditorLibrary.get_node_title(n) if isinstance(n,unreal.K2Node) else n.get_name()
                    if "Control Rig" in str(title) or "CR_FemaleB_FootIK" in str(title): found=True
            if not found: pending.append("Control Rig node CR_FemaleB_FootIK not detected in ABP AnimGraph")
        except Exception as e:
            pending.append("AnimGraph node inspection unavailable: "+str(e))
    if fail: raise RuntimeError("V182 FOOT IK QA FAILED: "+" | ".join(fail))
    if pending:
        unreal.log_warning("[IronOath v182 QA] ASSET/RUNTIME PASS; GRAPH PENDING: "+" | ".join(pending))
        unreal.log_warning("[IronOath v182 QA] Wire the graph from FOOT_IK_ANIMGRAPH_CONTRACT_V182.json, compile/save ABP, then rerun.")
    else:
        unreal.log("[IronOath v182 QA] PASS: runtime + rig + ABP graph detected")
main()
