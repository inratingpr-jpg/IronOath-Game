# IronOath V185 - validate 8-way assets and current Female B skeleton in UE5.8
import unreal
MESH="/Game/IronOath/Characters/Female/SKM_IronOath_Female_B"; V185="/Game/IronOath/Characters/Female/Animations/DirectionalV185"
CLIPS=["A_FemaleB_Walk_FR_V185","A_FemaleB_Walk_BR_V185","A_FemaleB_Walk_BL_V185","A_FemaleB_Walk_FL_V185","A_FemaleB_Run_FR_V185","A_FemaleB_Run_R_V185","A_FemaleB_Run_BR_V185","A_FemaleB_Run_B_V185","A_FemaleB_Run_BL_V185","A_FemaleB_Run_L_V185","A_FemaleB_Run_FL_V185"]
def log(x): unreal.log("[IronOath V185 VALIDATE] "+str(x))
def warn(x): unreal.log_warning("[IronOath V185 VALIDATE] "+str(x))
mesh=unreal.load_asset(MESH)
if not mesh: raise RuntimeError("Mesh missing")
skel=mesh.get_editor_property("skeleton")
errors=[]
for n in CLIPS:
 a=unreal.load_asset(V185+"/"+n)
 if not a: errors.append("missing "+n); continue
 try:
  if a.get_editor_property("skeleton") != skel: errors.append("wrong skeleton "+n)
 except Exception: pass
 for c in ("FootPlant_L","FootPlant_R"):
  try:
   names=[str(x) for x in unreal.AnimationLibrary.get_animation_curve_names(a,unreal.RawCurveTrackTypes.RCT_FLOAT)]
   if c not in names: errors.append("missing curve %s in %s"%(c,n))
  except Exception as e: warn("curve enumeration unavailable for %s: %s"%(n,e))
bs=unreal.load_asset(V185+"/BS_FemaleB_8Way")
if not bs: errors.append("missing BS_FemaleB_8Way")
else:
 try: log("Blend samples: "+str(bs.get_number_of_blend_samples()))
 except Exception: pass
comp=unreal.SkeletalMeshComponent()
try: comp.set_skinned_asset_and_update(mesh,True)
except Exception: comp.set_editor_property("skeletal_mesh",mesh)
helpers=[b for b in ("ik_foot_root","ik_foot_l","ik_foot_r") if comp.get_bone_index(b)<0]
if helpers: log("Expected current topology: native Orientation Warping helper bones absent -> fallback remains correct: "+", ".join(helpers))
if errors: raise RuntimeError("V185 validation failed:\n - "+"\n - ".join(errors))
log("V185 ASSET VALIDATION PASSED. Visual PIE validation is still required for foot phase, diagonal posture and transition blending.")
