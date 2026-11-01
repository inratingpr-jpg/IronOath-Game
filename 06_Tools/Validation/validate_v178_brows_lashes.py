from pathlib import Path
import json,sys
from PIL import Image
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
D=ROOT/'01_Character/16_Brows_Lashes_V178'
r=json.loads((D/'FEMALE_BROWS_LASHES_RUNTIME_AUDIT_V178.json').read_text(encoding='utf-8'))
b=np.array(Image.open(D/'T_Female_BrowMask_V178_4096.png'))>127
l=np.array(Image.open(D/'T_Female_LashMask_V178_4096.png'))>127
errs=[]
if r['stats']['vertices']!=38012:errs.append('vertex count')
if b.sum()<5000:errs.append('brow too small')
if l.sum()<500:errs.append('lash too small')
if (b&l).sum()!=0:errs.append('mask overlap')
if not .45<=r['stats']['browLRRatio']<=1.55:errs.append('brow LR imbalance')
if not .45<=r['stats']['lashLRRatio']<=1.55:errs.append('lash LR imbalance')
ue=(ROOT/'06_Tools/Unreal_5_8/Female_B_Brows_Lashes_V178/01_CREATE_BIND_FEMALE_BROWS_LASHES_V178_UE58.py').read_text(encoding='utf-8')
for k in ['T_BrowMask','T_LashMask','Brow_Color','Brow_Opacity','Brow_Roughness','Lash_Color','Lash_Opacity','Lash_Roughness']:
    if k not in ue:errs.append('missing '+k)
print('v178 BROWS/LASHES QA', 'PASS' if not errs else 'FAIL')
for e in errs:print('-',e)
sys.exit(1 if errs else 0)
