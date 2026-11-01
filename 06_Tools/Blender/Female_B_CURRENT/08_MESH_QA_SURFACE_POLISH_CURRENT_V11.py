# IronOath v186 - Female B Mesh QA + Safe Surface Polish for Blender 5.2+
# Run INSIDE Blender on the current neutral Female B scene (v09 state).
# SAFE: no subdivision, no remesh, no merge-by-distance, no vertex moves, no topology edits.

import bpy, math, json, statistics
from pathlib import Path
from collections import defaultdict, deque

EXPECTED_VERTS = 38012
EXPECTED_KEYS_TOTAL = 88  # Basis + 74 base + 13 corrective
SHARP_ANGLE_DEG = 55.0
EPS = 1e-9

# ---------- locate production mesh ----------
meshes = [o for o in bpy.context.scene.objects
          if o.type == 'MESH' and o.data.shape_keys and 'Basis' in o.data.shape_keys.key_blocks]
if not meshes:
    raise RuntimeError('No Female B mesh with Basis/Shape Keys found in current scene')
obj = max(meshes, key=lambda o: len(o.data.shape_keys.key_blocks))
mesh = obj.data
keys = mesh.shape_keys.key_blocks

if len(mesh.vertices) != EXPECTED_VERTS:
    raise RuntimeError(f'VERTEX COUNT GATE FAILED: expected {EXPECTED_VERTS}, got {len(mesh.vertices)}')
if len(keys) != EXPECTED_KEYS_TOTAL:
    raise RuntimeError(f'SHAPE KEY GATE FAILED: expected {EXPECTED_KEYS_TOTAL}, got {len(keys)}')

# Mandatory neutral state before QA/export.
for k in keys:
    if k.name != 'Basis':
        k.value = 0.0
remaining = [(k.name, float(k.value)) for k in keys if k.name != 'Basis' and abs(k.value) > 1e-6]
if remaining:
    raise RuntimeError('Morph neutral reset failed: ' + str(remaining[:10]))

verts_before = len(mesh.vertices)
edges_before = len(mesh.edges)
polys_before = len(mesh.polygons)
key_names_before = [k.name for k in keys]

mesh.update()

# ---------- QA geometry diagnostics (read-only) ----------
vertex_degree = [0] * len(mesh.vertices)
edge_lengths = []
for e in mesh.edges:
    a, b = e.vertices
    vertex_degree[a] += 1
    vertex_degree[b] += 1
    edge_lengths.append((mesh.vertices[a].co - mesh.vertices[b].co).length)

positive_edge_lengths = [x for x in edge_lengths if x > EPS]
median_edge = statistics.median(positive_edge_lengths) if positive_edge_lengths else 0.0
zero_length_edges = [i for i, x in enumerate(edge_lengths) if x <= max(EPS, median_edge * 1e-6)]
# Flag only extreme outliers; these are candidates, not automatic errors.
long_edge_threshold = median_edge * 8.0 if median_edge > 0 else float('inf')
suspicious_long_edges = [i for i, x in enumerate(edge_lengths) if x > long_edge_threshold]
loose_vertices = [i for i, d in enumerate(vertex_degree) if d == 0]

poly_areas = [p.area for p in mesh.polygons]
positive_areas = [a for a in poly_areas if a > EPS]
median_area = statistics.median(positive_areas) if positive_areas else 0.0
degenerate_area_threshold = max(EPS, median_area * 1e-8)
degenerate_faces = [i for i, a in enumerate(poly_areas) if a <= degenerate_area_threshold]

# Edge -> list of (polygon index, edge direction sign in polygon winding)
edge_faces = defaultdict(list)
for p in mesh.polygons:
    vs = list(p.vertices)
    n = len(vs)
    for i in range(n):
        a, b = vs[i], vs[(i + 1) % n]
        key = (a, b) if a < b else (b, a)
        sign = 1 if (a, b) == key else -1
        edge_faces[key].append((p.index, sign))

