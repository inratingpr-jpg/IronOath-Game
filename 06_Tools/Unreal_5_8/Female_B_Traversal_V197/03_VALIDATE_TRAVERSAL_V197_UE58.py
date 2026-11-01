import unreal
ROOT='/Game/IronOath/Characters/Female/Animations/TraversalV197'
SEQ=['A_FemaleB_Traversal_LowVault_V197','A_FemaleB_Traversal_HighVault_V197','A_FemaleB_Traversal_MantleLow_V197','A_FemaleB_Traversal_MantleHigh_V197','A_FemaleB_Traversal_ClimbOver_V197']
def main():
 missing=[ROOT+'/'+n for n in SEQ if not unreal.EditorAssetLibrary.does_asset_exist(ROOT+'/'+n)]
 missing += [ROOT+'/Montages/AM_'+n[2:] for n in SEQ if not unreal.EditorAssetLibrary.does_asset_exist(ROOT+'/Montages/AM_'+n[2:])]
 if missing: raise RuntimeError('V197 missing assets:\n'+'\n'.join(missing))
 unreal.log('[IronOath V197 VALIDATE] PASS: 5 sequences + 5 Montages. Compile runtime and PIE-test obstacle detection, capsule clearance, replication and Motion Warping integration.')
main()
