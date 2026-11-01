# IronOath V185 - create BS_FemaleB_8Way in UE5.8
import unreal
MESH="/Game/IronOath/Characters/Female/SKM_IronOath_Female_B"
CORE="/Game/IronOath/Characters/Female/Animations/RealCore"
V185="/Game/IronOath/Characters/Female/Animations/DirectionalV185"
OUT=V185; PATH=OUT+"/BS_FemaleB_8Way"
def log(x): unreal.log("[IronOath V185 BLEND] "+str(x))
def get(path):
 a=unreal.load_asset(path)
 if not a: raise RuntimeError("Missing asset: "+path)
 return a
def set_axis(bs,i,name,lo,hi,grid,wrap=False):
 p=list(bs.get_editor_property("blend_parameters")); a=p[i]
 for k,v in (("display_name",name),("min",float(lo)),("max",float(hi)),("grid_num",int(grid)),("snap_to_grid",False),("wrap_input",bool(wrap))):
  try: a.set_editor_property(k,v)
  except Exception: pass
 p[i]=a; bs.set_editor_property("blend_parameters",p)
def sample(bs,anim,d,s,rate=1.0):
 pos=unreal.Vector(float(d),float(s),0.0)
 idx=bs.add_sample(anim,pos)
 if idx is not None and int(idx)>=0 and abs(rate-1.0)>0.001:
  try:
   arr=list(bs.get_editor_property("sample_data")); x=arr[int(idx)]; x.set_editor_property("rate_scale",float(rate)); arr[int(idx)]=x; bs.set_editor_property("sample_data",arr)
  except Exception: pass
def main():
 mesh=get(MESH); skel=mesh.get_editor_property("skeleton")
 if unreal.EditorAssetLibrary.does_asset_exist(PATH): unreal.EditorAssetLibrary.delete_asset(PATH)
 unreal.EditorAssetLibrary.make_directory(OUT)
 fac=unreal.BlendSpaceFactoryNew(); fac.set_editor_property("target_skeleton",skel); fac.set_editor_property("preview_skeletal_mesh",mesh)
 bs=unreal.AssetToolsHelpers.get_asset_tools().create_asset("BS_FemaleB_8Way",OUT,unreal.BlendSpace,fac)
 if not bs: raise RuntimeError("Could not create "+PATH)
 set_axis(bs,0,"Direction",-180,180,8,True); set_axis(bs,1,"Speed",0,600,8,False); bs.set_editor_property("loop",True)
 try: bs.set_editor_property("interpolate_using_grid",False); bs.set_editor_property("target_weight_interpolation_speed_per_sec",8.0)
 except Exception: pass
 idle=get(CORE+"/A_FemaleB_Idle")
 wf=get(CORE+"/A_FemaleB_Walk_Fwd"); wb=get(CORE+"/A_FemaleB_Walk_Back"); wl=get(CORE+"/A_FemaleB_Strafe_L"); wr=get(CORE+"/A_FemaleB_Strafe_R")
 rf=get(CORE+"/A_FemaleB_Run_Fwd"); sf=get(CORE+"/A_FemaleB_Sprint_Fwd")
 w={-135:get(V185+"/A_FemaleB_Walk_BL_V185"),-90:wl,-45:get(V185+"/A_FemaleB_Walk_FL_V185"),0:wf,45:get(V185+"/A_FemaleB_Walk_FR_V185"),90:wr,135:get(V185+"/A_FemaleB_Walk_BR_V185"),180:wb,-180:wb}
 r={-135:get(V185+"/A_FemaleB_Run_BL_V185"),-90:get(V185+"/A_FemaleB_Run_L_V185"),-45:get(V185+"/A_FemaleB_Run_FL_V185"),0:rf,45:get(V185+"/A_FemaleB_Run_FR_V185"),90:get(V185+"/A_FemaleB_Run_R_V185"),135:get(V185+"/A_FemaleB_Run_BR_V185"),180:get(V185+"/A_FemaleB_Run_B_V185"),-180:get(V185+"/A_FemaleB_Run_B_V185")}
 for d in (-180,-135,-90,-45,0,45,90,135,180): sample(bs,idle,d,0)
 for d,a in w.items(): sample(bs,a,d,170)
 for d,a in r.items(): sample(bs,a,d,380)
 # Sprint row reuses directional run cycles with controlled rate; forward keeps the dedicated sprint clip.
 for d,a in r.items(): sample(bs,sf if d==0 else a,d,600,1.15 if d!=0 else 1.0)
 try: bs.resample_data(); bs.validate_sample_data()
 except Exception: pass
 unreal.EditorAssetLibrary.save_loaded_asset(bs); unreal.EditorAssetLibrary.save_directory(OUT,only_if_is_dirty=False,recursive=True)
 log("DONE: "+PATH); log("Use DirectionalBlendAngle + Speed. Keep V184 Start/Stop/Pivot states higher priority.")
main()
