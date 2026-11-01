# IronOath V188 Finger Grip precheck for UE 5.8
import unreal
MESH="/Game/IronOath/Characters/Female/SKM_IronOath_Female_B"
CLASS_PATH="/Script/IronOathAnimationRuntime.IronOathFemaleBAnimInstance"
FINGERS=[]
for side in ("l","r"):
    for finger in ("thumb","index","middle","ring","pinky"):
        for seg in (1,2,3): FINGERS.append(f"{finger}_{seg:02d}_{side}")
def log(x): unreal.log("[IronOath V188 PRECHECK] "+str(x))
def fail(x): unreal.log_error("[IronOath V188 PRECHECK] "+str(x)); return False
def main():
    ok=True
    mesh=unreal.load_asset(MESH)
    if not mesh: ok=fail("Missing Female B mesh: "+MESH)
    else:
        comp=unreal.SkeletalMeshComponent()
        try: comp.set_skinned_asset_and_update(mesh,True)
        except Exception:
            try: comp.set_skeletal_mesh(mesh)
            except Exception: comp.set_editor_property("skeletal_mesh",mesh)
        missing=[b for b in FINGERS if comp.get_bone_index(b)<0]
        if missing: ok=fail("Missing finger bones: "+str(missing))
        else: log("PASS 30/30 finger bones")
    cls=unreal.load_class(None,CLASS_PATH)
    if not cls: log("Runtime class not loaded yet. Copy/compile plugin 1.7.0, then re-run validation.")
    else: log("PASS runtime class loaded")
    if not ok: raise RuntimeError("V188 precheck failed; see Output Log")
    log("PASS structure. Next: wire CR_FemaleB_Fingers_V188 after V187 Hand IK and calibrate local flexion/spread axes once.")
main()
