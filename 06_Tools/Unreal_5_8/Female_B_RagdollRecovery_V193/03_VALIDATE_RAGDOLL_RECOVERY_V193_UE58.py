# IronOath V193 - asset validation
import unreal
MESH='/Game/IronOath/Characters/Female/SKM_IronOath_Female_B'
ROOT='/Game/IronOath/Characters/Female/Animations/RagdollRecoveryV193'
SEQS=['A_FemaleB_GetUp_Back_V193','A_FemaleB_GetUp_Front_V193','A_FemaleB_GetUp_Left_V193','A_FemaleB_GetUp_Right_V193']

def main():
 mesh=unreal.load_asset(MESH)
 if not mesh: raise RuntimeError('Female B mesh missing')
 if not mesh.get_editor_property('physics_asset'): raise RuntimeError('Physics Asset missing')
 sk=mesh.get_editor_property('skeleton')
 errors=[]
 for n in SEQS:
  s=unreal.load_asset(ROOT+'/'+n)
  if not s:
   errors.append('missing sequence '+n); continue
  try:
   if s.get_editor_property('skeleton') != sk: errors.append('wrong skeleton '+n)
   if s.get_editor_property('loop'): errors.append('must not loop '+n)
  except Exception as e: errors.append('sequence inspect failed '+n+': '+str(e))
  m='AM_'+n[2:]
  if not unreal.load_asset(ROOT+'/Montages/'+m): errors.append('missing montage '+m)
 if errors:
  for e in errors: unreal.log_error('[IronOath V193 VALIDATE] '+e)
  raise RuntimeError('V193 validation failed: '+str(len(errors))+' issue(s)')
 unreal.log('[IronOath V193 VALIDATE] PASS: 4 get-up sequences + 4 montages + Physics Asset.')
 unreal.log('[IronOath V193 VALIDATE] Runtime test still required: knockdown -> settle -> snapshot -> capsule align -> get-up -> walking.')
main()
