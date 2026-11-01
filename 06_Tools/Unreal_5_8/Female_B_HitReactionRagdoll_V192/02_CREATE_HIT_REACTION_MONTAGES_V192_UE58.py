import unreal
MESH='/Game/IronOath/Characters/Female/SKM_IronOath_Female_B'
SEQ='/Game/IronOath/Characters/Female/Animations/HitReactionsV192'
OUT=SEQ+'/Montages'
NAMES=['A_FemaleB_HitReact_Front_Light_V192','A_FemaleB_HitReact_Back_Light_V192','A_FemaleB_HitReact_Left_Light_V192','A_FemaleB_HitReact_Right_Light_V192','A_FemaleB_HitReact_Front_Heavy_V192','A_FemaleB_HitReact_Back_Heavy_V192','A_FemaleB_HitReact_Left_Heavy_V192','A_FemaleB_HitReact_Right_Heavy_V192','A_FemaleB_GuardBreak_V192','A_FemaleB_PoiseBreak_V192','A_FemaleB_ParriedStagger_V192','A_FemaleB_Death_Front_V192','A_FemaleB_Death_Back_V192','A_FemaleB_Death_Left_V192','A_FemaleB_Death_Right_V192']
def main():
 mesh=unreal.load_asset(MESH)
 if not mesh: raise RuntimeError('Female B missing')
 unreal.EditorAssetLibrary.make_directory(OUT); tools=unreal.AssetToolsHelpers.get_asset_tools(); sk=mesh.get_editor_property('skeleton')
 try:
  if hasattr(sk,'register_slot_node'): sk.register_slot_node(unreal.Name('FullBodyReaction'))
 except Exception as e:
  unreal.log_warning('[IronOath V192 MONTAGE] Could not auto-register FullBodyReaction slot: '+str(e))
 for n in NAMES:
  seq=unreal.load_asset(SEQ+'/'+n)
  if not seq: raise RuntimeError('Missing '+n)
  mname='AM_'+n[2:]; path=OUT+'/'+mname
  if unreal.EditorAssetLibrary.does_asset_exist(path): unreal.EditorAssetLibrary.delete_asset(path)
  fac=unreal.AnimMontageFactory(); fac.set_editor_property('target_skeleton',sk); fac.set_editor_property('preview_skeletal_mesh',mesh); fac.set_editor_property('source_animation',seq)
  m=tools.create_asset(mname,OUT,unreal.AnimMontage,fac)
  if not m: raise RuntimeError('Cannot create '+path)
  try:
   tracks=m.get_editor_property('slot_anim_tracks')
   if tracks:
    tracks[0].set_editor_property('slot_name',unreal.Name('FullBodyReaction'))
    m.set_editor_property('slot_anim_tracks',tracks)
  except Exception as e:
   unreal.log_warning('[IronOath V192 MONTAGE] Slot assignment fallback: set FullBodyReaction manually for '+mname+' ('+str(e)+')')
  unreal.EditorAssetLibrary.save_loaded_asset(m); unreal.log('[IronOath V192 MONTAGE] '+path)
 unreal.EditorAssetLibrary.save_directory(OUT,only_if_is_dirty=False,recursive=True)
 unreal.log('[IronOath V192 MONTAGE] DONE. Connect FullBodyReaction slot in ABP.')
main()
