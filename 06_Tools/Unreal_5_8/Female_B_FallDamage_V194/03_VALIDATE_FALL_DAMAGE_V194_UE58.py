# IronOath V194 - fall assets validation
import unreal
MESH='/Game/IronOath/Characters/Female/SKM_IronOath_Female_B'
ROOT='/Game/IronOath/Characters/Female/Animations/FallImpactV194'
SEQS=['A_FemaleB_LandingHard_V194','A_FemaleB_LandingRoll_Fwd_V194']

def main():
 mesh=unreal.load_asset(MESH)
 if not mesh: raise RuntimeError('Female B mesh missing')
 if not mesh.get_editor_property('physics_asset'): raise RuntimeError('Physics Asset missing: knockdown/lethal fall requires V193 ragdoll')
 sk=mesh.get_editor_property('skeleton'); errors=[]
 for n in SEQS:
  s=unreal.load_asset(ROOT+'/'+n)
  if not s: errors.append('missing sequence '+n); continue
  try:
   if s.get_editor_property('skeleton') != sk: errors.append('wrong skeleton '+n)
   if s.get_editor_property('loop'): errors.append('must not loop '+n)
  except Exception as e: errors.append('inspect failed '+n+': '+str(e))
  m='AM_'+n[2:]
  if not unreal.load_asset(ROOT+'/Montages/'+m): errors.append('missing montage '+m)
 if errors:
  for e in errors: unreal.log_error('[IronOath V194 VALIDATE] '+e)
  raise RuntimeError('V194 validation failed: '+str(len(errors))+' issue(s)')
 unreal.log('[IronOath V194 VALIDATE] PASS: 2 landing sequences + 2 montages + Physics Asset.')
 unreal.log('[IronOath V194 VALIDATE] PIE still required: Safe -> Hard -> Roll -> Knockdown -> Lethal; lethal must never recover.')
main()
