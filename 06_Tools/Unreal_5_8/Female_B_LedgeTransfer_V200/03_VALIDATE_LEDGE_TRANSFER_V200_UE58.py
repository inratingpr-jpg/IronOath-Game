import unreal
BASE='/Game/IronOath/Characters/Female/Animations/LedgeTransferV200'
SEQ=['A_FemaleB_Ledge_CornerInnerL_V200','A_FemaleB_Ledge_CornerInnerR_V200','A_FemaleB_Ledge_CornerOuterL_V200','A_FemaleB_Ledge_CornerOuterR_V200','A_FemaleB_Ledge_TransferL_V200','A_FemaleB_Ledge_TransferR_V200','A_FemaleB_Ledge_TransferUp_V200','A_FemaleB_Ledge_TransferDown_V200','A_FemaleB_Ledge_TransferCatch_V200']
def main():
 miss=[]
 for n in SEQ:
  if not unreal.EditorAssetLibrary.does_asset_exist(BASE+'/'+n):miss.append(n)
  if not unreal.EditorAssetLibrary.does_asset_exist(BASE+'/Montages/AM_'+n[2:]):miss.append('Montage '+n)
 if miss:raise RuntimeError('V200 missing assets: '+', '.join(miss))
 unreal.log('[IronOath V200 VALIDATE] 9 sequences + 9 Montages found.')
 unreal.log('[IronOath V200 VALIDATE] PIE: 4 corner types; transfer L/R/up/down; blocked arc; target occupied; death/ragdoll interrupt; multiplayer.')
main()
