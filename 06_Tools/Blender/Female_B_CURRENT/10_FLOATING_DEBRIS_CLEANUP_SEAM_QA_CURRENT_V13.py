# IronOath v188 - Female B conservative floating-debris cleanup + UV seam QA for Blender 5.2+
# Run INSIDE Blender on the current neutral Female B scene after v186/v187.
# Conservative policy: auto-delete ONLY tiny (<=8 verts), compact disconnected islands that are clearly isolated
# from the largest component. Everything else is preserved and reported/marked for QA.

import bpy, math, json, statistics
from pathlib import Path
from collections import deque, defaultdict
from mathutils.kdtree import KDTree

EXPECTED_KEYS_TOTAL = 88  # Basis + 74 base + 13 corrective
MAX_SMALL_COMPONENT_VERTS = 140
AUTO_DELETE_MAX_VERTS = 8
ISOLATION_EDGE_MULT = 2.75
MAX_COMPACT_DIAG_EDGE_MULT = 6.0
SHARP_ANGLE_DEG = 55.0
UV_EPS = 1e-6
EPS = 1e-10

# ---------- locate production mesh ----------
meshes = [o for o in bpy.context.scene.objects
          if o.type == 'MESH' and o.data.shape_keys and 'Basis' in o.data.shape_keys.key_blocks]
if not meshes:
    raise RuntimeError('No Female B mesh with Basis/Shape Keys found')
obj = max(meshes, key=lambda o: len(o.data.shape_keys.key_blocks))
mesh = obj.data
keys = mesh.shape_keys.key_blocks

if len(keys) != EXPECTED_KEYS_TOTAL:
    raise RuntimeError(f'Shape Key gate failed: expected {EXPECTED_KEYS_TOTAL}, got {len(keys)}')

# Neutral state is mandatory.
for k in keys:
    if k.name != 'Basis':
        k.value = 0.0
if any(abs(k.value) > 1e-6 for k in keys if k.name != 'Basis'):
    raise RuntimeError('Morph reset failed; cleanup aborted')

if obj.mode != 'OBJECT':
    bpy.ops.object.mode_set(mode='OBJECT')

verts_before = len(mesh.vertices)
keys_before = [k.name for k in keys]

# ---------- output folder + full scene backup BEFORE topology edit ----------
if bpy.data.filepath and Path(bpy.data.filepath).suffix.lower() == '.blend':
    folder = Path(bpy.data.filepath).resolve().parent / 'IronOath_Female_B_v13_DebrisCleanup'
else:
    folder = Path.home() / 'Desktop' / 'IronOath_Female_B_v13_DebrisCleanup'
folder.mkdir(parents=True, exist_ok=True)
backup_blend = folder / 'IronOath_Female_Base_B_v13_BEFORE_DEBRIS_CLEANUP_BACKUP.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(backup_blend), copy=True)

# ---------- component analysis ----------
def build_components(me):
    adj = [[] for _ in me.vertices]
    for e in me.edges:
        a, b = e.vertices
        adj[a].append(b); adj[b].append(a)
    seen = set(); comps = []
    for start in range(len(me.vertices)):
        if start in seen:
            continue
        q = deque([start]); seen.add(start); ids = []
        while q:
            cur = q.popleft(); ids.append(cur)
            for nb in adj[cur]:
                if nb not in seen:
                    seen.add(nb); q.append(nb)
        coords = [me.vertices[i].co.copy() for i in ids]
        mn = [min(c[j] for c in coords) for j in range(3)]
        mx = [max(c[j] for c in coords) for j in range(3)]
        diag = math.sqrt(sum((mx[j]-mn[j])**2 for j in range(3)))
        center = [(mn[j]+mx[j])*0.5 for j in range(3)]
        comps.append({'ids': ids, 'size': len(ids), 'bboxMin': mn, 'bboxMax': mx, 'bboxDiag': diag, 'center': center})
    comps.sort(key=lambda c: c['size'], reverse=True)
    for rank, c in enumerate(comps, 1):
        c['rank'] = rank
    return comps

components = build_components(mesh)
if not components:
    raise RuntimeError('No connected components found')
main = components[0]

# Main-component median edge length gives a scale-independent isolation threshold.
main_set = set(main['ids'])
main_edge_lengths = []
for e in mesh.edges:
    a, b = e.vertices
    if a in main_set and b in main_set:
        d = (mesh.vertices[a].co - mesh.vertices[b].co).length
        if d > EPS:
            main_edge_lengths.append(d)
median_edge = statistics.median(main_edge_lengths) if main_edge_lengths else 0.0
if median_edge <= EPS:
    raise RuntimeError('Could not determine main mesh scale')

# KD-tree over main component vertices: conservative proximity test.
kd = KDTree(len(main['ids']))
for slot, vid in enumerate(main['ids']):
    kd.insert(mesh.vertices[vid].co, vid)
