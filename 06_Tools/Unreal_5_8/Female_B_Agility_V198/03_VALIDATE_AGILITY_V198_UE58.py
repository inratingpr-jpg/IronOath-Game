import unreal
SEQ='/Game/IronOath/Characters/Female/Animations/AgilityV198'
REQUIRED=['A_FemaleB_Agility_SprintVault_V198','A_FemaleB_Agility_Slide_V198','A_FemaleB_Agility_DiveRoll_V198']
def main():
 missing=[]
 for n in REQUIRED:
  if not unreal.EditorAssetLibrary.does_asset_exist(SEQ+'/'+n): missing.append(SEQ+'/'+n)
  if not unreal.EditorAssetLibrary.does_asset_exist(SEQ+'/Montages/AM_'+n[2:]): missing.append(SEQ+'/Montages/AM_'+n[2:])
 if missing: raise RuntimeError('V198 missing assets: '+', '.join(missing))
 unreal.log('[IronOath V198 VALIDATE] 3 sequences + 3 montages found.')
 unreal.log('[IronOath V198 VALIDATE] PIE checks: sprint-vault <=110cm at >=480cm/s; slide ground-only; dive-roll ground-only; death/ragdoll cancels actions.')
main()
