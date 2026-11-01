# IronOath V188 Finger Grip structural validation for UE 5.8
import unreal
MESH="/Game/IronOath/Characters/Female/SKM_IronOath_Female_B"
CLASS_PATH="/Script/IronOathAnimationRuntime.IronOathFemaleBAnimInstance"
FINGERS=[f"{finger}_{seg:02d}_{side}" for side in ("l","r") for finger in ("thumb","index","middle","ring","pinky") for seg in (1,2,3)]
def log(x): unreal.log("[IronOath V188 VALIDATE] "+str(x))
def fail(x): unreal.log_error("[IronOath V188 VALIDATE] "+str(x)); return False
def main():
    ok=True
    mesh=unreal.load_asset(MESH)
    if not mesh: ok=fail("Missing Female B mesh")
    else:
        comp=unreal.SkeletalMeshComponent()
        try: comp.set_skinned_asset_and_update(mesh,True)
        except Exception:
            try: comp.set_skeletal_mesh(mesh)
            except Exception: comp.set_editor_property("skeletal_mesh",mesh)
        missing=[b for b in FINGERS if comp.get_bone_index(b)<0]
        if missing: ok=fail("Missing finger bones: "+str(missing))
    cls=unreal.load_class(None,CLASS_PATH)
    if not cls: ok=fail("Runtime class not loaded. Compile/copy plugin 1.7.0 first.")
    if not ok: raise RuntimeError("V188 structural validation failed; see Output Log")
    log("PASS V188 structure. PIE visual calibration remains required for local finger flexion/spread axes and item-specific contact.")
main()
