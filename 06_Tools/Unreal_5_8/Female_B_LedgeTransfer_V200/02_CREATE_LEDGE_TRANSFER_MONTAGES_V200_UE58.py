import unreal
MESH='/Game/IronOath/Characters/Female/SKM_IronOath_Female_B'; SEQ='/Game/IronOath/Characters/Female/Animations/LedgeTransferV200'; OUT=SEQ+'/Montages'
ITEMS=['A_FemaleB_Ledge_CornerInnerL_V200','A_FemaleB_Ledge_CornerInnerR_V200','A_FemaleB_Ledge_CornerOuterL_V200','A_FemaleB_Ledge_CornerOuterR_V200','A_FemaleB_Ledge_TransferL_V200','A_FemaleB_Ledge_TransferR_V200','A_FemaleB_Ledge_TransferUp_V200','A_FemaleB_Ledge_TransferDown_V200','A_FemaleB_Ledge_TransferCatch_V200']
def main():
 m=unreal.load_asset(MESH)
 if not m:raise RuntimeError('Female B missing')
 sk=m.get_editor_property('skeleton');unreal.EditorAssetLibrary.make_directory(OUT)
 try:
  if hasattr(sk,'register_slot_node'):sk.register_slot_node(unreal.Name('FullBodyLedgeTransfer'))
 except Exception as e:unreal.log_warning('[V200] register FullBodyLedgeTransfer manually if needed: '+str(e))
 for n in ITEMS:
  s=unreal.load_asset(SEQ+'/'+n)
  if not s:raise RuntimeError('Missing '+n)
  mn='AM_'+n[2:];path=OUT+'/'+mn
  if unreal.EditorAssetLibrary.does_asset_exist(path):unreal.EditorAssetLibrary.delete_asset(path)
  f=unreal.AnimMontageFactory();f.set_editor_property('target_skeleton',sk);f.set_editor_property('preview_skeletal_mesh',m);f.set_editor_property('source_animation',s)
  am=unreal.AssetToolsHelpers.get_asset_tools().create_asset(mn,OUT,unreal.AnimMontage,f)
  if not am:raise RuntimeError('Cannot create '+path)
  try:
   tr=am.get_editor_property('slot_anim_tracks')
   if tr:tr[0].set_editor_property('slot_name',unreal.Name('FullBodyLedgeTransfer'));am.set_editor_property('slot_anim_tracks',tr)
  except Exception as e:unreal.log_warning('[V200] set FullBodyLedgeTransfer manually on '+mn+': '+str(e))
  unreal.EditorAssetLibrary.save_loaded_asset(am)
 unreal.EditorAssetLibrary.save_directory(OUT,only_if_is_dirty=False,recursive=True)
 unreal.log('[IronOath V200 MONTAGE] DONE. Production transfers may use Motion Warping targets LedgeCornerEnd/LedgeTransferEnd.')
main()
