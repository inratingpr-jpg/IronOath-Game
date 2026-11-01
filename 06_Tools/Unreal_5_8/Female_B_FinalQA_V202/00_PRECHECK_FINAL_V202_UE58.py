import unreal, json
from pathlib import Path

def find_root():
    p=Path(__file__).resolve()
    for parent in [p.parent]+list(p.parents):
        if (parent/'02_Animation').exists() and (parent/'00_Project').exists(): return parent
    raise RuntimeError('IronOath PART 3 root not found from '+str(p))
ROOT=find_root()
regp=ROOT/'02_Animation/00_Master/CHARACTER_ANIMATION_RUNTIME_V202_PRODUCTION.json'
qap=ROOT/'02_Animation/41_Final_Production_QA_V202/FINAL_BLOCKERS_V202.json'
plug=Path(__file__).resolve().parent/'PluginSource/IronOathAnimationRuntime.uplugin'
for p in (regp,qap,plug):
    if not p.exists(): raise RuntimeError('V202 missing: '+str(p))
reg=json.loads(regp.read_text(encoding='utf-8'))
counts=reg['productionPassV202']['statusCounts']
if reg.get('version')!='V202_FINAL_ANIMATION_QA': raise RuntimeError('Wrong active registry version')
if counts.get('REMOVE',0)<=0 or counts.get('REPLACE',0)<=0: raise RuntimeError('V202 blocker classification unexpectedly empty')
# Ensure known forbidden V201-removals are not production-enabled.
for st in reg['states']:
    nm=st.get('name','')
    if nm.startswith(('portcullis','drawbridge','stealthWallPress','nonlethalTakedown','surrenderHandsUp')):
        if st.get('productionV202',{}).get('productionEnabled',True):
            raise RuntimeError('Forbidden production state enabled: '+nm)
unreal.log('IronOath V202 PRECHECK PASS. Counts: '+str(counts))
