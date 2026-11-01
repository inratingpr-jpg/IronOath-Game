# IronOath V193 - UE5.8 ragdoll recovery precheck
import unreal

MESH='/Game/IronOath/Characters/Female/SKM_IronOath_Female_B'
REQUIRED_BONES=['pelvis','spine_03','clavicle_l','clavicle_r']
GETUP_OUT='/Game/IronOath/Characters/Female/Animations/RagdollRecoveryV193'

def main():
    unreal.log('[IronOath V193 PRECHECK] Engine: '+unreal.SystemLibrary.get_engine_version())
    mesh=unreal.load_asset(MESH)
    if not mesh:
        raise RuntimeError('Female B mesh missing: '+MESH)
    sk=mesh.get_editor_property('skeleton')
    if not sk:
        raise RuntimeError('Female B skeleton missing')
    pa=mesh.get_editor_property('physics_asset')
    if not pa:
        raise RuntimeError('Physics Asset missing. Knockdown/ragdoll recovery requires a valid Physics Asset.')
    comp=unreal.SkeletalMeshComponent()
    try: comp.set_skinned_asset_and_update(mesh,True)
    except Exception:
        try: comp.set_skeletal_mesh(mesh)
        except Exception: comp.set_editor_property('skeletal_mesh',mesh)
    missing=[b for b in REQUIRED_BONES if comp.get_bone_index(b)<0]
    if missing:
        raise RuntimeError('Recovery orientation bones missing: '+', '.join(missing))
    unreal.EditorAssetLibrary.make_directory(GETUP_OUT)
    unreal.log('[IronOath V193 PRECHECK] PASS: mesh, skeleton, Physics Asset and recovery bones are present.')
    unreal.log('[IronOath V193 PRECHECK] Next: 01_BUILD_GETUP_ANIMS_V193_UE58.py')
main()
