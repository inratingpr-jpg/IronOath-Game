# IronOath V189 Combat/Tool precheck for UE5.8
import unreal
MESH="/Game/IronOath/Characters/Female/SKM_IronOath_Female_B"
ABP="/Game/IronOath/Characters/Female/Animations/ABP_FemaleB"
def log(x): unreal.log("[IronOath V189 PRECHECK] "+str(x))
def main():
 m=unreal.load_asset(MESH)
 if not m: raise RuntimeError("Female B mesh missing: "+MESH)
 sk=m.get_editor_property("skeleton")
 comp=unreal.SkeletalMeshComponent()
 try: comp.set_skinned_asset_and_update(m,True)
 except Exception:
  try: comp.set_skeletal_mesh(m)
  except Exception: comp.set_editor_property("skeletal_mesh",m)
 for b in ["spine_01","spine_03","upperarm_l","lowerarm_l","hand_l","upperarm_r","lowerarm_r","hand_r"]:
  if comp.get_bone_index(b)<0: raise RuntimeError("Required bone missing: "+b)
 classes=["/Script/IronOathAnimationRuntime.AnimNotify_IronOathCombatImpact","/Script/IronOathAnimationRuntime.AnimNotifyState_IronOathHitWindow","/Script/IronOathAnimationRuntime.AnimNotifyState_IronOathComboWindow"]
 missing=[c for c in classes if not unreal.load_class(None,c)]
 if missing: unreal.log_warning("Compile/enable IronOathAnimationRuntime 1.8.0 before 03_ADD_NOTIFIES. Missing now: "+str(missing))
 log("PASS mesh/skeleton. Skeleton="+str(sk))
 log("Run 01_BUILD_COMBAT_TOOL_ANIMS_V189_UE58.py next")
main()
