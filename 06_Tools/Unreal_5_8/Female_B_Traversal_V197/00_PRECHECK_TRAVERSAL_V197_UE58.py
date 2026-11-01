# IronOath V197 traversal precheck for UE5.8
import unreal
MESH='/Game/IronOath/Characters/Female/SKM_IronOath_Female_B'
def main():
 m=unreal.load_asset(MESH)
 if not m: raise RuntimeError('Female B mesh missing: '+MESH)
 sk=m.get_editor_property('skeleton')
 if not sk: raise RuntimeError('Female B skeleton missing')
 bones=['root','pelvis','spine_01','spine_02','spine_03','upperarm_l','upperarm_r','lowerarm_l','lowerarm_r','hand_l','hand_r','thigh_l','thigh_r','calf_l','calf_r','foot_l','foot_r']
 comp=unreal.SkeletalMeshComponent()
 try: comp.set_skinned_asset_and_update(m,True)
 except Exception: comp.set_editor_property('skeletal_mesh',m)
 missing=[b for b in bones if comp.get_bone_index(b)<0]
 if missing: raise RuntimeError('Missing traversal scaffold bones: '+', '.join(missing))
 unreal.log('[IronOath V197 PRECHECK] PASS. Enable Motion Warping only when production root-motion traversal is wired; V197 has no hard dependency.')
main()
