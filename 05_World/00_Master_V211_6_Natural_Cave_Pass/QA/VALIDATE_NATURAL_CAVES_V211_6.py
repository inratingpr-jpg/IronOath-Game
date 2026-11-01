import json,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
d=json.loads((root/'Blender_Prep'/'CAVE_ENTRANCES_V211_6.json').read_text(encoding='utf-8'))
errs=[]
if d.get('cave_count')!=5: errs.append('cave_count != 5')
if len({c['type'] for c in d['caves']})!=5: errs.append('cave types not unique')
for c in d['caves']:
    if not c.get('natural_cave') or c.get('resource_mine'): errs.append(c['id']+': cave/mine separation violation')
    if c.get('metal_ore_nodes'): errs.append(c['id']+': metal ore present')
    if c.get('mine_conversion_allowed'): errs.append(c['id']+': mine conversion allowed')
# Project canon: active world mining/cave data must not require rope mechanics.
scan_files=[
    root/'NATURAL_CAVE_RULES_V211_6.json',
    root/'CAVE_TYPE_PROFILES_V211_6.json',
    root/'Blender_Prep'/'CAVE_ENTRANCES_V211_6.json',
    root.parents[0]/'00_Master_V211_5_Mine_Resource_Pass'/'MINE_RESOURCE_RULES_V211_5.json',
]
for fp in scan_files:
    text=fp.read_text(encoding='utf-8').lower()
    forbidden_phrases=['\"rope\"', 'rope traversal route', 'rope failure', 'верёвочный спуск', 'веревочный спуск']
    if any(x in text for x in forbidden_phrases):
        errs.append(str(fp.name)+': rope mechanic reference remains')
print('PASS' if not errs else 'FAIL')
for e in errs: print(e)
sys.exit(1 if errs else 0)
