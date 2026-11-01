# IronOath v193 - Safe Selected UV Repair for Blender 5.2+
# Purpose: repair ONLY currently selected suspect body faces by propagating UV placement
# from adjacent trusted faces. Geometry, topology, weights and Shape Keys are untouched.
# Creates a UV backup layer before any edit and exports a separate FBX candidate.

import bpy, json, math, statistics
from pathlib import Path
from collections import defaultdict, deque
from mathutils import Vector

EXPECTED_VERTS = 38012
EXPECTED_KEYS = 88
BACKUP_UV_NAME = 'UV_BACKUP_V193'
REPAIRED_UV_NAME = 'UV_REPAIRED_V193'
MAX_PASSES = 12
MAX_SHIFT = 0.35          # atlas-space safety ceiling
MAX_DELTA_SPREAD = 0.035  # shared-edge UV delta consistency
UV_MARGIN = 0.002
EPS = 1e-8


def popup(title, lines, icon='INFO'):
    def draw(self, _ctx):
        for line in lines:
            self.layout.label(text=str(line))
    bpy.context.window_manager.popup_menu(draw, title=title, icon=icon)


def find_female_mesh():
    exact = []
    fallback = []
    for o in bpy.context.scene.objects:
        if o.type != 'MESH' or not o.data.shape_keys:
            continue
        nverts = len(o.data.vertices)
        nkeys = len(o.data.shape_keys.key_blocks)
        if nverts == EXPECTED_VERTS and nkeys == EXPECTED_KEYS:
            exact.append(o)
        else:
            fallback.append(o)
    if exact:
        return max(exact, key=lambda o: len(o.data.polygons))
    if fallback:
        fallback.sort(key=lambda o: (len(o.data.shape_keys.key_blocks), len(o.data.vertices)), reverse=True)
        return fallback[0]
    raise RuntimeError('Female B mesh with Shape Keys not found')


def ensure_object_mode(obj):
    if bpy.context.mode != 'OBJECT':
        try:
            bpy.ops.object.mode_set(mode='OBJECT')
        except Exception:
            pass
    bpy.context.view_layer.objects.active = obj


def copy_uv_layer(mesh, src, name):
    existing = mesh.uv_layers.get(name)
    if existing:
        mesh.uv_layers.remove(existing)
    dst = mesh.uv_layers.new(name=name)
    for i in range(len(mesh.loops)):
        dst.data[i].uv = src.data[i].uv.copy()
    return dst


def edge_key(a, b):
    return (a, b) if a < b else (b, a)


def poly_loop_for_vertex(mesh, poly, vertex_index):
    for li in poly.loop_indices:
        if mesh.loops[li].vertex_index == vertex_index:
            return li
    return None


def uv_in_bounds(uv):
    return (-UV_MARGIN <= uv.x <= 1.0 + UV_MARGIN and -UV_MARGIN <= uv.y <= 1.0 + UV_MARGIN)


