import unreal
MESH='/Game/IronOath/Characters/Female/SKM_IronOath_Female_B'
OUT='/Game/IronOath/Characters/Female/Animations/ClimbingV196'
def get(p):
 a=unreal.load_asset(p)
 if not a: raise RuntimeError('Missing '+p)
 return a
def set_axis(bs,i,name,lo,hi,grid):
 p=list(bs.get_editor_property('blend_parameters')); a=p[i]
 for k,v in (('display_name',name),('min',float(lo)),('max',float(hi)),('grid_num',int(grid)),('snap_to_grid',False),('wrap_input',False)):
  try: a.set_editor_property(k,v)
  except Exception: pass
 p[i]=a; bs.set_editor_property('blend_parameters',p)
def sample(bs,anim,axis,speed,rate=1.0):
 idx=bs.add_sample(anim,unreal.Vector(float(axis),float(speed),0.0))
 if idx is not None and int(idx)>=0 and abs(rate-1.0)>0.001:
  try:
   arr=list(bs.get_editor_property('sample_data')); x=arr[int(idx)]; x.set_editor_property('rate_scale',float(rate)); arr[int(idx)]=x; bs.set_editor_property('sample_data',arr)
  except Exception: pass
def main():
 mesh=get(MESH); unreal.EditorAssetLibrary.make_directory(OUT); path=OUT+'/BS_FemaleB_Ladder_V196'
 if unreal.EditorAssetLibrary.does_asset_exist(path): unreal.EditorAssetLibrary.delete_asset(path)
 fac=unreal.BlendSpaceFactoryNew(); fac.set_editor_property('target_skeleton',mesh.get_editor_property('skeleton')); fac.set_editor_property('preview_skeletal_mesh',mesh)
 bs=unreal.AssetToolsHelpers.get_asset_tools().create_asset('BS_FemaleB_Ladder_V196',OUT,unreal.BlendSpace,fac)
 if not bs: raise RuntimeError('Cannot create '+path)
 set_axis(bs,0,'ClimbAxis',-1,1,4); set_axis(bs,1,'Speed',0,210,5); bs.set_editor_property('loop',True)
 idle=get(OUT+'/A_FemaleB_Ladder_Idle_V196'); up=get(OUT+'/A_FemaleB_Ladder_ClimbUp_V196'); down=get(OUT+'/A_FemaleB_Ladder_ClimbDown_V196')
 for a in (-1,0,1): sample(bs,idle,a,0)
 sample(bs,down,-1,145); sample(bs,up,1,145); sample(bs,down,-1,210,1.30); sample(bs,up,1,210,1.30)
 try: bs.resample_data(); bs.validate_sample_data()
 except Exception: pass
 unreal.EditorAssetLibrary.save_loaded_asset(bs); unreal.log('[IronOath V196 BLEND] '+path)
main()
