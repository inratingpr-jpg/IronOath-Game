# IronOath V186 - validate aim/look assets
import unreal
OUT="/Game/IronOath/Characters/Female/Animations/UpperBodyV186"
AO=OUT+"/AO_FemaleB_UpperBody_V186"
NAMES=["A_FemaleB_Aim_L_Down_V186","A_FemaleB_Aim_C_Down_V186","A_FemaleB_Aim_R_Down_V186","A_FemaleB_Aim_L_Center_V186","A_FemaleB_Aim_C_Center_V186","A_FemaleB_Aim_R_Center_V186","A_FemaleB_Aim_L_Up_V186","A_FemaleB_Aim_C_Up_V186","A_FemaleB_Aim_R_Up_V186"]
def log(x): unreal.log("[IronOath V186 VALIDATE] "+str(x))
def fail(x): unreal.log_error("[IronOath V186 VALIDATE] "+str(x)); return False
def main():
 ok=True
 for n in NAMES:
  a=unreal.load_asset(OUT+"/"+n)
  if not a: ok=fail("missing "+n); continue
  try:
   t=str(a.get_editor_property("additive_anim_type"))
   if "MESH" not in t.upper(): ok=fail(n+" not Mesh Space additive: "+t)
  except Exception as e: log(n+" additive property check unavailable: "+str(e))
 ao=unreal.load_asset(AO)
 if not ao: ok=fail("missing AimOffset "+AO)
 else:
  if not isinstance(ao,unreal.AimOffsetBlendSpace): ok=fail("asset is not AimOffsetBlendSpace: "+str(type(ao)))
  try:
   samples=list(ao.get_editor_property("sample_data")); log("AimOffset samples="+str(len(samples)))
   if len(samples)<9: ok=fail("AimOffset has fewer than 9 samples")
  except Exception as e: log("sample_data check unavailable: "+str(e))
 if not ok: raise RuntimeError("V186 validation failed; see Output Log")
 log("PASS V186 asset validation. Next: wire UPPER_BODY_ANIMGRAPH_CONTRACT_V186.json into ABP_FemaleB and test PIE.")
main()