kd.balance()

small = [c for c in components[1:] if c['size'] <= MAX_SMALL_COMPONENT_VERTS]
for c in small:
    dists = []
    for vid in c['ids']:
        _co, _idx, dist = kd.find(mesh.vertices[vid].co)
        dists.append(float(dist))
    c['minDistanceToMain'] = min(dists) if dists else 0.0
    c['meanDistanceToMain'] = sum(dists)/len(dists) if dists else 0.0
    c['tiny'] = c['size'] <= AUTO_DELETE_MAX_VERTS
    c['isolated'] = c['minDistanceToMain'] > median_edge * ISOLATION_EDGE_MULT
    c['compact'] = c['bboxDiag'] <= median_edge * MAX_COMPACT_DIAG_EDGE_MULT
    c['autoDelete'] = bool(c['tiny'] and c['isolated'] and c['compact'])

auto_delete = [c for c in small if c['autoDelete']]
delete_ids = sorted({vid for c in auto_delete for vid in c['ids']})

# ---------- topology edit: delete only confirmed conservative debris candidates ----------
if delete_ids:
    # Clear selection without relying on context-sensitive object.select_all.
    for o in bpy.context.view_layer.objects:
        try: o.select_set(False)
        except Exception: pass
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    for v in mesh.vertices:
        v.select = False
    for vid in delete_ids:
        mesh.vertices[vid].select = True
    mesh.update()
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_mode(type='VERT')
    bpy.ops.mesh.delete(type='VERT')
    bpy.ops.object.mode_set(mode='OBJECT')
    mesh.update()

# ---------- post-delete hard gates ----------
keys = mesh.shape_keys.key_blocks
if [k.name for k in keys] != keys_before:
    raise RuntimeError('Shape Key names changed; restore backup and abort')
if len(keys) != EXPECTED_KEYS_TOTAL:
    raise RuntimeError(f'Shape Key count changed: {len(keys)}; restore backup and abort')
if any(len(k.data) != len(mesh.vertices) for k in keys):
    raise RuntimeError('Shape Key topology mismatch after cleanup; restore backup and abort')
for k in keys:
    if k.name != 'Basis':
        k.value = 0.0

expected_after = verts_before - len(delete_ids)
if len(mesh.vertices) != expected_after:
    raise RuntimeError(f'Unexpected vertex count after cleanup: expected {expected_after}, got {len(mesh.vertices)}')

# ---------- smooth shading / sharp-edge reconstruction ----------
for p in mesh.polygons:
    p.use_smooth = True
mesh.update()

edge_faces = defaultdict(list)
for p in mesh.polygons:
    vs = list(p.vertices)
    for i in range(len(vs)):
        a, b = vs[i], vs[(i+1) % len(vs)]
        key = (a, b) if a < b else (b, a)
        edge_faces[key].append(p.index)
cos_threshold = math.cos(math.radians(SHARP_ANGLE_DEG))
sharp_count = 0
for e in mesh.edges:
    a, b = e.vertices
    key = (a, b) if a < b else (b, a)
    uses = edge_faces.get(key, [])
    sharp = len(uses) != 2
    if len(uses) == 2:
        n1 = mesh.polygons[uses[0]].normal.normalized()
        n2 = mesh.polygons[uses[1]].normal.normalized()
        sharp = n1.dot(n2) < cos_threshold
    e.use_edge_sharp = bool(sharp)
    sharp_count += int(sharp)
mesh.update()

# ---------- UV discontinuity / seam QA (diagnostic only) ----------
uv_discontinuous_edges = set()
if mesh.uv_layers.active:
    uv_data = mesh.uv_layers.active.data
    edge_uv_records = defaultdict(list)
    for p in mesh.polygons:
        loops = list(p.loop_indices)
        verts = list(p.vertices)
        n = len(verts)
        for i in range(n):
            va, vb = verts[i], verts[(i+1) % n]
            la, lb = loops[i], loops[(i+1) % n]
            uva, uvb = uv_data[la].uv.copy(), uv_data[lb].uv.copy()
            key = (va, vb) if va < vb else (vb, va)
            if va > vb:
                uva, uvb = uvb, uva
            edge_uv_records[key].append((uva, uvb))
    for key, recs in edge_uv_records.items():
        if len(recs) == 2:
            (a0, b0), (a1, b1) = recs
            if (a0-a1).length > UV_EPS or (b0-b1).length > UV_EPS:
                uv_discontinuous_edges.add(key)

# Mark UV seam endpoints in a diagnostic vertex group, without touching geometry.
for vg in list(obj.vertex_groups):
    if vg.name.startswith('QA_V188_'):
        obj.vertex_groups.remove(vg)
