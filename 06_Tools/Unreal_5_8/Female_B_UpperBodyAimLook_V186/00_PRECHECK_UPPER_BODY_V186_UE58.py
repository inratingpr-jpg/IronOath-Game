# IronOath V186 - Upper Body/Aim/Look precheck for UE5.8
import unreal
MESH="/Game/IronOath/Characters/Female/SKM_IronOath_Female_B"
BASE="/Game/IronOath/Characters/Female/Animations/RealCore/A_FemaleB_Idle"
REQ=["spine_01","spine_02","spine_03","neck_01","head"]
def log(x): unreal.log("[IronOath V186 PRECHECK] "+str(x))
def main():
 mesh=unreal.load_asset(MESH)
 if not mesh: raise RuntimeError("Missing Female B mesh: "+MESH)
 if not unreal.load_asset(BASE): raise RuntimeError("Missing base idle: "+BASE)
 comp=unreal.SkeletalMeshComponent()
 try: comp.set_skinned_asset_and_update(mesh,True)
 except Exception:
  try: comp.set_skeletal_mesh(mesh)
  except Exception: comp.set_editor_property("skeletal_mesh",mesh)
 missing=[b for b in REQ if comp.get_bone_index(b)<0]
 if missing: raise RuntimeError("Missing upper-body bones: "+str(missing))
 if not hasattr(unreal,"AimOffsetBlendSpace"): raise RuntimeError("UE Python does not expose AimOffsetBlendSpace. Ensure Editor scripting modules are available.")
 log("PASS bones="+str(REQ)); log("PASS AimOffsetBlendSpace exposed")
 log("Next: 01_BUILD_AIM_POSES_V186_UE58.py")
main()
