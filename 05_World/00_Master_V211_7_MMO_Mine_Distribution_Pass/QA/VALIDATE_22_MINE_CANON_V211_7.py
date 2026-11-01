import json,sys
from pathlib import Path
r=Path(__file__).resolve().parents[1]
d=json.loads((r/'Blender_Prep'/'MINE_ENTRANCES_V211_7.json').read_text(encoding='utf-8'))
expected={'copper':6,'tin':4,'iron':4,'silver':3,'lead':2,'gold':3}; errs=[]
for o,n in expected.items():
    if sum(m['ore']==o for m in d['mines'])!=n: errs.append(f'{o}: count')
for m in d['mines']:
    if m.get('secondary_ores'): errs.append(m['id']+': mixed ore')
    if m.get('surface_ore_nodes')!=0: errs.append(m['id']+': surface ore')
print('PASS' if not errs else 'FAIL'); [print(e) for e in errs]; sys.exit(1 if errs else 0)
