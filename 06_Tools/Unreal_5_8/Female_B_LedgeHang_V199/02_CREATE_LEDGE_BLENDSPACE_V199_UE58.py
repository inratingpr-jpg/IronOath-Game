import unreal
MESH='/Game/IronOath/Characters/Female/SKM_IronOath_Female_B'; OUT='/Game/IronOath/Characters/Female/Animations/LedgeV199'
def asset(n):
 a=unreal.load_asset(OUT+'/'+n)
 if not a:raise RuntimeError('Missing '+n)
 return a
def main():
 m=unreal.load_asset(MESH)
 if not m:raise RuntimeError('Female B missing')
 path=OUT+'/BS_FemaleB_LedgeShimmy_V199'
 if unreal.EditorAssetLibrary.does_asset_exist(path):unreal.EditorAssetLibrary.delete_asset(path)
 f=unreal.BlendSpaceFactory1D();f.set_editor_property('target_skeleton',m.get_editor_property('skeleton'));f.set_editor_property('preview_skeletal_mesh',m)
 bs=unreal.AssetToolsHelpers.get_asset_tools().create_asset('BS_FemaleB_LedgeShimmy_V199',OUT,unreal.BlendSpace1D,f)
 p=list(bs.get_editor_property('blend_parameters'));a=p[0]
 for k,v in [('display_name','Shimmy'),('min',-1.0),('max',1.0),('grid_num',4),('snap_to_grid',False)]:
  try:a.set_editor_property(k,v)
  except Exception:pass
 p[0]=a;bs.set_editor_property('blend_parameters',p);bs.set_editor_property('loop',True)
 for x,n in [(-1,'A_FemaleB_Ledge_ShimmyL_V199'),(0,'A_FemaleB_Ledge_HangIdle_V199'),(1,'A_FemaleB_Ledge_ShimmyR_V199')]:
  try:bs.add_sample(asset(n),unreal.Vector(float(x),0,0))
  except Exception:
   d=list(bs.get_editor_property('sample_data'));s=unreal.BlendSample();s.set_editor_property('animation',asset(n));s.set_editor_property('sample_value',unreal.Vector(float(x),0,0));d.append(s);bs.set_editor_property('sample_data',d)
 try:bs.resample_data();bs.validate_sample_data()
 except Exception:pass
 unreal.EditorAssetLibrary.save_loaded_asset(bs);unreal.log('[IronOath V199 BS] created '+path)
main()
