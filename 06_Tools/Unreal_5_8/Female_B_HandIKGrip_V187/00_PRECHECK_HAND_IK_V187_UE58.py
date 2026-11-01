# IronOath V187 - Hand IK/Grip precheck for UE5.8
import unreal
MESH="/Game/IronOath/Characters/Female/SKM_IronOath_Female_B"
REQ=["clavicle_l","upperarm_l","lowerarm_l","hand_l","clavicle_r","upperarm_r","lowerarm_r","hand_r","spine_03"]
def log(x): unreal.log("[IronOath V187 PRECHECK] "+str(x))
def main():
 mesh=unreal.load_asset(MESH)
 if not mesh: raise RuntimeError("Missing Female B mesh: "+MESH)
 comp=unreal.SkeletalMeshComponent()
 try: comp.set_skinned_asset_and_update(mesh,True)
 except Exception:
  try: comp.set_skeletal_mesh(mesh)
  except Exception: comp.set_editor_property("skeletal_mesh",mesh)
 missing=[b for b in REQ if comp.get_bone_index(b)<0]
 if missing: raise RuntimeError("Missing required arm bones: "+str(missing))
 for helper in ["ik_hand_l","ik_hand_r"]:
  if comp.get_bone_index(helper)>=0: log("NOTE optional helper exists: "+helper)
 log("PASS arm chains: upperarm -> lowerarm -> hand on both sides")
 log("V187 does not require ik_hand helper bones")
 log("Required item socket convention: Grip_R + Grip_L")
 log("Next: compile IronOathAnimationRuntime 1.6.0, wire HAND_IK_ANIMGRAPH_CONTRACT_V187.json, then run 01_VALIDATE_HAND_IK_V187_UE58.py")
main()
