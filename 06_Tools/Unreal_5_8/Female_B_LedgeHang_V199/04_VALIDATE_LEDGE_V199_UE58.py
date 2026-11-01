import unreal
BASE='/Game/IronOath/Characters/Female/Animations/LedgeV199'
SEQ=['A_FemaleB_Ledge_Grab_V199','A_FemaleB_Ledge_HangIdle_V199','A_FemaleB_Ledge_ShimmyL_V199','A_FemaleB_Ledge_ShimmyR_V199','A_FemaleB_Ledge_ClimbUp_V199','A_FemaleB_Ledge_Drop_V199']
def main():
 miss=[]
 for n in SEQ:
  if not unreal.EditorAssetLibrary.does_asset_exist(BASE+'/'+n):miss.append(n)
 for n in ['A_FemaleB_Ledge_Grab_V199','A_FemaleB_Ledge_ClimbUp_V199','A_FemaleB_Ledge_Drop_V199']:
  if not unreal.EditorAssetLibrary.does_asset_exist(BASE+'/Montages/AM_'+n[2:]):miss.append('Montage '+n)
 if not unreal.EditorAssetLibrary.does_asset_exist(BASE+'/BS_FemaleB_LedgeShimmy_V199'):miss.append('BlendSpace')
 if miss:raise RuntimeError('V199 missing assets: '+', '.join(miss))
 unreal.log('[IronOath V199 VALIDATE] 6 sequences + 1 BlendSpace + 3 Montages found.')
 unreal.log('[IronOath V199 VALIDATE] PIE: grab valid ledge; shimmy both sides; edge-stop; blocked climb; climb-up; drop; death/ragdoll override; multiplayer.')
main()
