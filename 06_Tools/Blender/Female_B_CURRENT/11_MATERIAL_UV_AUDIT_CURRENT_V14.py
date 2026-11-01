# IronOath v189 - Female B Material / UV Audit for Blender 5.2+
# Diagnostic only: does NOT delete/move vertices, edit topology, UVs, materials, or Shape Keys.
# Finds faces that can render grey because of missing/untextured material slots or broken UVs.

import bpy, json, math
from pathlib import Path
from collections import Counter, defaultdict

EXPECTED_VERTS = 38012
EXPECTED_KEYS_TOTAL = 88
EPS = 1e-9
UV_MARGIN = 0.02


def popup(title, lines, icon='INFO'):
    def draw(self, context):
        for line in lines:
            self.layout.label(text=str(line))
    bpy.context.window_manager.popup_menu(draw, title=title, icon=icon)


def find_female_mesh():
    meshes = [o for o in bpy.context.scene.objects
              if o.type == 'MESH' and o.data.shape_keys and
              'Basis' in o.data.shape_keys.key_blocks]
    if not meshes:
        raise RuntimeError('Female B mesh with Shape Keys/Basis not found')
    meshes.sort(key=lambda o: len(o.data.shape_keys.key_blocks), reverse=True)
    return meshes[0]


def linked_images(mat):
    if not mat or not mat.use_nodes or not mat.node_tree:
        return []
    imgs = []
    for n in mat.node_tree.nodes:
        if n.type == 'TEX_IMAGE' and getattr(n, 'image', None):
            imgs.append(n.image.name)
    return sorted(set(imgs))


def uv_poly_area(coords):
    if len(coords) < 3:
        return 0.0
    a = 0.0
    for i, p in enumerate(coords):
        q = coords[(i + 1) % len(coords)]
        a += p.x * q.y - q.x * p.y
    return abs(a) * 0.5


def output_folder():
    if bpy.data.filepath:
        return Path(bpy.data.filepath).resolve().parent
    return Path.home() / 'Desktop' / 'IronOath_Female_B_v14_MaterialUV_QA'


