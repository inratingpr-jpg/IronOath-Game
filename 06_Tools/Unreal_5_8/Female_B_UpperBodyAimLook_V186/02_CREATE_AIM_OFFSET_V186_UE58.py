# IronOath V186 - create 2D Aim Offset from V186 additive poses in UE5.8
import unreal
MESH="/Game/IronOath/Characters/Female/SKM_IronOath_Female_B"
BASE="/Game/IronOath/Characters/Female/Animations/RealCore/A_FemaleB_Idle"
OUT="/Game/IronOath/Characters/Female/Animations/UpperBodyV186"
PATH=OUT+"/AO_FemaleB_UpperBody_V186"
SAMPLES=[(-90,-60,"A_FemaleB_Aim_L_Down_V186"),(0,-60,"A_FemaleB_Aim_C_Down_V186"),(90,-60,"A_FemaleB_Aim_R_Down_V186"),(-90,0,"A_FemaleB_Aim_L_Center_V186"),(0,0,"A_FemaleB_Aim_C_Center_V186"),(90,0,"A_FemaleB_Aim_R_Center_V186"),(-90,60,"A_FemaleB_Aim_L_Up_V186"),(0,60,"A_FemaleB_Aim_C_Up_V186"),(90,60,"A_FemaleB_Aim_R_Up_V186")]
def log(x): unreal.log("[IronOath V186 AIMOFFSET] "+str(x))
def set_axis(bs,i,name,lo,hi,grid):
 p=list(bs.get_editor_property("blend_parameters")); a=p[i]
 for k,v in (("display_name",name),("min",float(lo)),("max",float(hi)),("grid_num",int(grid)),("snap_to_grid",False),("wrap_input",False)):
  try: a.set_editor_property(k,v)
  except Exception: pass
 p[i]=a; bs.set_editor_property("blend_parameters",p)
def main():
 mesh=unreal.load_asset(MESH); base=unreal.load_asset(BASE)
 if not mesh or not base: raise RuntimeError("Missing mesh/base")
 if unreal.EditorAssetLibrary.does_asset_exist(PATH): unreal.EditorAssetLibrary.delete_asset(PATH)
 unreal.EditorAssetLibrary.make_directory(OUT)
 cls=getattr(unreal,"AimOffsetBlendSpace",None)
 if cls is None: raise RuntimeError("AimOffsetBlendSpace class not exposed by this UE build")
 factory_cls=getattr(unreal,"AimOffsetBlendSpaceFactoryNew",None)
 if factory_cls:
  fac=factory_cls()
 else:
  fac=unreal.BlendSpaceFactoryNew()
 for prop,val in (("target_skeleton",mesh.get_editor_property("skeleton")),("preview_skeletal_mesh",mesh)):
  try: fac.set_editor_property(prop,val)
  except Exception: pass
 ao=unreal.AssetToolsHelpers.get_asset_tools().create_asset("AO_FemaleB_UpperBody_V186",OUT,cls,fac)
 if not ao: raise RuntimeError("Could not create "+PATH)
 set_axis(ao,0,"Yaw",-90,90,4); set_axis(ao,1,"Pitch",-60,60,4)
 try: ao.set_editor_property("loop",False)
 except Exception: pass
 try: ao.set_editor_property("preview_base_pose",base)
 except Exception: pass
 for yaw,pitch,name in SAMPLES:
  anim=unreal.load_asset(OUT+"/"+name)
  if not anim: raise RuntimeError("Missing aim pose: "+name)
  idx=ao.add_sample(anim,unreal.Vector(float(yaw),float(pitch),0.0))
  if idx is None: raise RuntimeError("Failed sample: "+name)
 try: ao.resample_data(); ao.validate_sample_data()
 except Exception as e: log("resample/validate note: "+str(e))
 unreal.EditorAssetLibrary.save_loaded_asset(ao); unreal.EditorAssetLibrary.save_directory(OUT,only_if_is_dirty=False,recursive=True)
 log("DONE: "+PATH+" with 9 samples")
 log("Drive with AimOffsetYaw/AimOffsetPitch; blend alpha = AimOffsetAlpha")
main()