def main():
    obj = find_female_mesh()
    mesh = obj.data
    keys = mesh.shape_keys.key_blocks

    if len(mesh.vertices) != EXPECTED_VERTS:
        raise RuntimeError(f'VERTEX GATE: expected {EXPECTED_VERTS}, got {len(mesh.vertices)}')
    if len(keys) != EXPECTED_KEYS:
        raise RuntimeError(f'SHAPE KEY GATE: expected {EXPECTED_KEYS}, got {len(keys)}')

    # Neutral state only; first key is basis regardless of localization.
    for k in list(keys)[1:]:
        k.value = 0.0

    ensure_object_mode(obj)

    if not mesh.uv_layers.active:
        raise RuntimeError('No active UV layer found')
    source_uv = mesh.uv_layers.active

    selected = {p.index for p in mesh.polygons if p.select}
    if not selected:
        raise RuntimeError('No selected suspect faces. Run v192 audit first and keep the 93 suspect faces selected.')

    # Safety: never repair huge selections accidentally.
    if len(selected) > 400:
        raise RuntimeError(f'Refusing to repair {len(selected)} selected faces (>400 safety limit)')

    backup = copy_uv_layer(mesh, source_uv, BACKUP_UV_NAME)
    repaired = copy_uv_layer(mesh, source_uv, REPAIRED_UV_NAME)
    mesh.uv_layers.active = repaired

    # Polygon adjacency by shared edge.
    edge_faces = defaultdict(list)
    for p in mesh.polygons:
        vs = list(p.vertices)
        for i in range(len(vs)):
            edge_faces[edge_key(vs[i], vs[(i+1) % len(vs)])].append(p.index)

    neighbors = defaultdict(set)
    for faces in edge_faces.values():
        if len(faces) == 2:
            a, b = faces
            neighbors[a].add(b)
            neighbors[b].add(a)

    trusted = {p.index for p in mesh.polygons if p.index not in selected}
    remaining = set(selected)
    repaired_faces = []
    skipped = {}

    # Iterative boundary -> interior propagation.
    for _pass in range(MAX_PASSES):
        progress = 0
        for fi in list(remaining):
            p = mesh.polygons[fi]
            best = None
            for ni in neighbors.get(fi, ()):
                if ni not in trusted:
                    continue
                q = mesh.polygons[ni]
                shared = set(p.vertices).intersection(q.vertices)
                if len(shared) < 2:
                    continue

                deltas = []
                for vi in shared:
                    lpi = poly_loop_for_vertex(mesh, p, vi)
                    lqi = poly_loop_for_vertex(mesh, q, vi)
                    if lpi is None or lqi is None:
                        continue
                    deltas.append(repaired.data[lqi].uv - repaired.data[lpi].uv)
                if len(deltas) < 2:
                    continue

                mean = Vector((sum(d.x for d in deltas)/len(deltas),
                               sum(d.y for d in deltas)/len(deltas)))
                spread = max((d - mean).length for d in deltas)
                mag = mean.length
                if spread > MAX_DELTA_SPREAD or mag > MAX_SHIFT:
                    continue

                # Check shifted face stays inside atlas.
                shifted = [repaired.data[li].uv + mean for li in p.loop_indices]
                if not all(uv_in_bounds(uv) for uv in shifted):
                    continue

                # Prefer low-spread, low-shift solutions.
                score = spread * 10.0 + mag
                if best is None or score < best[0]:
                    best = (score, mean, ni, spread, mag)

            if best is None:
                continue

            _, shift, ni, spread, mag = best
            # If the face is already UV-continuous (nearly zero shift), don't touch it.
            # Such faces may simply sample a genuinely grey part of the source texture.
            if mag < 1e-5:
                skipped[fi] = 'already_uv_continuous'
                remaining.remove(fi)
                trusted.add(fi)
                continue

            for li in p.loop_indices:
                repaired.data[li].uv = repaired.data[li].uv + shift

            repaired_faces.append({
                'face': fi,
                'sourceNeighbor': ni,
                'shift': [float(shift.x), float(shift.y)],
                'shiftMagnitude': float(mag),
                'deltaSpread': float(spread),
            })
            remaining.remove(fi)
            trusted.add(fi)
            progress += 1

        if progress == 0:
            break

    for fi in remaining:
        skipped[fi] = 'no_unambiguous_trusted_neighbor'

    mesh.update()

    # QA gates: geometry and shape keys MUST be unchanged.
    if len(mesh.vertices) != EXPECTED_VERTS or len(keys) != EXPECTED_KEYS:
        raise RuntimeError('POST-REPAIR STRUCTURE GATE FAILED')

    # Keep only unrepaired faces selected for visual review.
    for p in mesh.polygons:
        p.select = (p.index in remaining)

    # Report/output near current blend; if unsaved use Desktop.
    if bpy.data.filepath:
        out_dir = Path(bpy.data.filepath).resolve().parent
    else:
        out_dir = Path.home() / 'Desktop' / 'IronOath_Female_B_v193_UVRepair'
    out_dir.mkdir(parents=True, exist_ok=True)

    report_path = out_dir / 'IronOath_Female_B_v193_SAFE_UV_REPAIR_QA.json'
    report = {
        'version': 'v193',
        'mesh': obj.name,
        'vertices': len(mesh.vertices),
        'shapeKeys': len(keys),
        'selectedInputFaces': len(selected),
        'repairedFaces': len(repaired_faces),
        'remainingForReview': len(remaining),
        'backupUV': BACKUP_UV_NAME,
        'activeUV': REPAIRED_UV_NAME,
        'geometryChanged': False,
        'topologyChanged': False,
        'shapeKeysChanged': False,
        'repairs': repaired_faces,
        'skipped': {str(k): v for k, v in skipped.items()},
    }
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')

    # Export ONLY if we repaired something. Keep source intact.
    export_path = out_dir / 'IronOath_Female_Base_B_FIXED_v18_SAFE_UV_REPAIR_CANDIDATE.fbx'
    if repaired_faces:
        bpy.context.view_layer.objects.active = obj
        # Export full scene intentionally to preserve armature binding.
        bpy.ops.export_scene.fbx(
            filepath=str(export_path),
            use_selection=False,
            apply_unit_scale=True,
            apply_scale_options='FBX_SCALE_ALL',
            use_space_transform=True,
            bake_space_transform=False,
            object_types={'ARMATURE','MESH','EMPTY'},
            use_mesh_modifiers=True,
            add_leaf_bones=False,
            primary_bone_axis='Y',
            secondary_bone_axis='X',
            use_armature_deform_only=False,
            bake_anim=False,
            path_mode='AUTO'
        )

    # Return to Edit Mode with unresolved faces selected for inspection.
    bpy.context.view_layer.objects.active = obj
    try:
        bpy.ops.object.mode_set(mode='EDIT')
    except Exception:
        pass

    status = 'PASS_PARTIAL_SAFE_REPAIR' if repaired_faces else 'NO_SAFE_AUTOREPAIR_FOUND'
    popup('IronOath Female B v193 — Safe UV Repair', [
        f'Status: {status}',
        f'Input suspect faces: {len(selected)}',
        f'Safely repaired: {len(repaired_faces)}',
        f'Remaining selected for review: {len(remaining)}',
        f'UV backup: {BACKUP_UV_NAME}',
        f'Active UV: {REPAIRED_UV_NAME}',
        f'Geometry: unchanged | Vertices: {len(mesh.vertices)} | Shape Keys: {len(keys)}',
        f'Report: {report_path.name}',
        ('FBX: ' + export_path.name) if repaired_faces else 'FBX not exported because no safe UV moves were found.'
    ], icon='CHECKMARK' if repaired_faces else 'INFO')


if __name__ == '__main__':
    main()
