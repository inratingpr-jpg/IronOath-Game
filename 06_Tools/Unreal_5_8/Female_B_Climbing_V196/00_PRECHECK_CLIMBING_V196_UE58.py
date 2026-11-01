import unreal
MESH='/Game/IronOath/Characters/Female/SKM_IronOath_Female_B'
BONES=['root','pelvis','spine_01','spine_02','spine_03','upperarm_l','upperarm_r','lowerarm_l','lowerarm_r','hand_l','hand_r','thigh_l','thigh_r','calf_l','calf_r','foot_l','foot_r']
def main():
 m=unreal.load_asset(MESH)
 if not m: raise RuntimeError('Female B missing: '+MESH)
 sk=m.get_editor_property('skeleton'); missing=[]
 for b in BONES:
  # preview component check is the most version-stable route in editor python
  comp=unreal.SkeletalMeshComponent()
  try: comp.set_skinned_asset_and_update(m,True)
  except Exception: comp.set_editor_property('skeletal_mesh',m)
  if comp.get_bone_index(b)<0: missing.append(b)
 if missing: raise RuntimeError('Missing climb bones: '+', '.join(missing))
 unreal.log('[IronOath V196 PRECHECK] Female B skeleton OK. Required runtime components: IronOathClimbingComponent on Character; IronOathLadderComponent on ladder Actors.')
 unreal.log('[IronOath V196 PRECHECK] Optional production polish: enable Motion Warping plugin for root-motion top/bottom alignment.')
main()
