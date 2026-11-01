# IronOath v176 - UE5.8 corrective morph validator.
import unreal
CORRECTIVES=['Corrective_Shoulder_Raise_L', 'Corrective_Shoulder_Raise_R', 'Corrective_Elbow_Flex_L', 'Corrective_Elbow_Flex_R', 'Corrective_Knee_Flex_L', 'Corrective_Knee_Flex_R', 'Corrective_Squat_Pelvis', 'Corrective_Lunge_Hip_L', 'Corrective_Lunge_Hip_R', 'Corrective_Torso_Twist_L', 'Corrective_Torso_Twist_R', 'Corrective_Torso_Bend_Fwd', 'Corrective_Seated_Hip']
EXPECTED_BASE=74

def log(s): unreal.log('[IronOath v176] '+s)
# User can select the imported Female B SkeletalMesh in Content Browser before running.
assets=unreal.EditorUtilityLibrary.get_selected_assets()
meshes=[a for a in assets if isinstance(a,unreal.SkeletalMesh)]
if not meshes:
    raise RuntimeError('Select the imported Female B v08 SkeletalMesh in Content Browser and run again.')
mesh=meshes[0]
# UE Python exposure of morph target names differs by minor version; try common routes.
names=[]
try:
    names=[str(x) for x in mesh.get_all_morph_target_names()]
except Exception:
    try:
        names=[str(x.get_name()) for x in mesh.get_editor_property('morph_targets')]
    except Exception as e:
        raise RuntimeError('Could not enumerate morph targets in this UE build: '+str(e))
missing=[n for n in CORRECTIVES if n not in names]
corrective_found=sum(1 for n in CORRECTIVES if n in names)
base_found=sum(1 for n in names if not n.startswith('Corrective_'))
log(f'Asset={mesh.get_path_name()} totalMorphs={len(names)} baseLike={base_found} correctives={corrective_found}/13')
if missing: raise RuntimeError('Missing corrective morphs: '+', '.join(missing))
if base_found < EXPECTED_BASE: raise RuntimeError(f'Expected at least {EXPECTED_BASE} base morphs, found {base_found}')
log('PASS: PASS: 74 base morphs + all 13 v176 corrective names are present. Run stress-pose visual QA before production lock.')
