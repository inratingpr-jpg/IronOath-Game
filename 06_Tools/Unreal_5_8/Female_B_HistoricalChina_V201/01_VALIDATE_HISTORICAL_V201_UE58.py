import unreal, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
policy=json.loads((ROOT/'02_Animation/40_Historical_China_V201/HISTORICAL_SURVIVAL_POLICY_V201.json').read_text(encoding='utf-8'))
assert policy['rope_vine']['gameplay'] is False
assert policy['movement_rules']['modern_slide'] is False
assert policy['rock_climbing']['guaranteed_grab'] is False
assert policy['falls']['lethal_distance_cm'] <= 1800
unreal.log('IronOath V201 VALIDATE PASS (static policy). UE compile/PIE still required.')
