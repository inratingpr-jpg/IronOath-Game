# IronOath V194 - create landing montages in FullBodyLanding slot
import unreal
MESH='/Game/IronOath/Characters/Female/SKM_IronOath_Female_B'
SEQ='/Game/IronOath/Characters/Female/Animations/FallImpactV194'
OUT=SEQ+'/Montages'
NAMES=['A_FemaleB_LandingHard_V194','A_FemaleB_LandingRoll_Fwd_V194']
SLOT='FullBodyLanding'

def main():
 mesh=unreal.load_asset(MESH)
 if not mesh: raise RuntimeError('Female B missing')
 unreal.EditorAssetLibrary.make_directory(OUT); tools=unreal.AssetToolsHelpers.get_asset_tools(); sk=mesh.get_editor_property('skeleton')
 try:
  if hasattr(sk,'register_slot_node'): sk.register_slot_node(unreal.Name(SLOT))
 except Exception as e: unreal.log_warning('[IronOath V194 MONTAGE] Could not auto-register '+SLOT+': '+str(e))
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
    tracks[0].set_editor_property('slot_name',unreal.Name(SLOT)); m.set_editor_property('slot_anim_tracks',tracks)
  except Exception as e: unreal.log_warning('[IronOath V194 MONTAGE] Set FullBodyLanding manually for '+mname+' ('+str(e)+')')
  unreal.EditorAssetLibrary.save_loaded_asset(m); unreal.log('[IronOath V194 MONTAGE] '+path)
 unreal.EditorAssetLibrary.save_directory(OUT,only_if_is_dirty=False,recursive=True)
 unreal.log('[IronOath V194 MONTAGE] DONE. Add FullBodyLanding Slot to ABP, then run 03_VALIDATE.')
main()
