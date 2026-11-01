# IronOath V190 precheck / UE 5.8
import unreal
MESH="/Game/IronOath/Characters/Female/SKM_IronOath_Female_B"
MONTAGE_DIR="/Game/IronOath/Characters/Female/Animations/CombatToolsV189"
CLASSES=[
 "/Script/IronOathAnimationRuntime.IronOathWeaponTraceComponent",
 "/Script/IronOathAnimationRuntime.IronOathCombatComboComponent",
 "/Script/IronOathAnimationRuntime.AnimNotifyState_IronOathHitWindow",
]
def log(x): unreal.log("[IronOath V190 PRECHECK] "+str(x))
def main():
 if not unreal.load_asset(MESH): raise RuntimeError("Female B mesh missing: "+MESH)
 missing=[]
 for p in CLASSES:
  if not unreal.load_class(None,p): missing.append(p)
 if missing: raise RuntimeError("Compile/enable IronOathAnimationRuntime 1.9.0 first. Missing: "+str(missing))
 assets=unreal.EditorAssetLibrary.list_assets(MONTAGE_DIR,recursive=False,include_folder=False)
 montages=[a for a in assets if "/AM_FemaleB_" in a]
 if len(montages)<15: unreal.log_warning("V189 combat montages found %d/15. Run FIX10 build/montage scripts first."%len(montages))
 log("PASS plugin classes. V189 montages found: %d"%len(montages))
 log("Next: add IronOathWeaponTraceComponent + IronOathCombatComboComponent to your Character, then set weapon Trace_Base/Trace_Tip sockets.")
main()
