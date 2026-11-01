# IronOath V194 - UE5.8 fall system precheck
import unreal
MESH='/Game/IronOath/Characters/Female/SKM_IronOath_Female_B'
OUT='/Game/IronOath/Characters/Female/Animations/FallImpactV194'
REQUIRED=['root','pelvis','spine_01','spine_02','spine_03','thigh_l','thigh_r','calf_l','calf_r','foot_l','foot_r']

def main():
 unreal.log('[IronOath V194 PRECHECK] Engine: '+unreal.SystemLibrary.get_engine_version())
 mesh=unreal.load_asset(MESH)
 if not mesh: raise RuntimeError('Female B mesh missing: '+MESH)
 if not mesh.get_editor_property('skeleton'): raise RuntimeError('Female B skeleton missing')
 if not mesh.get_editor_property('physics_asset'): raise RuntimeError('Physics Asset missing: lethal fall / knockdown uses V193 ragdoll')
 comp=unreal.SkeletalMeshComponent()
 try: comp.set_skinned_asset_and_update(mesh,True)
 except Exception:
  try: comp.set_skeletal_mesh(mesh)
  except Exception: comp.set_editor_property('skeletal_mesh',mesh)
 missing=[b for b in REQUIRED if comp.get_bone_index(b)<0]
 if missing: raise RuntimeError('V194 required bones missing: '+', '.join(missing))
 unreal.EditorAssetLibrary.make_directory(OUT)
 unreal.log('[IronOath V194 PRECHECK] PASS. Next: 01_BUILD_FALL_IMPACT_ANIMS_V194_UE58.py')
main()
