# IronOath v184 - create Start/Stop/Pivot directional BlendSpaces in Unreal Engine 5.8
import unreal
MESH="/Game/IronOath/Characters/Female/SKM_IronOath_Female_B"; TRANS="/Game/IronOath/Characters/Female/Animations/Transitions"
def log(x): unreal.log("[IronOath v184 BS] "+str(x))
def asset(n):
 a=unreal.load_asset(TRANS+"/"+n)
 if not a: raise RuntimeError("Missing transition clip: "+n+". Run 01_BUILD first.")
 return a
def axis(bs,name,lo,hi,grid,wrap=False):
 p=list(bs.get_editor_property("blend_parameters")); a=p[0]
 for k,v in (("display_name",name),("min",float(lo)),("max",float(hi)),("grid_num",int(grid)),("snap_to_grid",False),("wrap_input",bool(wrap))):
  try: a.set_editor_property(k,v)
  except Exception: pass
 p[0]=a; bs.set_editor_property("blend_parameters",p)
def add(bs,anim,x):
 try: bs.add_sample(anim,unreal.Vector(float(x),0,0))
 except Exception:
  data=list(bs.get_editor_property("sample_data")); s=unreal.BlendSample(); s.set_editor_property("animation",anim); s.set_editor_property("sample_value",unreal.Vector(float(x),0,0)); data.append(s); bs.set_editor_property("sample_data",data)
def make(name,samples,lo=-180,hi=180,wrap=False):
 path=TRANS+"/"+name
 if unreal.EditorAssetLibrary.does_asset_exist(path): unreal.EditorAssetLibrary.delete_asset(path)
 mesh=unreal.load_asset(MESH); fac=unreal.BlendSpaceFactory1D(); fac.set_editor_property("target_skeleton",mesh.get_editor_property("skeleton")); fac.set_editor_property("preview_skeletal_mesh",mesh)
 bs=unreal.AssetToolsHelpers.get_asset_tools().create_asset(name,TRANS,unreal.BlendSpace1D,fac)
 if not bs: raise RuntimeError("Cannot create "+path)
 axis(bs,"Direction" if "Pivot" not in name else "PivotAngle",lo,hi,8,wrap); bs.set_editor_property("loop",False)
 try: bs.set_editor_property("target_weight_interpolation_speed_per_sec",10.0)
 except Exception: pass
 for x,n in samples: add(bs,asset(n),x)
 try: bs.resample_data(); bs.validate_sample_data()
 except Exception: pass
 unreal.EditorAssetLibrary.save_loaded_asset(bs); log("created "+path)
def main():
 if not unreal.load_asset(MESH): raise RuntimeError("Female B mesh missing")
 make("BS_FemaleB_Start_Directional",[(-180,"A_FemaleB_Start_Back"),(-90,"A_FemaleB_Start_L"),(0,"A_FemaleB_Start_Fwd"),(90,"A_FemaleB_Start_R"),(180,"A_FemaleB_Start_Back")],wrap=True)
 make("BS_FemaleB_Stop_Directional",[(-180,"A_FemaleB_Stop_Back"),(-90,"A_FemaleB_Stop_L"),(0,"A_FemaleB_Stop_Fwd"),(90,"A_FemaleB_Stop_R"),(180,"A_FemaleB_Stop_Back")],wrap=True)
 make("BS_FemaleB_Pivot_Directional",[(-180,"A_FemaleB_Pivot_L_180"),(-135,"A_FemaleB_Pivot_L_135"),(135,"A_FemaleB_Pivot_R_135"),(180,"A_FemaleB_Pivot_R_180")],wrap=False)
 unreal.EditorAssetLibrary.save_directory(TRANS,only_if_is_dirty=False,recursive=True); log("DONE. 3 BlendSpaces created. Next: wire ABP then run 03_VALIDATE")
main()
