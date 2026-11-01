import unreal
MESH='/Game/IronOath/Characters/Female/SKM_IronOath_Female_B'
OUT='/Game/IronOath/Characters/Female/Animations/SwimmingV195'
def get(p):
 a=unreal.load_asset(p)
 if not a: raise RuntimeError('Missing '+p)
 return a
def set_axis(bs,i,name,lo,hi,grid,wrap=False):
 p=list(bs.get_editor_property('blend_parameters')); a=p[i]
 for k,v in (('display_name',name),('min',float(lo)),('max',float(hi)),('grid_num',int(grid)),('snap_to_grid',False),('wrap_input',bool(wrap))):
  try: a.set_editor_property(k,v)
  except Exception: pass
 p[i]=a; bs.set_editor_property('blend_parameters',p)
def sample(bs,anim,d,s,rate=1.0):
 idx=bs.add_sample(anim,unreal.Vector(float(d),float(s),0.0))
 if idx is not None and int(idx)>=0 and abs(rate-1.0)>0.001:
  try:
   arr=list(bs.get_editor_property('sample_data')); x=arr[int(idx)]; x.set_editor_property('rate_scale',float(rate)); arr[int(idx)]=x; bs.set_editor_property('sample_data',arr)
  except Exception: pass
def create(mesh,name,prefix,maxspeed):
 path=OUT+'/'+name
 if unreal.EditorAssetLibrary.does_asset_exist(path): unreal.EditorAssetLibrary.delete_asset(path)
 fac=unreal.BlendSpaceFactoryNew(); fac.set_editor_property('target_skeleton',mesh.get_editor_property('skeleton')); fac.set_editor_property('preview_skeletal_mesh',mesh)
 bs=unreal.AssetToolsHelpers.get_asset_tools().create_asset(name,OUT,unreal.BlendSpace,fac)
 if not bs: raise RuntimeError('Could not create '+path)
 set_axis(bs,0,'Direction',-180,180,8,True); set_axis(bs,1,'Speed',0,maxspeed,6,False); bs.set_editor_property('loop',True)
 idle=get(OUT+'/A_FemaleB_Swim_'+prefix+'Idle_V195')
 f=get(OUT+'/A_FemaleB_Swim_'+prefix+'Fwd_V195'); b=get(OUT+'/A_FemaleB_Swim_'+prefix+'Back_V195'); l=get(OUT+'/A_FemaleB_Swim_'+prefix+'Left_V195'); r=get(OUT+'/A_FemaleB_Swim_'+prefix+'Right_V195')
 for d in (-180,-135,-90,-45,0,45,90,135,180): sample(bs,idle,d,0)
 row={-180:b,-135:b,-90:l,-45:f,0:f,45:f,90:r,135:b,180:b}
 base=260.0 if prefix=='Surface' else 320.0
 for d,a in row.items(): sample(bs,a,d,base)
 if maxspeed>base:
  for d,a in row.items(): sample(bs,a,d,maxspeed,1.15)
 try: bs.resample_data(); bs.validate_sample_data()
 except Exception: pass
 unreal.EditorAssetLibrary.save_loaded_asset(bs); unreal.log('[IronOath V195 BLEND] '+path)
def main():
 mesh=get(MESH); unreal.EditorAssetLibrary.make_directory(OUT)
 create(mesh,'BS_FemaleB_Swim_Surface_V195','Surface',420)
 create(mesh,'BS_FemaleB_Swim_Underwater_V195','Underwater',420)
 unreal.EditorAssetLibrary.save_directory(OUT,only_if_is_dirty=False,recursive=True)
 unreal.log('[IronOath V195 BLEND] DONE. Build SwimmingSM per SWIMMING_ANIMGRAPH_CONTRACT_V195.json')
main()