boundary_edges = []
nonmanifold_edges = []
inconsistent_winding_edges = []
for e in mesh.edges:
    a, b = e.vertices
    key = (a, b) if a < b else (b, a)
    uses = edge_faces.get(key, [])
    if len(uses) == 1:
        boundary_edges.append(e.index)
    elif len(uses) > 2:
        nonmanifold_edges.append(e.index)
    elif len(uses) == 2 and uses[0][1] == uses[1][1]:
        # Adjacent manifold faces traverse shared edge in same direction -> inconsistent winding.
        inconsistent_winding_edges.append(e.index)

# Connected components by vertex adjacency.
adj = [[] for _ in mesh.vertices]
for e in mesh.edges:
    a, b = e.vertices
    adj[a].append(b)
    adj[b].append(a)
seen = set()
component_sizes = []
for v in range(len(mesh.vertices)):
    if v in seen:
        continue
    q = deque([v]); seen.add(v); count = 0
    while q:
        cur = q.popleft(); count += 1
        for nb in adj[cur]:
            if nb not in seen:
                seen.add(nb); q.append(nb)
    component_sizes.append(count)
component_sizes.sort(reverse=True)

# ---------- SAFE surface polish ----------
# Smooth shading changes normals/display only; no vertices/topology are modified.
for p in mesh.polygons:
    p.use_smooth = True

# Mark sharp edges by angle; keep open/non-manifold boundaries sharp.
mesh.update()
cos_threshold = math.cos(math.radians(SHARP_ANGLE_DEG))
sharp_count = 0
for e in mesh.edges:
    a, b = e.vertices
    key = (a, b) if a < b else (b, a)
    uses = edge_faces.get(key, [])
    sharp = False
    if len(uses) != 2:
        sharp = True
    else:
        p1, p2 = uses[0][0], uses[1][0]
        n1 = mesh.polygons[p1].normal.normalized()
        n2 = mesh.polygons[p2].normal.normalized()
        sharp = n1.dot(n2) < cos_threshold
    e.use_edge_sharp = bool(sharp)
    sharp_count += int(sharp)
mesh.update()

# ---------- hard post-gates ----------
if (len(mesh.vertices), len(mesh.edges), len(mesh.polygons)) != (verts_before, edges_before, polys_before):
    raise RuntimeError('TOPOLOGY CHANGED - export aborted')
if [k.name for k in keys] != key_names_before:
    raise RuntimeError('SHAPE KEY LIST CHANGED - export aborted')
if any(abs(k.value) > 1e-6 for k in keys if k.name != 'Basis'):
    raise RuntimeError('MORPH VALUES ARE NOT NEUTRAL - export aborted')

critical_issue_count = len(loose_vertices) + len(zero_length_edges) + len(degenerate_faces) + len(nonmanifold_edges) + len(inconsistent_winding_edges)
status = 'PASS_SAFE_SURFACE_QA' if critical_issue_count == 0 else 'REVIEW_REQUIRED_GEOMETRY_QA'

# ---------- output ----------
if bpy.data.filepath and Path(bpy.data.filepath).suffix.lower() == '.blend':
    folder = Path(bpy.data.filepath).resolve().parent / 'IronOath_Female_B_v11_MeshQA'
else:
    folder = Path.home() / 'Desktop' / 'IronOath_Female_B_v11_MeshQA'
folder.mkdir(parents=True, exist_ok=True)

stem = 'IronOath_Female_Base_B_FIXED_v11_MESH_QA_SURFACE'
fbx_out = folder / (stem + ('_PASS.fbx' if status.startswith('PASS') else '_QA_PREVIEW.fbx'))
blend_out = folder / (stem + '.blend')
report_out = folder / 'IronOath_Female_Base_B_v11_MESH_QA.json'

# Save a copy for visual QA.
bpy.ops.wm.save_as_mainfile(filepath=str(blend_out), copy=True)

