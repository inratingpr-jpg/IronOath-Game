from pathlib import Path
import json,sys,numpy as np
from PIL import Image
root=Path(__file__).resolve().parents[2]
mdir=root/'01_Character/14_SemanticMasks_V175'
a=np.array(Image.open(mdir/'T_Female_SemanticA_SkinHairLipsEyes_4096.png').convert('RGBA'))
b=np.array(Image.open(mdir/'T_Female_SemanticB_ClothFaceHeadCoverage_4096.png').convert('RGBA'))
assert a.shape==(4096,4096,4) and b.shape==(4096,4096,4)
ch=[a[...,0]>127,a[...,1]>127,a[...,2]>127,a[...,3]>127,b[...,0]>127]
maxov=np.stack(ch).sum(0).max();assert maxov<=1,maxov
pct=[x.mean()*100 for x in ch]
assert 35<pct[0]<85,pct
assert .5<pct[1]<15,pct
assert .005<pct[2]<2,pct
assert .001<pct[3]<1,pct
assert 1<pct[4]<35,pct
r=json.loads((mdir/'FEMALE_SEMANTIC_UV_MASK_AUDIT_V175.json').read_text(encoding='utf-8'))
assert r['runtimeReadiness']=={'Skin':True,'Hair':True,'Lips':True,'Clothing':True,'Eyes':False}
ue=(root/'06_Tools/Unreal_5_8/Female_B_SemanticMasks_V175/01_CREATE_BIND_SEMANTIC_MATERIAL_V175_UE58.py').read_text(encoding='utf-8')
for s in ['T_SemanticA','T_SemanticB','Skin_ToneTint','Hair_Color','Lip_Color','Clothing_Tint','SemanticEyeEnable'] : assert s in ue,s
print('V175 SEMANTIC MASK QA PASS', [round(x,4) for x in pct], 'maxOverlap',maxov)
