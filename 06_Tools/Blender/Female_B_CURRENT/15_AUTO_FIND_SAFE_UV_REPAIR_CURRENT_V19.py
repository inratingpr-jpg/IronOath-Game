# IronOath v194 - Auto-Find + Safe UV Repair for Female B (Blender 5.2+)
# No manual selection required.
# 1) Re-runs the v192 fast atlas audit internally.
# 2) Creates UV_BACKUP_V194 and UV_REPAIRED_V194.
# 3) Repairs ONLY suspect faces where an adjacent trusted face provides a consistent UV offset
#    AND the proposed UV shift changes the sampled atlas result from grey -> non-grey.
# Geometry, topology, weights, armature and Shape Keys are never edited.

import bpy, json, time, math
from pathlib import Path
from array import array
from collections import defaultdict
from mathutils import Vector

EXPECTED_VERTS = 38012
EXPECTED_KEYS = 88

GREY_SAT_MAX = 0.105
GREY_LUMA_MIN = 0.16
GREY_LUMA_MAX = 0.88

BODY_GROUP_TOKENS = (
    'pelvis','spine_','clavicle_','upperarm_','lowerarm_','hand_',
    'thigh_','calf_','foot_','ball_','neck_','head'
)
FOCUS_GROUP_TOKENS = ('calf_','foot_','thigh_','clavicle_','upperarm_')

BACKUP_UV_NAME = 'UV_BACKUP_V194'
REPAIRED_UV_NAME = 'UV_REPAIRED_V194'

MAX_PASSES = 10
MAX_SHIFT = 0.30
MAX_EDGE_DELTA_SPREAD = 0.018
MIN_SHIFT = 0.002
UV_MARGIN = 0.002


def popup(title, lines, icon='INFO'):
    def draw(self, _context):
        for line in lines:
            self.layout.label(text=str(line))
    bpy.context.window_manager.popup_menu(draw, title=title, icon=icon)


def find_female_mesh():
    exact = []
    fallback = []
    for o in bpy.context.scene.objects:
        if o.type != 'MESH' or not o.data.shape_keys:
            continue
        fallback.append(o)
        if len(o.data.vertices) == EXPECTED_VERTS and len(o.data.shape_keys.key_blocks) == EXPECTED_KEYS:
            exact.append(o)
    if exact:
        return max(exact, key=lambda x: len(x.data.polygons))
    if fallback:
        return max(fallback, key=lambda x: (len(x.data.shape_keys.key_blocks), len(x.data.vertices)))
    raise RuntimeError('Female B mesh with Shape Keys not found')


def find_basecolor_image(obj):
    candidates = []
    for slot in obj.material_slots:
        mat = slot.material
        if not mat or not mat.use_nodes or not mat.node_tree:
            continue
        for n in mat.node_tree.nodes:
            if n.type == 'TEX_IMAGE' and getattr(n, 'image', None):
                img = n.image
                nm = (img.name + ' ' + str(getattr(img, 'filepath', ''))).lower()
                score = 0
                if any(t in nm for t in ('basecolor','base_color','albedo','diffuse')):
                    score += 100
                try:
                    if img.colorspace_settings.name.lower() in ('srgb','standard'):
                        score += 20
                except Exception:
                    pass
                candidates.append((score, img))
    if not candidates:
        raise RuntimeError('No BaseColor/Image Texture found on Female B material')
    candidates.sort(key=lambda x: x[0], reverse=True)
    return candidates[0][1]


def output_folder():
    if bpy.data.filepath:
        return Path(bpy.data.filepath).resolve().parent
    return Path.home() / 'Desktop' / 'IronOath_Female_B_v194_UVRepair'


def rgb_metrics(r, g, b):
    hi = max(r,g,b); lo = min(r,g,b)
    sat = 0.0 if hi <= 1e-8 else (hi-lo)/hi
    luma = 0.2126*r + 0.7152*g + 0.0722*b
    return sat, luma


