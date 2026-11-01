import unreal
MESH='/Game/IronOath/Characters/Female/SKM_IronOath_Female_B'
NEEDED=['root','pelvis','spine_01','spine_02','spine_03','neck_01','head','upperarm_l','upperarm_r','lowerarm_l','lowerarm_r','hand_l','hand_r','thigh_l','thigh_r','calf_l','calf_r','foot_l','foot_r']
def main():
 mesh=unreal.load_asset(MESH)
 if not mesh: raise RuntimeError('Female B missing: '+MESH)
 comp=unreal.SkeletalMeshComponent()
 try: comp.set_skinned_asset_and_update(mesh,True)
 except Exception:
  try: comp.set_skeletal_mesh(mesh)
  except Exception: comp.set_editor_property('skeletal_mesh',mesh)
 missing=[b for b in NEEDED if comp.get_bone_index(b)<0]
 if missing: raise RuntimeError('Missing bones: '+', '.join(missing))
 unreal.log('[IronOath V195 PRECHECK] Female B OK; '+str(len(NEEDED))+' required bones present.')
 unreal.log('[IronOath V195 PRECHECK] Runtime expects CharacterMovement MOVE_Swimming. For PhysicsVolume set Water Volume=true.')
 unreal.log('[IronOath V195 PRECHECK] WaterBody/waves: call UIronOathSwimmingComponent.SetExternalWaterSurface().')
main()
