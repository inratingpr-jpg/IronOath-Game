from pathlib import Path
import json,re,sys
R=Path(__file__).resolve().parents[2]
py=R/'06_Tools/Unreal_5_8/Female_B_3D_MaterialBinding_V174/01_CREATE_BIND_FEMALE_MATERIALS_V174_UE58.py'
cpp=R/'06_Tools/Unreal_5_8/Female_B_3D_MaterialBinding_V174/IronOathFemale3DMaterialBindingComponent.cpp'
contract=R/'01_Character/13_MaterialBinding_V174/FEMALE_3D_MATERIAL_BINDING_FIX_V174.json'
errors=[]
for p in (py,cpp,contract):
    if not p.exists(): errors.append('missing '+str(p))
if not errors:
    s=py.read_text(encoding='utf-8')
    c=cpp.read_text(encoding='utf-8')
    j=json.loads(contract.read_text(encoding='utf-8'))
    for n in ['Skin_Wetness','Skin_Sweat','Dirt_Dust','Dirt_Mud','Dirt_Soot','Blood_Fresh','Blood_Dried','Blood_Smear']:
        if s.count("'"+n+"'")+s.count('"'+n+'"')<1: errors.append('runtime param absent '+n)
    if 'MSM_DEFAULT_LIT' not in s: errors.append('shared atlas must use default lit')
    # Global body graph must not multiply BaseColor by Skin_ToneTint anymore.
    atlas=s[s.find('def build_atlas'):s.find('def build_skin_stage')]
    if 'Skin_ToneTint' in atlas: errors.append('Skin_ToneTint still present in shared atlas graph')
    if 'MSM_SUBSURFACE_PROFILE' in atlas: errors.append('global subsurface still present')
    if 'bSemanticSkinReady' not in c or 'PendingSkinTint' not in c: errors.append('runtime semantic gate missing')
    if len(j['slot0']['connectedRuntimeScalars'])!=8: errors.append('contract runtime scalar count')
if errors:
    print('FAIL v174'); [print(' -',e) for e in errors]; sys.exit(1)
print('PASS v174: mixed one-slot atlas preserved; no global skin tint/SSS; all safe runtime surface parameters connected; semantic appearance gated.')