def is_grey_rgb(rgb):
    sat, luma = rgb_metrics(*rgb)
    return sat <= GREY_SAT_MAX and GREY_LUMA_MIN <= luma <= GREY_LUMA_MAX


def edge_key(a,b):
    return (a,b) if a < b else (b,a)


def poly_loop_for_vertex(mesh, poly, vi):
    for li in poly.loop_indices:
        if mesh.loops[li].vertex_index == vi:
            return li
    return None


def uv_in_bounds(uv):
    return (-UV_MARGIN <= uv.x <= 1.0+UV_MARGIN and -UV_MARGIN <= uv.y <= 1.0+UV_MARGIN)


def copy_uv_layer(mesh, src, name):
    old = mesh.uv_layers.get(name)
    if old:
        mesh.uv_layers.remove(old)
    dst = mesh.uv_layers.new(name=name)
    for i in range(len(mesh.loops)):
        dst.data[i].uv = src.data[i].uv.copy()
    return dst


def main():
    t0 = time.perf_counter()
    obj = find_female_mesh()
    mesh = obj.data
    keys = mesh.shape_keys.key_blocks

    if len(mesh.vertices) != EXPECTED_VERTS:
        raise RuntimeError(f'VERTEX GATE FAILED: expected {EXPECTED_VERTS}, got {len(mesh.vertices)}')
    if len(keys) != EXPECTED_KEYS:
        raise RuntimeError(f'SHAPE KEY GATE FAILED: expected {EXPECTED_KEYS}, got {len(keys)}')

    # Neutral state; first key is the basis/reference regardless of localized name.
    for k in list(keys)[1:]:
        k.value = 0.0

    if bpy.context.mode != 'OBJECT':
        try:
            bpy.ops.object.mode_set(mode='OBJECT')
        except Exception:
            pass
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)

    source_uv = mesh.uv_layers.active
    if not source_uv:
        raise RuntimeError('No active UV layer')

    img = find_basecolor_image(obj)
    try:
        img.reload()
    except Exception:
        pass
    w,h = img.size[:]
    if w <= 0 or h <= 0:
        raise RuntimeError('BaseColor has invalid size')

    # Bulk-read pixels once.
    pix = array('f', [0.0]) * (w*h*4)
    img.pixels.foreach_get(pix)

    def sample_uv(u,v):
        u = max(0.0, min(0.999999, float(u)))
        v = max(0.0, min(0.999999, float(v)))
        x = min(w-1, max(0, int(u*w)))
        y = min(h-1, max(0, int(v*h)))
        i = (y*w+x)*4
        return (pix[i], pix[i+1], pix[i+2])

    def face_rgb(poly, uv_layer):
        lis = list(poly.loop_indices)
        uvs = [uv_layer.data[li].uv for li in lis]
        cu = sum(float(u.x) for u in uvs)/len(uvs)
        cv = sum(float(u.y) for u in uvs)/len(uvs)
        ids = [0, len(uvs)//2]
        ss = [sample_uv(cu,cv)]
        for idx in ids:
            uv = uvs[idx]
            ss.append(sample_uv(uv.x, uv.y))
        return tuple(sum(s[j] for s in ss)/len(ss) for j in range(3))

    def shifted_face_rgb(poly, uv_layer, shift):
        lis = list(poly.loop_indices)
        uvs = [uv_layer.data[li].uv + shift for li in lis]
        cu = sum(float(u.x) for u in uvs)/len(uvs)
        cv = sum(float(u.y) for u in uvs)/len(uvs)
        ids = [0, len(uvs)//2]
        ss = [sample_uv(cu,cv)]
        for idx in ids:
            uv = uvs[idx]
            ss.append(sample_uv(uv.x, uv.y))
        return tuple(sum(s[j] for s in ss)/len(ss) for j in range(3))

    # Re-create v192 body/focus classification.
    group_flags = []
    for vg in obj.vertex_groups:
        n = vg.name.lower()
        group_flags.append((
            any(t in n for t in BODY_GROUP_TOKENS),
            any(t in n for t in FOCUS_GROUP_TOKENS)
        ))

    body_v = [0.0]*len(mesh.vertices)
    focus_v = [0.0]*len(mesh.vertices)
    for vtx in mesh.vertices:
        b = f = 0.0
        for ge in vtx.groups:
            if 0 <= ge.group < len(group_flags):
                is_body,is_focus = group_flags[ge.group]
                if is_body: b += ge.weight
                if is_focus: f += ge.weight
        body_v[vtx.index] = min(1.0,b)
        focus_v[vtx.index] = min(1.0,f)

    focus_suspects = []
    all_body_grey = []
    for p in mesh.polygons:
        n = max(1, len(p.vertices))
        bs = sum(body_v[vi] for vi in p.vertices)/n
        if bs < 0.70:
            continue
        fs = sum(focus_v[vi] for vi in p.vertices)/n
        rgb = face_rgb(p, source_uv)
        if is_grey_rgb(rgb):
            all_body_grey.append(p.index)
            if fs >= 0.45:
                focus_suspects.append(p.index)

    selected = set(focus_suspects if focus_suspects else all_body_grey)
    if not selected:
        popup('IronOath Female B v194 — PASS', [
            'No grey body/focus UV candidates found.',
            'Nothing was changed.'
        ], icon='CHECKMARK')
        return

    if len(selected) > 400:
        raise RuntimeError(f'SAFETY STOP: {len(selected)} suspects (>400)')

    backup = copy_uv_layer(mesh, source_uv, BACKUP_UV_NAME)
    repaired = copy_uv_layer(mesh, source_uv, REPAIRED_UV_NAME)
    mesh.uv_layers.active = repaired

    # Build polygon adjacency.
    edge_faces = defaultdict(list)
    for p in mesh.polygons:
        vs = list(p.vertices)
        for i in range(len(vs)):
            edge_faces[edge_key(vs[i], vs[(i+1)%len(vs)])].append(p.index)

    neighbors = defaultdict(set)
    for faces in edge_faces.values():
        if len(faces) == 2:
            a,b = faces
            neighbors[a].add(b)
            neighbors[b].add(a)

    trusted = {p.index for p in mesh.polygons if p.index not in selected}
    remaining = set(selected)
    repairs = []
    rejected = {}

    for pass_i in range(MAX_PASSES):
        progress = 0
        for fi in list(remaining):
            p = mesh.polygons[fi]
            before_rgb = face_rgb(p, repaired)
            best = None

            for ni in neighbors.get(fi, ()):
                if ni not in trusted:
                    continue
                q = mesh.polygons[ni]
                # Trusted neighbor should itself not be grey.
                qrgb = face_rgb(q, repaired)
                if is_grey_rgb(qrgb):
                    continue

                shared = set(p.vertices).intersection(q.vertices)
                if len(shared) < 2:
                    continue

                deltas = []
                for vi in shared:
                    lp = poly_loop_for_vertex(mesh, p, vi)
                    lq = poly_loop_for_vertex(mesh, q, vi)
                    if lp is None or lq is None:
                        continue
                    deltas.append(repaired.data[lq].uv - repaired.data[lp].uv)
                if len(deltas) < 2:
                    continue

                mean = Vector((
                    sum(d.x for d in deltas)/len(deltas),
                    sum(d.y for d in deltas)/len(deltas)
                ))
                mag = mean.length
                spread = max((d-mean).length for d in deltas)

                if mag < MIN_SHIFT or mag > MAX_SHIFT or spread > MAX_EDGE_DELTA_SPREAD:
                    continue

                shifted = [repaired.data[li].uv + mean for li in p.loop_indices]
                if not all(uv_in_bounds(uv) for uv in shifted):
                    continue

                after_rgb = shifted_face_rgb(p, repaired, mean)
                if is_grey_rgb(after_rgb):
                    continue

                # Improvement score: favor small/consistent shifts and larger color change.
                color_change = math.sqrt(sum((after_rgb[j]-before_rgb[j])**2 for j in range(3)))
                if color_change < 0.045:
                    continue

                score = spread*12.0 + mag - color_change*0.4
                if best is None or score < best[0]:
                    best = (score, mean, ni, spread, mag, before_rgb, after_rgb, color_change)

            if best is None:
                continue

            _, shift, ni, spread, mag, before_rgb, after_rgb, color_change = best
            for li in p.loop_indices:
                repaired.data[li].uv = repaired.data[li].uv + shift

            repairs.append({
                'face': int(fi),
                'sourceNeighbor': int(ni),
                'shift': [float(shift.x), float(shift.y)],
                'shiftMagnitude': float(mag),
                'edgeDeltaSpread': float(spread),
                'beforeRGB': [float(x) for x in before_rgb],
                'afterRGB': [float(x) for x in after_rgb],
                'colorChange': float(color_change),
            })
            remaining.remove(fi)
            trusted.add(fi)
            progress += 1

        if progress == 0:
            break

    # Keep unresolved suspects selected for visual review.
    for p in mesh.polygons:
        p.select = p.index in remaining
    mesh.update()

    # Structural gates.
    if len(mesh.vertices) != EXPECTED_VERTS or len(keys) != EXPECTED_KEYS:
        raise RuntimeError('POST-REPAIR STRUCTURE GATE FAILED')

    out = output_folder()
    out.mkdir(parents=True, exist_ok=True)

    report = {
        'version': 'v194',
        'mesh': obj.name,
        'vertices': len(mesh.vertices),
        'shapeKeys': len(keys),
        'baseColor': img.name,
        'imageSize': [w,h],
        'bodyGreyCandidates': len(all_body_grey),
        'focusCandidates': len(selected),
        'repairedFaces': len(repairs),
        'remainingForReview': len(remaining),
        'backupUV': BACKUP_UV_NAME,
        'activeUV': REPAIRED_UV_NAME,
        'geometryChanged': False,
        'topologyChanged': False,
        'weightsChanged': False,
        'shapeKeysChanged': False,
        'repairs': repairs,
        'remainingFaces': sorted(int(x) for x in remaining),
    }
    report_path = out / 'IronOath_Female_B_v194_AUTO_SAFE_UV_REPAIR_QA.json'
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')

    # Save a blend candidate before FBX export.
    blend_path = out / 'IronOath_Female_Base_B_v194_UV_REPAIR_CANDIDATE.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path), copy=True)

    export_path = out / 'IronOath_Female_Base_B_FIXED_v19_AUTO_SAFE_UV_REPAIR_CANDIDATE.fbx'
    if repairs:
        # Return to object mode for export.
        if bpy.context.mode != 'OBJECT':
            try:
                bpy.ops.object.mode_set(mode='OBJECT')
            except Exception:
                pass
        bpy.context.view_layer.objects.active = obj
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

    # Re-select unresolved faces if possible.
    if remaining:
        try:
            bpy.context.view_layer.objects.active = obj
            bpy.ops.object.mode_set(mode='EDIT')
            bpy.context.tool_settings.mesh_select_mode = (False,False,True)
        except Exception:
            pass

    elapsed = time.perf_counter()-t0
    popup('IronOath Female B v194 — Auto Safe UV Repair', [
        f'Focus suspects found automatically: {len(selected)}',
        f'Safely repaired: {len(repairs)}',
        f'Remaining for review: {len(remaining)}',
        f'Vertices: {len(mesh.vertices)} | Shape Keys: {len(keys)}',
        f'Elapsed: {elapsed:.2f}s',
        'Geometry/topology/weights/Shape Keys were NOT changed.',
        f'Backup UV: {BACKUP_UV_NAME}',
        f'Working UV: {REPAIRED_UV_NAME}',
    ], icon='CHECKMARK' if repairs else 'INFO')


if __name__ == '__main__':
    main()
