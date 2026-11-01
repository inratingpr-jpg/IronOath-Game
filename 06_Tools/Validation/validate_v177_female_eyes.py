from pathlib import Path
import json,sys,numpy as np
from PIL import Image
root=Path(__file__).resolve().parents[2];d=root/'01_Character/15_Eyes_V177'
ir=np.array(Image.open(d/'T_Female_Eye_IrisMask_V177_4096.png').convert('L'))>127
sf=np.array(Image.open(d/'T_Female_Eye_SurfaceMask_V177_4096.png').convert('L'))>127
li=np.array(Image.open(d/'T_Female_Eye_Left_Iris_QA_4096.png').convert('L'))>127
ri=np.array(Image.open(d/'T_Female_Eye_Right_Iris_QA_4096.png').convert('L'))>127
assert ir.shape==(4096,4096) and sf.shape==ir.shape
assert ir.sum()>300 and ir.sum()<30000,ir.sum()
assert sf.sum()>ir.sum() and sf.sum()<120000,sf.sum()
assert np.all(~ir | sf)
ratio=li.sum()/max(1,ri.sum());assert .20<ratio<5.0,ratio
r=json.loads((d/'FEMALE_EYE_RUNTIME_AUDIT_V177.json').read_text(encoding='utf-8'))
assert r['runtimeReadiness']['EyeIrisColor'] and r['runtimeReadiness']['EyeSurfaceWetness']
ue=(root/'06_Tools/Unreal_5_8/Female_B_Eyes_V177/01_CREATE_BIND_FEMALE_EYES_V177_UE58.py').read_text(encoding='utf-8')
for s in ['T_EyeIrisMask','T_EyeSurfaceMask','Eye_IrisColor','Eye_TintStrength','Eye_Wetness','Eye_Roughness','Eye_CorneaSpecular','SemanticEyeMaskReady'] : assert s in ue,s
assert "SemanticEyeMaskReady',1." in ue or 'SemanticEyeMaskReady\",1.' in ue
print('V177 EYE QA PASS','iris',int(ir.sum()),'surface',int(sf.sum()),'LR',round(ratio,3))
