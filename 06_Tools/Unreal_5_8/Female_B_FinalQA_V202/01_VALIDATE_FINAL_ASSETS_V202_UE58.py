import unreal, json
from pathlib import Path

def find_root():
    p=Path(__file__).resolve()
    for parent in [p.parent]+list(p.parents):
        if (parent/'02_Animation').exists() and (parent/'00_Project').exists(): return parent
    raise RuntimeError('IronOath PART 3 root not found')
ROOT=find_root()
mesh='/Game/IronOath/Characters/Female/SKM_IronOath_Female_B'
checks={
 'FemaleB mesh':mesh,
 'ABP FemaleB':'/Game/IronOath/Characters/Female/Animations/ABP_FemaleB',
 'RealCore':'/Game/IronOath/Characters/Female/Animations/RealCore',
 'CombatToolsV189':'/Game/IronOath/Characters/Female/Animations/CombatToolsV189',
}
missing=[]
for label,path in checks.items():
    exists=unreal.EditorAssetLibrary.does_asset_exist(path) or unreal.EditorAssetLibrary.does_directory_exist(path)
    unreal.log(('PASS ' if exists else 'MISSING ') + label + ' -> ' + path)
    if not exists: missing.append(label)
reg=json.loads((ROOT/'02_Animation/00_Master/CHARACTER_ANIMATION_RUNTIME_V202_PRODUCTION.json').read_text(encoding='utf-8'))
blocked=[s for s in reg['states'] if s.get('productionV202',{}).get('status') in ('REPLACE','REMOVE')]
unreal.log('V202 production blockers by registry: '+str(len(blocked)))
unreal.log_warning('V202 visual QA remains REQUIRED. Missing key assets: '+(', '.join(missing) if missing else 'none in key-path precheck'))
unreal.log('Run PIE using FINAL_UE58_TEST_MATRIX_V202.csv before declaring PART 3 Production Final.')