def main():
    obj = find_female_mesh()
    mesh = obj.data
    keys = mesh.shape_keys.key_blocks

    if len(mesh.vertices) != EXPECTED_VERTS:
        raise RuntimeError(f'VERTEX COUNT GATE: expected {EXPECTED_VERTS}, got {len(mesh.vertices)}')
    if len(keys) != EXPECTED_KEYS_TOTAL:
        raise RuntimeError(f'SHAPE KEY GATE: expected {EXPECTED_KEYS_TOTAL}, got {len(keys)}')

    # Neutral visual state; does not alter key geometry.
    for k in keys:
        if k.name != 'Basis':
            k.value = 0.0

    slots = list(obj.material_slots)
    poly_counts = Counter(p.material_index for p in mesh.polygons)
    mat_report = []
    textured_slots = []
    no_image_slots = []

    for i, slot in enumerate(slots):
        mat = slot.material
        imgs = linked_images(mat)
        if imgs:
            textured_slots.append(i)
        else:
            no_image_slots.append(i)
        mat_report.append({
            'index': i,
            'slotName': slot.name,
            'materialName': mat.name if mat else None,
            'polygonCount': int(poly_counts.get(i, 0)),
            'images': imgs,
            'usesNodes': bool(mat and mat.use_nodes),
        })

    # Dominant textured material, useful for diagnosing stray blank slots.
    dominant_textured = None
    if textured_slots:
        dominant_textured = max(textured_slots, key=lambda i: poly_counts.get(i, 0))

    active_uv = mesh.uv_layers.active
    if not active_uv:
        raise RuntimeError('No active UV layer on Female B mesh')
    uv_data = active_uv.data

    invalid_material_faces = []
    untextured_material_faces = []
    uv_outside_faces = []
    uv_degenerate_faces = []
    face_reasons = defaultdict(list)

    for p in mesh.polygons:
        mi = p.material_index
        if mi < 0 or mi >= len(slots) or slots[mi].material is None:
            invalid_material_faces.append(p.index)
            face_reasons[p.index].append('INVALID_MATERIAL')
        elif mi in no_image_slots:
            untextured_material_faces.append(p.index)
            face_reasons[p.index].append('NO_IMAGE_TEXTURE')

        coords = [uv_data[li].uv.copy() for li in p.loop_indices]
        if coords:
            if any((uv.x < -UV_MARGIN or uv.x > 1.0 + UV_MARGIN or
                    uv.y < -UV_MARGIN or uv.y > 1.0 + UV_MARGIN)
                   for uv in coords):
                uv_outside_faces.append(p.index)
                face_reasons[p.index].append('UV_OUTSIDE_0_1')
            if uv_poly_area(coords) <= EPS:
                uv_degenerate_faces.append(p.index)
                face_reasons[p.index].append('UV_ZERO_AREA')

    suspect = sorted(face_reasons)

    # Select suspect faces only. No geometry/material/UV modification.
    if obj.mode != 'OBJECT':
        try:
            bpy.ops.object.mode_set(mode='OBJECT')
        except Exception:
            pass
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    for p in mesh.polygons:
        p.select = (p.index in face_reasons)
    mesh.update()
    if suspect:
        try:
            bpy.ops.object.mode_set(mode='EDIT')
            bpy.context.tool_settings.mesh_select_mode = (False, False, True)
        except Exception:
            pass

    safe_reassign_candidates = []
    if dominant_textured is not None:
        safe_reassign_candidates = sorted(set(untextured_material_faces + invalid_material_faces))

    report = {
        'version': 'v189',
        'object': obj.name,
        'vertices': len(mesh.vertices),
        'shapeKeys': len(keys),
        'uvLayer': active_uv.name,
        'materialSlotCount': len(slots),
        'materials': mat_report,
        'dominantTexturedSlot': dominant_textured,
        'invalidMaterialFaces': len(invalid_material_faces),
        'untexturedMaterialFaces': len(untextured_material_faces),
        'uvOutsideFaces': len(uv_outside_faces),
        'uvDegenerateFaces': len(uv_degenerate_faces),
        'suspectFaceCount': len(suspect),
        'safeReassignCandidateFaceCount': len(safe_reassign_candidates),
        'suspectFaceIndices': suspect,
        'faceReasons': {str(k): v for k, v in sorted(face_reasons.items())},
        'status': 'REVIEW_REQUIRED' if suspect else 'PASS_MATERIAL_UV_QA',
        'notes': 'Diagnostic only. No material, UV, topology, vertex or Shape Key data changed.'
    }

    out_dir = output_folder()
    out_dir.mkdir(parents=True, exist_ok=True)
    report_path = out_dir / 'IronOath_Female_B_v14_MATERIAL_UV_QA.json'
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')

    # Make report visible inside Blender too.
    txt = bpy.data.texts.get('IRONOATH_V189_MATERIAL_UV_QA') or bpy.data.texts.new('IRONOATH_V189_MATERIAL_UV_QA')
    txt.clear(); txt.write(json.dumps(report, ensure_ascii=False, indent=2))

    print('IRONOATH V189 MATERIAL/UV AUDIT')
    print('Object:', obj.name)
    print('Material slots:', len(slots))
    for m in mat_report:
        print(f"  [{m['index']}] {m['materialName']} polys={m['polygonCount']} images={m['images']}")
    print('Invalid material faces:', len(invalid_material_faces))
    print('Untextured material faces:', len(untextured_material_faces))
    print('UV outside faces:', len(uv_outside_faces))
    print('UV zero-area faces:', len(uv_degenerate_faces))
    print('Suspect faces:', len(suspect))
    print('Report:', report_path)

    icon = 'CHECKMARK' if not suspect else 'ERROR'
    popup('IronOath Female B v189 — Material/UV QA', [
        f"Status: {report['status']}",
        f"Material slots: {len(slots)} | textured: {len(textured_slots)} | blank/no-image: {len(no_image_slots)}",
        f"Faces: invalid material {len(invalid_material_faces)} | no image {len(untextured_material_faces)}",
        f"UV: outside 0-1 {len(uv_outside_faces)} | zero-area {len(uv_degenerate_faces)}",
        f"Suspect selected faces: {len(suspect)}",
        f"Report: {report_path.name}",
        'No geometry/UV/material data was changed.'
    ], icon=icon)

if __name__ == '__main__':
    main()
