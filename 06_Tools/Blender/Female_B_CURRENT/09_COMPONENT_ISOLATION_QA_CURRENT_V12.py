# IronOath v187 - Female B disconnected-component isolation QA for Blender 5.2+
# Diagnostic only: does NOT delete/move vertices, change topology, or edit Shape Keys.
# Run on current Female B scene after v186. Leaves suspicious small components selected in Edit Mode.

import bpy, json, math, statistics
from pathlib import Path
from collections import deque

EXPECTED_VERTS = 38012
EXPECTED_KEYS_TOTAL = 88
# Small disconnected islands are diagnostic candidates only, never auto-deleted.
MAX_SMALL_COMPONENT_VERTS = 140

meshes = [o for o in bpy.context.scene.objects
          if o.type == 'MESH' and o.data.shape_keys and 'Basis' in o.data.shape_keys.key_blocks]
if not meshes:
    raise RuntimeError('No Female B mesh with Shape Keys/Basis found')
obj = max(meshes, key=lambda o: len(o.data.shape_keys.key_blocks))
mesh = obj.data
keys = mesh.shape_keys.key_blocks

if len(mesh.vertices) != EXPECTED_VERTS:
    raise RuntimeError(f'Vertex gate failed: expected {EXPECTED_VERTS}, got {len(mesh.vertices)}')
if len(keys) != EXPECTED_KEYS_TOTAL:
    raise RuntimeError(f'Shape Key gate failed: expected {EXPECTED_KEYS_TOTAL}, got {len(keys)}')

# Keep neutral state.
for k in keys:
    if k.name != 'Basis':
        k.value = 0.0

# Build vertex adjacency.
adj = [[] for _ in mesh.vertices]
for e in mesh.edges:
    a, b = e.vertices
    adj[a].append(b)
    adj[b].append(a)

seen = set()
components = []
for start in range(len(mesh.vertices)):
    if start in seen:
        continue
    q = deque([start]); seen.add(start); ids = []
    while q:
        cur = q.popleft(); ids.append(cur)
        for nb in adj[cur]:
            if nb not in seen:
                seen.add(nb); q.append(nb)
    coords = [mesh.vertices[i].co.copy() for i in ids]
    mn = [min(c[j] for c in coords) for j in range(3)]
    mx = [max(c[j] for c in coords) for j in range(3)]
    diag = math.sqrt(sum((mx[j]-mn[j])**2 for j in range(3)))
    center = [(mn[j]+mx[j])*0.5 for j in range(3)]
    components.append({
        'ids': ids,
        'size': len(ids),
        'bboxMin': mn,
        'bboxMax': mx,
        'bboxDiag': diag,
        'center': center,
    })

components.sort(key=lambda c: c['size'], reverse=True)
for rank, c in enumerate(components, 1):
    c['rank'] = rank

# Candidates: small islands. Keep everything; just mark/select.
suspects = [c for c in components if c['size'] <= MAX_SMALL_COMPONENT_VERTS]
suspect_ids = {vid for c in suspects for vid in c['ids']}

# Add/update diagnostic vertex groups for suspects only, so user can revisit them later.
# Vertex groups do not change mesh topology or Shape Keys.
for vg in list(obj.vertex_groups):
    if vg.name.startswith('QA_SMALL_CC_'):
        obj.vertex_groups.remove(vg)
for c in suspects:
    vg = obj.vertex_groups.new(name=f"QA_SMALL_CC_{c['rank']:03d}_{c['size']}v")
    vg.add(c['ids'], 1.0, 'REPLACE')

# Select the mesh without context-sensitive bpy.ops.object.select_all.
for o in bpy.context.view_layer.objects:
    try:
        o.select_set(False)
    except Exception:
        pass
obj.select_set(True)
bpy.context.view_layer.objects.active = obj

# Enter Edit Mode and select suspicious vertices for immediate visual inspection.
if obj.mode != 'OBJECT':
    bpy.ops.object.mode_set(mode='OBJECT')
for v in mesh.vertices:
    v.select = (v.index in suspect_ids)
mesh.update()
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_mode(type='VERT')

# Report next to current blend or desktop.
if bpy.data.filepath and Path(bpy.data.filepath).suffix.lower() == '.blend':
    folder = Path(bpy.data.filepath).resolve().parent / 'IronOath_Female_B_v12_ComponentQA'
else:
    folder = Path.home() / 'Desktop' / 'IronOath_Female_B_v12_ComponentQA'
folder.mkdir(parents=True, exist_ok=True)
report = folder / 'IronOath_Female_Base_B_v12_COMPONENT_QA.json'

payload = {
    'version': 'v187-component-isolation-qa',
    'mesh': obj.name,
    'vertexCount': len(mesh.vertices),
    'shapeKeysTotal': len(keys),
    'connectedComponents': len(components),
    'smallComponentThresholdVerts': MAX_SMALL_COMPONENT_VERTS,
    'smallComponentsSelected': len(suspects),
    'smallVerticesSelected': len(suspect_ids),
    'topologyEdited': False,
    'vertexPositionsEdited': False,
    'shapeKeysEdited': False,
    'components': [
        {
            'rank': c['rank'],
            'vertices': c['size'],
            'bboxDiag': c['bboxDiag'],
            'center': c['center'],
            'bboxMin': c['bboxMin'],
            'bboxMax': c['bboxMax'],
            'selectedAsSmallCandidate': c in suspects,
        }
        for c in components
    ],
    'note': 'Selected small disconnected islands are QA candidates only. Do not delete until visually classified as debris vs hair/clothing/accessories.'
}
report.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding='utf-8')

print('IRONOATH_V187_COMPONENT_QA')
print('COMPONENTS', len(components))
print('SMALL_SELECTED', len(suspects), 'VERTICES', len(suspect_ids))
print('REPORT', report)

def draw(self, context):
    self.layout.label(text=f'Components: {len(components)}')
    self.layout.label(text=f'Small candidates selected: {len(suspects)}')
    self.layout.label(text=f'Selected vertices: {len(suspect_ids)}')
    self.layout.label(text='Nothing deleted or moved. Inspect orange selected islands.')

bpy.context.window_manager.popup_menu(draw, title='IronOath Female B v187 — Component QA', icon='INFO')
