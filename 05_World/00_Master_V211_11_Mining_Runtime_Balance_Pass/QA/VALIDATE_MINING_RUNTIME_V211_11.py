import json, sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
rules=json.load(open(root/'MINING_RUNTIME_RULES_V211_11.json',encoding='utf-8'))
ores=json.load(open(root/'ORE_MINING_BALANCE_V211_11.json',encoding='utf-8'))['ores']
tools=json.load(open(root/'TOOL_MINING_PROFILES_V211_11.json',encoding='utf-8'))['tools']
mines=json.load(open(root/'MINE_RUNTIME_RESERVES_V211_11.json',encoding='utf-8'))['mines']
errors=[]
if len(mines)!=22: errors.append('mine_count')
if sum(m['max_simultaneous_active_workfaces'] for m in mines)!=101: errors.append('active_workfaces')
if any(m['surface_ore_nodes']!=0 for m in mines): errors.append('surface_nodes')
if any(m['secondary_ores'] for m in mines): errors.append('secondary_ores')
if any(m['rope_required'] or m['vertical_drop_required'] for m in mines): errors.append('rope_or_vertical')
if set(ores)!={'copper','tin','iron','lead','silver','gold'}: errors.append('ore_set')
if ores['copper']['required_tool_tier']!=0 or ores['tin']['required_tool_tier']!=0: errors.append('starter_deadlock')
if ores['iron']['required_tool_tier']>1: errors.append('iron_progression_deadlock')
if ores['silver']['required_tool_tier']!=2 or ores['gold']['required_tool_tier']!=2: errors.append('precious_gate')
print('PASS' if not errors else 'FAIL: '+','.join(errors))
sys.exit(0 if not errors else 1)
