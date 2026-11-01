# IronOath v181 - validate Female B locomotion assets in Unreal Engine 5.8
import unreal
MESH="/Game/IronOath/Characters/Female/SKM_IronOath_Female_B"
GROUND="/Game/IronOath/Characters/Female/Animations/Locomotion/BS_FemaleB_Grounded"
CROUCH="/Game/IronOath/Characters/Female/Animations/Locomotion/BS_FemaleB_Crouch"
ABP="/Game/IronOath/Characters/Female/Animations/ABP_FemaleB"
REQUIRED_VARS=["Speed","Direction","VerticalSpeed","Acceleration","YawDelta","bIsInAir","bIsCrouching","bIsSprinting","bShouldMove","bJustLanded","bHardLand","bTurnLeft90","bTurnRight90"]

def path(o):
    try: return o.get_path_name()
    except Exception: return str(o)

def samples(obj):
    try: return int(obj.get_number_of_blend_samples())
    except Exception:
        try: return len(obj.get_editor_property("sample_data"))
        except Exception: return -1

def main():
    failed=[]; pending=[]
    mesh=unreal.load_asset(MESH)
    if not mesh: raise RuntimeError("V181 QA FAIL: missing Female B mesh")
    skel=mesh.get_editor_property("skeleton")
    for p,min_samples in ((GROUND,15),(CROUCH,2)):
        a=unreal.load_asset(p)
        if not a: failed.append(p+":missing"); continue
        n=samples(a)
        if n<min_samples: failed.append(p+":samples="+str(n))
        try:
            askel=a.get_editor_property("skeleton")
            if askel and path(askel)!=path(skel): failed.append(p+":wrong skeleton")
        except Exception: pass
        unreal.log("[v181 QA] %s samples=%s"%(p,n))
    bp=unreal.load_asset(ABP)
    if not bp: failed.append(ABP+":missing")
    else:
        parent=unreal.BlueprintEditorLibrary.get_blueprint_parent_class(bp)
        parent_s=str(parent)
        names=set(str(x).split('.')[-1] for x in unreal.BlueprintEditorLibrary.list_member_variable_names(bp,True))
        native_runtime="IronOathFemaleBAnimInstance" in parent_s
        if not native_runtime:
            miss=[v for v in REQUIRED_VARS if not any(v==n or n.endswith(v) for n in names)]
            if miss: failed.append("ABP missing vars: "+", ".join(miss))
        graphs=[str(x) for x in unreal.BlueprintEditorLibrary.list_graph_names(bp)]
        if not any("LocomotionSM" in g for g in graphs): pending.append("AnimGraph LocomotionSM has not been detected yet")
        compile_ok=unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        if not compile_ok: failed.append("ABP compile failed")
        unreal.log("[v181 QA] ABP parent=%s native_runtime=%s graphs=%s"%(parent_s,native_runtime,graphs))
    if failed: raise RuntimeError("V181 LOCOMOTION QA FAILED: "+" | ".join(failed))
    if pending:
        unreal.log_warning("[IronOath v181 QA] ASSET PASS / INTEGRATION PENDING: "+" | ".join(pending))
        unreal.log_warning("[IronOath v181 QA] Wire LocomotionSM per contract, compile/save ABP, then run this validator again.")
    else:
        unreal.log("[IronOath v181 QA] PASS: BlendSpaces + ABP + LocomotionSM detected")
main()
