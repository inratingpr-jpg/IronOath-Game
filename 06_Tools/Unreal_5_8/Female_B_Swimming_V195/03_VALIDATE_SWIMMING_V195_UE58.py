import unreal
BASE='/Game/IronOath/Characters/Female/Animations/SwimmingV195'
SEQS=['SurfaceIdle','SurfaceFwd','SurfaceBack','SurfaceLeft','SurfaceRight','UnderwaterIdle','UnderwaterFwd','UnderwaterBack','UnderwaterLeft','UnderwaterRight','Ascend','Descend','DiveEnter','SurfaceExit']
def main():
 missing=[]
 for x in SEQS:
  p=BASE+'/A_FemaleB_Swim_'+x+'_V195'
  if not unreal.EditorAssetLibrary.does_asset_exist(p): missing.append(p)
 for x in ['BS_FemaleB_Swim_Surface_V195','BS_FemaleB_Swim_Underwater_V195']:
  p=BASE+'/'+x
  if not unreal.EditorAssetLibrary.does_asset_exist(p): missing.append(p)
 if missing: raise RuntimeError('V195 missing assets:\n'+'\n'.join(missing))
 unreal.log('[IronOath V195 VALIDATE] PASS: 14 sequences + 2 Blend Spaces present.')
 unreal.log('[IronOath V195 VALIDATE] Runtime compile/PIE still required. Add UIronOathSwimmingComponent to the Character and build SwimmingSM.')
main()
