# IronOath v211 — UE5.8 selected Skeletal Mesh morph validator.
# In UE5: select imported Female B Skeletal Mesh in Content Browser, run this Python file.
import unreal
EXPECTED=87
sel=unreal.EditorUtilityLibrary.get_selected_assets()
meshes=[a for a in sel if isinstance(a, unreal.SkeletalMesh)]
if len(meshes)!=1:
    raise RuntimeError('Select exactly one Female B SkeletalMesh in Content Browser')
mesh=meshes[0]
# API availability differs by UE minor build; use editor property first, fallback to asset registry tags.
names=[]
try:
    morphs=mesh.get_editor_property('morph_targets')
    names=[m.get_name() for m in morphs]
except Exception:
    try:
        names=[m.get_name() for m in mesh.get_morph_targets()]
    except Exception as e:
        unreal.log_warning('Direct morph list API unavailable: %s' % e)
        names=[]
unreal.log('IronOath v211 selected mesh: %s' % mesh.get_path_name())
unreal.log('Morph target count: %d' % len(names))
if names:
    unreal.log('Morphs: '+', '.join(sorted(names)))
    if len(names)!=EXPECTED:
        raise RuntimeError('Expected %d morph targets, got %d' % (EXPECTED,len(names)))
    required=['Body_Fat','Breast_Size','Face_Width','Nose_Projection','Ears_Size','Corrective_Seated_Hip']
    missing=[n for n in required if n not in names]
    if missing: raise RuntimeError('Missing required morphs: '+', '.join(missing))
    unreal.log('IRONOATH V211 MORPH VALIDATION: PASS')
else:
    unreal.log_warning('Morph list could not be read through this UE Python build. Verify Skeletal Mesh > Morph Target Preview shows 87 entries.')
