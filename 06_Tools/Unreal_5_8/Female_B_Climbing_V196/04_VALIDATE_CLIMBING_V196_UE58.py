import unreal
ROOT='/Game/IronOath/Characters/Female/Animations/ClimbingV196'
ASSETS=['A_FemaleB_Ladder_Idle_V196','A_FemaleB_Ladder_ClimbUp_V196','A_FemaleB_Ladder_ClimbDown_V196','A_FemaleB_Ladder_EnterBottom_V196','A_FemaleB_Ladder_ExitBottom_V196','A_FemaleB_Ladder_EnterTop_V196','A_FemaleB_Ladder_ExitTop_V196','BS_FemaleB_Ladder_V196']
M=['AM_FemaleB_Ladder_EnterBottom_V196','AM_FemaleB_Ladder_ExitBottom_V196','AM_FemaleB_Ladder_EnterTop_V196','AM_FemaleB_Ladder_ExitTop_V196']
def main():
 missing=[ROOT+'/'+n for n in ASSETS if not unreal.EditorAssetLibrary.does_asset_exist(ROOT+'/'+n)]
 missing += [ROOT+'/Montages/'+n for n in M if not unreal.EditorAssetLibrary.does_asset_exist(ROOT+'/Montages/'+n)]
 if missing: raise RuntimeError('V196 missing assets:\n'+'\n'.join(missing))
 unreal.log('[IronOath V196 VALIDATE] PASS: 7 sequences + 1 BlendSpace + 4 Montages. Runtime compile/PIE ladder actor tests remain required.')
main()