# Export current mesh/rig without applying geometry modifiers.
for o in bpy.context.scene.objects:
    try:
        o.select_set(o.type in {'ARMATURE', 'MESH', 'EMPTY'})
    except Exception:
        pass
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
    'version': 'v186-mesh-qa-surface-polish',
    'status': status,
    'mesh': obj.name,
    'vertexCount': len(mesh.vertices),
    'edgeCount': len(mesh.edges),
    'polygonCount': len(mesh.polygons),
    'shapeKeysTotal': len(keys),
    'nonBasisShapeKeys': len(keys) - 1,
    'allMorphDefaultsNeutral': True,
    'topologyEdited': False,
    'vertexPositionsEdited': False,
    'subdivisionApplied': False,
    'mergeByDistanceApplied': False,
    'remeshApplied': False,
    'smoothPolygons': sum(1 for p in mesh.polygons if p.use_smooth),
    'sharpAngleDeg': SHARP_ANGLE_DEG,
    'sharpEdges': sharp_count,
    'medianEdgeLength': median_edge,
    'suspiciousLongEdgeThreshold': long_edge_threshold,
    'suspiciousLongEdges': len(suspicious_long_edges),
    'suspiciousLongEdgeIndicesSample': suspicious_long_edges[:100],
    'looseVertices': len(loose_vertices),
    'looseVertexIndicesSample': loose_vertices[:100],
    'zeroLengthEdges': len(zero_length_edges),
    'zeroLengthEdgeIndicesSample': zero_length_edges[:100],
    'degenerateFaces': len(degenerate_faces),
    'degenerateFaceIndicesSample': degenerate_faces[:100],
    'boundaryEdges': len(boundary_edges),
    'nonManifoldEdges': len(nonmanifold_edges),
    'nonManifoldEdgeIndicesSample': nonmanifold_edges[:100],
    'inconsistentWindingEdges': len(inconsistent_winding_edges),
    'inconsistentWindingEdgeIndicesSample': inconsistent_winding_edges[:100],
    'connectedComponents': len(component_sizes),
    'largestComponentSizes': component_sizes[:25],
    'criticalIssueCount': critical_issue_count,
    'fbx': str(fbx_out),
    'blend': str(blend_out),
    'note': 'Boundary edges and disconnected components can be intentional for hair/clothing. Long edges are candidates only; no automatic deletion/vertex movement performed.'
}
report_out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding='utf-8')

print('IRONOATH_V186_MESH_QA', status)
print('REPORT', report_out)
print('FBX', fbx_out)
print('QA_COUNTS', {
    'looseVerts': len(loose_vertices),
    'zeroEdges': len(zero_length_edges),
    'degenerateFaces': len(degenerate_faces),
    'nonManifold': len(nonmanifold_edges),
    'inconsistentWinding': len(inconsistent_winding_edges),
    'longEdgeCandidates': len(suspicious_long_edges),
    'components': len(component_sizes),
})

def draw(self, context):
    self.layout.label(text=f'Status: {status}')
    self.layout.label(text=f'Vertices: {len(mesh.vertices)} | Shape Keys: {len(keys)}')
    self.layout.label(text=f'Loose: {len(loose_vertices)} | Zero edges: {len(zero_length_edges)} | Degenerate: {len(degenerate_faces)}')
    self.layout.label(text=f'Non-manifold: {len(nonmanifold_edges)} | Winding: {len(inconsistent_winding_edges)}')
    self.layout.label(text=f'Long-edge candidates: {len(suspicious_long_edges)} | Components: {len(component_sizes)}')
    self.layout.label(text=f'FBX: {fbx_out.name}')

icon = 'CHECKMARK' if status.startswith('PASS') else 'ERROR'
bpy.context.window_manager.popup_menu(draw, title='IronOath Female B v186 — Mesh QA', icon=icon)
