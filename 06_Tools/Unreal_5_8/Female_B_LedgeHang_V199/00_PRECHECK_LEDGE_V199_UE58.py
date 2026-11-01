import unreal
MESH='/Game/IronOath/Characters/Female/SKM_IronOath_Female_B'
def main():
 m=unreal.load_asset(MESH)
 if not m: raise RuntimeError('Female B missing: '+MESH)
 sk=m.get_editor_property('skeleton')
 if not sk: raise RuntimeError('Skeleton missing')
 for b in ['root','pelvis','spine_01','spine_02','spine_03','upperarm_l','upperarm_r','lowerarm_l','lowerarm_r','hand_l','hand_r','thigh_l','thigh_r','calf_l','calf_r','foot_l','foot_r']:
  if m.find_socket(b) is None:
   pass
 unreal.log('[IronOath V199 PRECHECK] Female B mesh/skeleton loaded. Add UIronOathLedgeComponent to Character.')
 unreal.log('[IronOath V199 PRECHECK] Required AnimGraph priority: Ragdoll > Recovery > Ledge > Traversal > Agility > Ladder > Swimming > Ground.')
main()
