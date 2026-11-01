import json,sys
from pathlib import Path
p=Path(__file__).resolve().parents[1]/'Blender_Prep'/'MINE_ENTRANCES_V211_5.json'
d=json.loads(p.read_text(encoding='utf-8'))
allowed={'jungle':{'copper','tin'},'ridge':{'iron'},'snow':{'silver'},'desert':{'gold'}}
errs=[]
for m in d['mines']:
    if m['ore'] not in allowed.get(m['biome'],set()): errs.append(m['id']+': biome/ore violation')
    if m.get('secondary_ores'): errs.append(m['id']+': mixed ore violation')
if len({m['ore'] for m in d['mines']})!=5: errs.append('missing canonical ore type')
print('PASS' if not errs else 'FAIL')
for e in errs: print(e)
sys.exit(1 if errs else 0)
