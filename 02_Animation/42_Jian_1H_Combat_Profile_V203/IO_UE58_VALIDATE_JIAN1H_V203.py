# IronOath V203 Jian 1H profile validation helper for UE5.8
# Run inside Unreal Editor Python after the animation clips are imported.
import unreal, json, os

ROOT = '/Game/IronOath'
EXPECTED = [
 'A_Female_Jian1H_Idle','A_Female_Jian1H_Light_01_Diag_RL','A_Female_Jian1H_Light_02_Diag_LR',
 'A_Female_Jian1H_Light_03_Thrust','A_Female_Jian1H_Heavy_StepCut','A_Female_Jian1H_Lunge_Thrust',
 'A_Female_Jian1H_Counter_Thrust','A_Female_Jian1H_Stance_Alert','A_Female_Jian1H_Stance_Guarded',
 'A_Female_Jian1H_Move_F','A_Female_Jian1H_Move_B','A_Female_Jian1H_Move_L','A_Female_Jian1H_Move_R',
 'A_Female_Jian1H_Anticipation','A_Female_Jian1H_Recovery','A_Female_Jian1H_Turn_L','A_Female_Jian1H_Turn_R','A_Female_Jian1H_Recoil'
]

def find_by_name(name):
    assets = unreal.EditorAssetLibrary.list_assets(ROOT, recursive=True, include_folder=False)
    return [p for p in assets if p.rsplit('/',1)[-1].split('.')[0] == name]

missing=[]
for name in EXPECTED:
    hits=find_by_name(name)
    if not hits:
        missing.append(name)
        unreal.log_warning('[IronOath Jian V203] MISSING: '+name)
    else:
        unreal.log('[IronOath Jian V203] FOUND: '+hits[0])

if missing:
    unreal.log_warning('[IronOath Jian V203] Profile remains asset-blocked: %d missing clips' % len(missing))
else:
    unreal.log('[IronOath Jian V203] All expected animation clips found. Proceed to montage/notifies/PIE visual QA.')
