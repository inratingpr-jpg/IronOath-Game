# IronOath V189 - create one AnimMontage shell per combat/tool sequence
import unreal
MESH="/Game/IronOath/Characters/Female/SKM_IronOath_Female_B"
SEQ_ROOT="/Game/IronOath/Characters/Female/Animations/CombatToolsV189"
OUT="/Game/IronOath/Characters/Female/Animations/CombatToolsV189/Montages"
NAMES=['A_FemaleB_Knife_Light_01_V189', 'A_FemaleB_Knife_Light_02_V189', 'A_FemaleB_Knife_Heavy_V189', 'A_FemaleB_Sword_Light_01_V189', 'A_FemaleB_Sword_Light_02_V189', 'A_FemaleB_Sword_Heavy_V189', 'A_FemaleB_Axe_Light_V189', 'A_FemaleB_Axe_Heavy_V189', 'A_FemaleB_Axe_Chop_Wood_V189', 'A_FemaleB_Pickaxe_Mine_V189', 'A_FemaleB_Pickaxe_Combat_V189', 'A_FemaleB_Spear_Thrust_01_V189', 'A_FemaleB_Spear_Thrust_02_V189', 'A_FemaleB_Spear_Heavy_Thrust_V189', 'A_FemaleB_Spear_Sweep_V189']
def log(x): unreal.log("[IronOath V189 MONTAGE] "+str(x))
def main():
 mesh=unreal.load_asset(MESH)
 if not mesh: raise RuntimeError("Female B missing")
 unreal.EditorAssetLibrary.make_directory(OUT)
 tools=unreal.AssetToolsHelpers.get_asset_tools(); sk=mesh.get_editor_property("skeleton")
 for seqname in NAMES:
  seq=unreal.load_asset(SEQ_ROOT+"/"+seqname)
  if not seq: raise RuntimeError("Missing sequence "+seqname)
  mname="AM_"+seqname[2:]; path=OUT+"/"+mname
  if unreal.EditorAssetLibrary.does_asset_exist(path): unreal.EditorAssetLibrary.delete_asset(path)
  fac=unreal.AnimMontageFactory(); fac.set_editor_property("target_skeleton",sk); fac.set_editor_property("preview_skeletal_mesh",mesh); fac.set_editor_property("source_animation",seq)
  m=tools.create_asset(mname,OUT,unreal.AnimMontage,fac)
  if not m: raise RuntimeError("Cannot create "+path)
  # Factory creates a valid montage from sequence. UpperBodyCombat slot is an AnimBP/Skeleton integration contract.
  unreal.EditorAssetLibrary.save_loaded_asset(m); log("created "+path)
 unreal.EditorAssetLibrary.save_directory(OUT,only_if_is_dirty=False,recursive=True)
 log("DONE. Add/assign UpperBodyCombat slot in ABP, then run 03_ADD_COMBAT_NOTIFIES...")
main()