if uv_discontinuous_edges:
    ids = sorted({i for e in uv_discontinuous_edges for i in e})
    vg = obj.vertex_groups.new(name='QA_V188_UV_DISCONTINUITY')
    vg.add(ids, 1.0, 'REPLACE')

# Recompute remaining components and mark small islands that were NOT auto-deleted.
remaining_components = build_components(mesh)
remaining_small = [c for c in remaining_components[1:] if c['size'] <= MAX_SMALL_COMPONENT_VERTS]
for c in remaining_small:
    vg = obj.vertex_groups.new(name=f"QA_V188_KEEP_CC_{c['rank']:03d}_{c['size']}v")
    vg.add(c['ids'], 1.0, 'REPLACE')

# ---------- save candidate + export ----------
blend_out = folder / 'IronOath_Female_Base_B_FIXED_v13_FLOATING_DEBRIS_CLEANUP_CANDIDATE.blend'
fbx_out = folder / 'IronOath_Female_Base_B_FIXED_v13_FLOATING_DEBRIS_CLEANUP_CANDIDATE.fbx'
report_out = folder / 'IronOath_Female_Base_B_v13_DEBRIS_CLEANUP_SEAM_QA.json'

bpy.ops.wm.save_as_mainfile(filepath=str(blend_out), copy=True)
for o in bpy.context.view_layer.objects:
    try: o.select_set(o.type in {'ARMATURE','MESH','EMPTY'})
    except Exception: pass
bpy.context.view_layer.objects.active = obj
bpy.ops.export_scene.fbx(
    filepath=str(fbx_out),
    use_selection=True,
    apply_unit_scale=True,
    apply_scale_options='FBX_SCALE_ALL',
    use_space_transform=True,
    bake_space_transform=False,
    object_types={'ARMATURE','MESH','EMPTY'},
    use_mesh_modifiers=False,
    add_leaf_bones=False,
    bake_anim=False,
    path_mode='AUTO',
    mesh_smooth_type='FACE'
)

payload = {
    'version': 'v188-floating-debris-cleanup-seam-qa',
    'policy': 'delete only <=8-vertex compact islands isolated >2.75x main median edge length; preserve all others',
    'mesh': obj.name,
    'verticesBefore': verts_before,
    'verticesAfter': len(mesh.vertices),
    'verticesRemoved': len(delete_ids),
    'shapeKeysTotal': len(keys),
    'shapeKeysNeutral': all(abs(k.value) <= 1e-6 for k in keys if k.name != 'Basis'),
    'medianMainEdgeLength': median_edge,
    'connectedComponentsBefore': len(components),
    'connectedComponentsAfter': len(remaining_components),
    'smallComponentsBefore': len(small),
    'smallComponentsRemaining': len(remaining_small),
    'autoDeletedComponents': [
        {'rank': c['rank'], 'vertices': c['size'], 'bboxDiag': c['bboxDiag'], 'minDistanceToMain': c['minDistanceToMain'], 'center': c['center']}
        for c in auto_delete
    ],
    'uvDiscontinuousEdges': len(uv_discontinuous_edges),
    'sharpEdges': sharp_count,
    'backupBlend': str(backup_blend),
    'candidateBlend': str(blend_out),
    'candidateFBX': str(fbx_out),
    'note': 'UV discontinuities are diagnostic only and were not auto-fixed. Remaining small islands are preserved in QA_V188_KEEP_* groups.'
}
report_out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding='utf-8')

status = 'CLEANUP_CANDIDATE_EXPORTED' if delete_ids else 'NO_SAFE_AUTO_DEBRIS_FOUND'
print('IRONOATH_V188', status)
print('REMOVED_COMPONENTS', len(auto_delete), 'REMOVED_VERTS', len(delete_ids))
print('VERTS', verts_before, '->', len(mesh.vertices), 'SHAPE_KEYS', len(keys))
print('UV_DISCONTINUOUS_EDGES', len(uv_discontinuous_edges))
print('BACKUP', backup_blend)
print('FBX', fbx_out)
print('REPORT', report_out)

def draw(self, context):
    self.layout.label(text=f'Status: {status}')
    self.layout.label(text=f'Removed debris components: {len(auto_delete)} | vertices: {len(delete_ids)}')
    self.layout.label(text=f'Vertices: {verts_before} -> {len(mesh.vertices)} | Shape Keys: {len(keys)}')
    self.layout.label(text=f'Remaining small islands: {len(remaining_small)}')
    self.layout.label(text=f'UV seam/discontinuity edges: {len(uv_discontinuous_edges)}')
    self.layout.label(text=f'FBX: {fbx_out.name}')

icon = 'CHECKMARK' if delete_ids else 'INFO'
bpy.context.window_manager.popup_menu(draw, title='IronOath Female B v188 — Debris Cleanup', icon=icon)
