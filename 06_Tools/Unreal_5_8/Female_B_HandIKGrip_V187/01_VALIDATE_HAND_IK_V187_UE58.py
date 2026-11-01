# IronOath V187 - editor-side structural validation after plugin compile
import unreal
MESH="/Game/IronOath/Characters/Female/SKM_IronOath_Female_B"
CLASS_PATH="/Script/IronOathAnimationRuntime.IronOathFemaleBAnimInstance"
REQ=["upperarm_l","lowerarm_l","hand_l","upperarm_r","lowerarm_r","hand_r"]
def log(x): unreal.log("[IronOath V187 VALIDATE] "+str(x))
def fail(x): unreal.log_error("[IronOath V187 VALIDATE] "+str(x)); return False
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
  missing=[b for b in REQ if comp.get_bone_index(b)<0]
  if missing: ok=fail("Missing arm bones: "+str(missing))
 cls=unreal.load_class(None,CLASS_PATH)
 if not cls: ok=fail("Runtime class not loaded. Compile/copy plugin 1.6.0 first: "+CLASS_PATH)
 else: log("PASS runtime class loaded: "+str(cls))
 if not ok: raise RuntimeError("V187 structural validation failed; see Output Log")
 log("PASS V187 structure. PIE test remains required for actual Grip_L alignment and elbow-pole calibration.")
main()
