import unreal
MESH='/Game/IronOath/Characters/Female/SKM_IronOath_Female_B'
SEQ='/Game/IronOath/Characters/Female/Animations/AgilityV198'
OUT=SEQ+'/Montages'
ITEMS=[
 ('A_FemaleB_Agility_SprintVault_V198','FullBodyTraversal'),
 ('A_FemaleB_Agility_Slide_V198','FullBodyAgility'),
 ('A_FemaleB_Agility_DiveRoll_V198','FullBodyAgility')]
def main():
 mesh=unreal.load_asset(MESH)
 if not mesh: raise RuntimeError('Female B missing')
 unreal.EditorAssetLibrary.make_directory(OUT); tools=unreal.AssetToolsHelpers.get_asset_tools(); sk=mesh.get_editor_property('skeleton')
 for slot in sorted(set(s for _,s in ITEMS)):
  try:
   if hasattr(sk,'register_slot_node'): sk.register_slot_node(unreal.Name(slot))
  except Exception as e: unreal.log_warning('[IronOath V198 MONTAGE] register '+slot+' manually if needed: '+str(e))
 for n,slot in ITEMS:
  seq=unreal.load_asset(SEQ+'/'+n)
  if not seq: raise RuntimeError('Missing '+n)
  mname='AM_'+n[2:]; path=OUT+'/'+mname
  if unreal.EditorAssetLibrary.does_asset_exist(path): unreal.EditorAssetLibrary.delete_asset(path)
  fac=unreal.AnimMontageFactory(); fac.set_editor_property('target_skeleton',sk); fac.set_editor_property('preview_skeletal_mesh',mesh); fac.set_editor_property('source_animation',seq)
  m=tools.create_asset(mname,OUT,unreal.AnimMontage,fac)
  if not m: raise RuntimeError('Cannot create '+path)
  try:
   tracks=m.get_editor_property('slot_anim_tracks')
   if tracks: tracks[0].set_editor_property('slot_name',unreal.Name(slot)); m.set_editor_property('slot_anim_tracks',tracks)
  except Exception as e: unreal.log_warning('[IronOath V198 MONTAGE] Set '+slot+' manually for '+mname+': '+str(e))
  unreal.EditorAssetLibrary.save_loaded_asset(m)
 unreal.EditorAssetLibrary.save_directory(OUT,only_if_is_dirty=False,recursive=True)
 unreal.log('[IronOath V198 MONTAGE] DONE. Production SprintVault should use TraversalEnd Motion Warping with root-motion montage.')
main()
