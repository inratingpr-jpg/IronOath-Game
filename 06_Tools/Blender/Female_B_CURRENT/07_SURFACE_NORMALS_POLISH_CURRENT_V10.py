# IronOath v185 - Female B v10 Surface & Normals Polish for Blender 5.x
# Run INSIDE Blender on the already corrected neutral Female B scene (v09 state).
# SAFE POLICY: no subdivision, no merge-by-distance, no remesh, no topology edits.
import bpy, math, json
from pathlib import Path
from collections import defaultdict

EXPECTED_VERTS = 38012
EXPECTED_KEYS_TOTAL = 88   # Basis + 74 base + 13 corrective
SHARP_ANGLE_DEG = 55.0
EPS = 1e-6

# --- Locate production mesh ---
meshes = [o for o in bpy.context.scene.objects
          if o.type == 'MESH' and o.data.shape_keys and 'Basis' in o.data.shape_keys.key_blocks]
if not meshes:
    raise RuntimeError('No Female B mesh with Basis/Shape Keys found in current scene')
obj = max(meshes, key=lambda o: len(o.data.shape_keys.key_blocks))
mesh = obj.data
keys = mesh.shape_keys.key_blocks

# --- Hard gates before touching shading ---
if len(mesh.vertices) != EXPECTED_VERTS:
    raise RuntimeError(f'VERTEX COUNT GATE FAILED: expected {EXPECTED_VERTS}, got {len(mesh.vertices)}')
if len(keys) != EXPECTED_KEYS_TOTAL:
    raise RuntimeError(f'SHAPE KEY GATE FAILED: expected {EXPECTED_KEYS_TOTAL}, got {len(keys)}')

verts_before = len(mesh.vertices)
edges_before = len(mesh.edges)
polys_before = len(mesh.polygons)
key_names_before = [k.name for k in keys]

# Neutral defaults are mandatory.
for k in keys:
    if k.name != 'Basis':
        k.value = 0.0
non_neutral = [(k.name, float(k.value)) for k in keys if k.name != 'Basis' and abs(k.value) > EPS]
if non_neutral:
    raise RuntimeError('Neutral morph reset failed: ' + str(non_neutral[:10]))

# --- Diagnostics: manifold/open edges (read-only) ---
edge_faces = defaultdict(list)
for p in mesh.polygons:
    for ei in p.edge_keys:
        edge_faces[tuple(sorted(ei))].append(p.index)
boundary_edges = sum(1 for faces in edge_faces.values() if len(faces) == 1)
nonmanifold_edges = sum(1 for faces in edge_faces.values() if len(faces) > 2)

# --- Safe shading polish ---
# 1) Smooth every polygon. This changes shading only, not vertex positions/topology.
for p in mesh.polygons:
    p.use_smooth = True

# 2) Preserve hard silhouette/garment/hair seams by marking edges sharp when
#    adjacent face normals diverge more than SHARP_ANGLE_DEG.
#    Boundary and non-manifold edges are also kept sharp.
mesh.update()
cos_threshold = math.cos(math.radians(SHARP_ANGLE_DEG))
sharp_count = 0
for e in mesh.edges:
    key = tuple(sorted((e.vertices[0], e.vertices[1])))
    faces = edge_faces.get(key, [])
    sharp = False
    if len(faces) != 2:
        sharp = True
    else:
        n1 = mesh.polygons[faces[0]].normal.normalized()
        n2 = mesh.polygons[faces[1]].normal.normalized()
        if n1.dot(n2) < cos_threshold:
            sharp = True
    e.use_edge_sharp = sharp
    sharp_count += int(sharp)

mesh.update()

# --- Post-gates: topology and Shape Key identity must be untouched ---
if len(mesh.vertices) != verts_before or len(mesh.edges) != edges_before or len(mesh.polygons) != polys_before:
    raise RuntimeError('TOPOLOGY CHANGED during surface polish - aborting export')
if [k.name for k in keys] != key_names_before:
    raise RuntimeError('Shape Key list changed during surface polish - aborting export')

# Object transform diagnostics only; do NOT Apply Transform because that can change rig/export semantics.
scale = tuple(float(x) for x in obj.scale)
negative_scale = (scale[0] * scale[1] * scale[2]) < 0.0

# --- Output folder ---
# Prefer currently saved .blend folder, otherwise create a clear Desktop output folder.
if bpy.data.filepath and Path(bpy.data.filepath).suffix.lower() == '.blend':
    folder = Path(bpy.data.filepath).resolve().parent
else:
    folder = Path.home() / 'Desktop' / 'IronOath_Female_B_v10_SurfacePolish'
folder.mkdir(parents=True, exist_ok=True)

fbx_out = folder / 'IronOath_Female_Base_B_FIXED_v10_SURFACE_NORMALS_POLISH.fbx'
blend_out = folder / 'IronOath_Female_Base_B_FIXED_v10_SURFACE_NORMALS_POLISH.blend'
report_out = folder / 'IronOath_Female_Base_B_v10_SURFACE_NORMALS_QA.json'

# Save a Blender copy for visual QA and future production work.
bpy.ops.wm.save_as_mainfile(filepath=str(blend_out), copy=True)

# Export game-relevant objects only. Do not apply modifiers/topology changes.
for o in bpy.context.scene.objects:
    o.select_set(o.type in {'ARMATURE', 'MESH', 'EMPTY'})
bpy.context.view_layer.objects.active = obj

bpy.ops.export_scene.fbx(
    filepath=str(fbx_out),
    use_selection=True,
    apply_unit_scale=True,
    apply_scale_options='FBX_SCALE_ALL',
    use_space_transform=True,
    bake_space_transform=False,
    object_types={'ARMATURE', 'MESH', 'EMPTY'},
    use_mesh_modifiers=False,
    add_leaf_bones=False,
    bake_anim=False,
    path_mode='AUTO',
    mesh_smooth_type='FACE'
)

payload = {
    'version': 'v185-surface-normals-polish',
    'mesh': obj.name,
    'vertexCount': len(mesh.vertices),
    'edgeCount': len(mesh.edges),
    'polygonCount': len(mesh.polygons),
    'shapeKeysTotal': len(keys),
    'nonBasisShapeKeys': len(keys)-1,
    'allMorphDefaultsNeutral': True,
    'smoothPolygons': sum(1 for p in mesh.polygons if p.use_smooth),
    'sharpAngleDeg': SHARP_ANGLE_DEG,
    'sharpEdges': sharp_count,
    'boundaryEdges': boundary_edges,
    'nonManifoldEdges': nonmanifold_edges,
    'objectScale': scale,
    'negativeScale': negative_scale,
    'topologyEdited': False,
    'subdivisionApplied': False,
    'mergeByDistanceApplied': False,
    'remeshApplied': False,
    'fbx': str(fbx_out),
    'blend': str(blend_out),
    'status': 'PASS_SAFE_SURFACE_POLISH'
}
report_out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding='utf-8')

print('IRONOATH_V185_SURFACE_NORMALS_PASS', fbx_out)
print('QA', report_out)

def draw(self, context):
    self.layout.label(text='Surface/Normals polish complete')
    self.layout.label(text=f'Vertices: {len(mesh.vertices)} | Shape Keys: {len(keys)}')
    self.layout.label(text=f'Sharp angle: {SHARP_ANGLE_DEG:.0f}° | Sharp edges: {sharp_count}')
    self.layout.label(text=f'Exported: {fbx_out.name}')

bpy.context.window_manager.popup_menu(draw, title='IronOath Female B v185 — PASS', icon='CHECKMARK')
