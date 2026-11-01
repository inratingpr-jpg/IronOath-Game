# IronOath v184 - validation for directional transition assets in Unreal Engine 5.8
import unreal
TRANS="/Game/IronOath/Characters/Female/Animations/Transitions"
CLIPS=["A_FemaleB_Start_Fwd","A_FemaleB_Start_Back","A_FemaleB_Start_L","A_FemaleB_Start_R","A_FemaleB_Stop_Fwd","A_FemaleB_Stop_Back","A_FemaleB_Stop_L","A_FemaleB_Stop_R","A_FemaleB_Pivot_L_135","A_FemaleB_Pivot_R_135","A_FemaleB_Pivot_L_180","A_FemaleB_Pivot_R_180"]
BS=["BS_FemaleB_Start_Directional","BS_FemaleB_Stop_Directional","BS_FemaleB_Pivot_Directional"]
def log(x): unreal.log("[IronOath v184 VALIDATE] "+str(x))
def warn(x): unreal.log_warning("[IronOath v184 VALIDATE] "+str(x))
def main():
 missing=[]
 for n in CLIPS+BS:
  if not unreal.load_asset(TRANS+"/"+n): missing.append(n)
 if missing: raise RuntimeError("Missing V184 assets: "+", ".join(missing))
 curve_fail=[]
 for n in [x for x in CLIPS if "_Stop_" in x]:
  seq=unreal.load_asset(TRANS+"/"+n)
  try:
   names=[str(x) for x in unreal.AnimationLibrary.get_animation_curve_names(seq,unreal.RawCurveTrackTypes.RCT_FLOAT)]
  except Exception:
   try: names=[str(x) for x in unreal.AnimationLibrary.get_float_curve_names(seq)]
   except Exception: names=[]
  if names and "DistanceToStop" not in names: curve_fail.append(n)
 if curve_fail: warn("DistanceToStop not detected on: "+", ".join(curve_fail))
 for n in BS:
  a=unreal.load_asset(TRANS+"/"+n)
  try: log("%s samples=%s"%(n,a.get_number_of_blend_samples()))
  except Exception: log(n+" exists")
 log("PASS: 12 transition sequences + 3 directional BlendSpaces exist.")
 log("Runtime/ABP behavior still requires C++ compile + PIE QA.")
main()
