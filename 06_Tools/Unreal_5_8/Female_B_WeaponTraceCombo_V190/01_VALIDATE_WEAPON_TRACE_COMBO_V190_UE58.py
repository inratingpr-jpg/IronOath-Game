# IronOath V190 static asset/plugin validation in UE5.8
import unreal
MONTAGE_DIR="/Game/IronOath/Characters/Female/Animations/CombatToolsV189"
EXPECTED=[
"AM_FemaleB_Knife_Light_01_V189","AM_FemaleB_Knife_Light_02_V189","AM_FemaleB_Knife_Heavy_V189",
"AM_FemaleB_Sword_Light_01_V189","AM_FemaleB_Sword_Light_02_V189","AM_FemaleB_Sword_Heavy_V189",
"AM_FemaleB_Axe_Light_V189","AM_FemaleB_Axe_Heavy_V189","AM_FemaleB_Axe_Chop_Wood_V189",
"AM_FemaleB_Pickaxe_Mine_V189","AM_FemaleB_Pickaxe_Combat_V189",
"AM_FemaleB_Spear_Thrust_01_V189","AM_FemaleB_Spear_Thrust_02_V189","AM_FemaleB_Spear_Heavy_Thrust_V189","AM_FemaleB_Spear_Sweep_V189"]
def log(x): unreal.log("[IronOath V190 VALIDATE] "+str(x))
def main():
 for c in ["IronOathWeaponTraceComponent","IronOathCombatComboComponent"]:
  p="/Script/IronOathAnimationRuntime."+c
  if not unreal.load_class(None,p): raise RuntimeError("Missing runtime class: "+p)
 missing=[n for n in EXPECTED if not unreal.EditorAssetLibrary.does_asset_exist(MONTAGE_DIR+"/"+n)]
 if missing: unreal.log_warning("Missing V189 montages: "+str(missing))
 else: log("PASS all 15 V189 montages present")
 log("Manual PIE/server checks: one actor once per swing; no traces outside HitWindow; client bAuthorityOnly emits no authoritative hits; combo buffer consumes in ComboWindow.")
main()
