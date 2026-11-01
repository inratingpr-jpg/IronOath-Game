import unreal, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
checks=[
 ROOT/'02_Animation/00_Master/CHARACTER_ANIMATION_RUNTIME_V201_HISTORICAL.json',
 ROOT/'02_Animation/40_Historical_China_V201/HISTORICAL_SURVIVAL_POLICY_V201.json',
 Path(__file__).resolve().parent/'PluginSource/IronOathAnimationRuntime.uplugin'
]
missing=[str(p) for p in checks if not p.exists()]
if missing: raise RuntimeError('V201 missing: '+', '.join(missing))
reg=json.loads(checks[0].read_text(encoding='utf-8'))
text=json.dumps(reg,ensure_ascii=False).lower()
if 'ropelead' in text or 'slideunder' in text or 'dodgeforward' in text: raise RuntimeError('V201 registry still contains removed modern/rope actions')
unreal.log('IronOath V201 PRECHECK PASS: historical registry and plugin source present.')
