# IronOath Female B v212.1F6 — LOCAL FACE STRUCTURAL CLEANUP
# Blender 4.x / 5.x
# Requires approved v212.1F5.
# Conservative structural pass: local smooth shading + tiny low-curvature relaxation.
# Topology, skeleton, skin weights, material graph and morph DELTAS are preserved.

import bpy
from mathutils import Vector
from collections import deque
import math

VERSION = "v212.1F6"
REQUIRES = "v212.1F5"
EXPECTED_VERTICES = 38012
EXPECTED_MORPHS = 87
BACKUP_COLLECTION = "_IO_BACKUP_v212_1F6"
REPORT_TEXT = "IO_V212_1F6_STRUCTURAL_CLEANUP_REPORT.txt"
GROUP_NAME = "IO_F6_FACE_STRUCTURAL_REGION"

# Conservative tuning. Ratios are relative to the main body's vertical extent.
REGION_START = 0.84      # begin above lower head/jaw region
REGION_FULL = 0.92       # full influence near upper face / forehead
MAX_RELAX_STRENGTH = 0.060
CURVATURE_CUTOFF = 0.16  # high-curvature features are protected
MAX_DISPLACEMENT_FRAC = 0.00030  # <= 0.03% of body height per vertex (~sub-mm at human scale)
MIN_VALENCE = 4


def log(lines, msg):
    lines.append(str(msg))
    print(f"[IronOath {VERSION}]", msg)


def smoothstep01(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3.0 - 2.0 * x)


def find_target(lines):
    candidates = []
    for o in bpy.context.scene.objects:
        if o.type != 'MESH':
            continue
        if len(o.data.vertices) != EXPECTED_VERTICES:
            continue
        if o.get("IronOath_PolishVersion") == REQUIRES:
            candidates.append(o)

    active = bpy.context.view_layer.objects.active
    if active in candidates:
        log(lines, f"Target verified (active F5): {active.name}")
        return active
    if len(candidates) == 1:
        log(lines, f"Target verified (unique F5): {candidates[0].name}")
        return candidates[0]
    if not candidates:
        raise RuntimeError("Не найден Female B v212.1F5. F6 запускается только поверх подтвержденного F5.")
    raise RuntimeError("Найдено несколько Female B v212.1F5. Выделите рабочий Mesh и запустите F6 снова.")


def ensure_object_mode(obj):
    if bpy.context.object and bpy.context.object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)


def ensure_backup(obj, lines):
    coll = bpy.data.collections.get(BACKUP_COLLECTION)
    if coll is None:
        coll = bpy.data.collections.new(BACKUP_COLLECTION)
        bpy.context.scene.collection.children.link(coll)
    name = obj.name + "__BACKUP_PRE_" + VERSION.replace('.', '_')
    existing = bpy.data.objects.get(name)
    if existing:
        log(lines, f"Backup уже существует: {existing.name}")
        return existing
    dup = obj.copy()
    dup.data = obj.data.copy()
    dup.name = name
    coll.objects.link(dup)
    dup.hide_set(True)
    dup.hide_render = True
    log(lines, f"Создан скрытый backup: {dup.name}")
    return dup


def build_adjacency(mesh):
    adj = [set() for _ in mesh.vertices]
    for e in mesh.edges:
        a, b = e.vertices
        adj[a].add(b)
        adj[b].add(a)
    return adj


def connected_components(adj):
    seen = bytearray(len(adj))
    comps = []
    for start in range(len(adj)):
        if seen[start]:
            continue
        q = [start]
        seen[start] = 1
        comp = []
        while q:
            v = q.pop()
            comp.append(v)
            for n in adj[v]:
                if not seen[n]:
                    seen[n] = 1
                    q.append(n)
        comps.append(comp)
    comps.sort(key=len, reverse=True)
    return comps


def detect_vertical_axis(coords, indices):
    spans = []
    for axis in range(3):
        vals = [coords[i][axis] for i in indices]
        spans.append(max(vals) - min(vals))
    axis = max(range(3), key=lambda a: spans[a])
    return axis, spans


def build_region(mesh, adj, main_comp, lines):
    coords = [Vector(v.co) for v in mesh.vertices]
    axis, spans = detect_vertical_axis(coords, main_comp)
    vals = [coords[i][axis] for i in main_comp]
    vmin, vmax = min(vals), max(vals)
    height = max(vmax - vmin, 1e-9)

    region_weights = {}
    candidates = []
    main_set = set(main_comp)

    for i in main_comp:
        h = (coords[i][axis] - vmin) / height
        if h < REGION_START:
            continue
        nbrs = [n for n in adj[i] if n in main_set]
        if len(nbrs) < MIN_VALENCE:
            continue
        candidates.append((i, h, nbrs))

    # Curvature-aware weight: protect nose/lips/eyelid/ear creases and silhouette features.
    for i, h, nbrs in candidates:
        co = coords[i]
        avg = Vector((0.0, 0.0, 0.0))
        mean_edge = 0.0
        for n in nbrs:
            avg += coords[n]
            mean_edge += (coords[n] - co).length
        avg /= len(nbrs)
        mean_edge /= len(nbrs)
        if mean_edge <= 1e-12:
            continue
        lap = avg - co
        curvature = lap.length / mean_edge
        flat_weight = max(0.0, min(1.0, (CURVATURE_CUTOFF - curvature) / CURVATURE_CUTOFF))
        height_weight = smoothstep01((h - REGION_START) / max(REGION_FULL - REGION_START, 1e-9))
        w = height_weight * flat_weight
        if w > 0.015:
            region_weights[i] = w

    log(lines, f"Main connected component: {len(main_comp)} vertices")
    log(lines, f"Vertical axis: {'XYZ'[axis]} | main body span={height:.6f}")
    log(lines, f"F6 region: {len(region_weights)} weighted vertices (start={REGION_START:.2f}, full={REGION_FULL:.2f})")
    return coords, adj, main_set, region_weights, axis, height


def create_vertex_group(obj, weights, lines):
    old = obj.vertex_groups.get(GROUP_NAME)
    if old:
        obj.vertex_groups.remove(old)
    vg = obj.vertex_groups.new(name=GROUP_NAME)
    for i, w in weights.items():
        vg.add([i], float(w), 'REPLACE')
    log(lines, f"Vertex group создан: {GROUP_NAME} ({len(weights)} vertices)")
    return vg


def local_smooth_shading(mesh, main_set, weights, lines):
    region = set(weights)
    changed = 0
    considered = 0
    for p in mesh.polygons:
        verts = p.vertices
        # Only polygons belonging fully to the main body component and mostly inside F6 region.
        if not all(v in main_set for v in verts):
            continue
        hit = sum(1 for v in verts if v in region)
        if hit < max(2, math.ceil(len(verts) * 0.5)):
            continue
        considered += 1
        if not p.use_smooth:
            p.use_smooth = True
            changed += 1
    log(lines, f"Local smooth shading: considered={considered}, newly-smoothed={changed} polygons")
    return changed


def compute_relax_deltas(coords, adj, main_set, weights, height):
    deltas = {}
    max_disp = MAX_DISPLACEMENT_FRAC * height
    for i, w in weights.items():
        nbrs = [n for n in adj[i] if n in main_set]
        if len(nbrs) < MIN_VALENCE:
            continue
        co = coords[i]
        avg = Vector((0.0, 0.0, 0.0))
        for n in nbrs:
            avg += coords[n]
        avg /= len(nbrs)
        lap = avg - co
        d = lap * (MAX_RELAX_STRENGTH * w)
        if d.length > max_disp and d.length > 1e-12:
            d *= (max_disp / d.length)
        if d.length > height * 1e-8:
            deltas[i] = d
    return deltas


def apply_deltas_preserve_morphs(obj, deltas, lines):
    mesh = obj.data
    sk = mesh.shape_keys
    key_blocks = list(sk.key_blocks) if sk else []

    if sk and len(key_blocks) != EXPECTED_MORPHS + 1:
        # +1 Basis. Do not abort solely on count because some importers can represent basis differently,
        # but report it prominently.
        log(lines, f"WARNING: shape key blocks={len(key_blocks)} (expected ~{EXPECTED_MORPHS + 1} incl. Basis)")

    # Apply exactly the same delta to Basis/current mesh and every morph key.
    # Therefore each morph's relative displacement is preserved.
    if sk:
        for kb in key_blocks:
            for i, d in deltas.items():
                kb.data[i].co += d
    else:
        for i, d in deltas.items():
            mesh.vertices[i].co += d

    mesh.update()
    if deltas:
        lengths = [d.length for d in deltas.values()]
        log(lines, f"Geometry relaxation: vertices={len(deltas)}, mean_delta={sum(lengths)/len(lengths):.8f}, max_delta={max(lengths):.8f}")
    else:
        log(lines, "Geometry relaxation: 0 vertices changed (safety filters rejected all candidates).")
    return len(deltas)


def main():
    lines = [
        f"IronOath Female B {VERSION} LOCAL FACE STRUCTURAL CLEANUP",
        f"Requires: {REQUIRES}",
        "Topology/bone weights/material graph: PRESERVED",
        "Morph deltas: PRESERVED by applying identical delta to every shape key",
        "Scope: main body component, upper-head region, low-curvature vertices only",
        "",
    ]

    obj = find_target(lines)
    ensure_object_mode(obj)
    backup = ensure_backup(obj, lines)

    mesh = obj.data
    adj = build_adjacency(mesh)
    comps = connected_components(adj)
    if not comps:
        raise RuntimeError("Не удалось определить connected components mesh.")
    main_comp = comps[0]
    if len(main_comp) < 10000:
        raise RuntimeError(f"Самый большой component слишком мал ({len(main_comp)} vertices); F6 остановлен для безопасности.")

    coords, adj, main_set, weights, axis, height = build_region(mesh, adj, main_comp, lines)
    if len(weights) < 100:
        raise RuntimeError(f"F6 region слишком мала ({len(weights)} vertices); скрипт остановлен для безопасности.")

    create_vertex_group(obj, weights, lines)
    smooth_changed = local_smooth_shading(mesh, main_set, weights, lines)
    deltas = compute_relax_deltas(coords, adj, main_set, weights, height)
    relaxed = apply_deltas_preserve_morphs(obj, deltas, lines)

    obj["IronOath_PolishVersion"] = VERSION
    obj["IronOath_PolishScope"] = "local-face-structural-cleanup; local smooth shading + tiny low-curvature relaxation; morph deltas preserved"
    obj["IronOath_F6_RegionVertices"] = int(len(weights))
    obj["IronOath_F6_RelaxedVertices"] = int(relaxed)
    obj["IronOath_F6_SmoothPolygons"] = int(smooth_changed)

    text = bpy.data.texts.get(REPORT_TEXT) or bpy.data.texts.new(REPORT_TEXT)
    text.clear()
    text.write("\n".join(lines) + "\n")

    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    print("\n" + "=" * 72)
    print(f"IronOath {VERSION} STRUCTURAL CLEANUP COMPLETE")
    print("Backup:", backup.name)
    print("Vertex Group:", GROUP_NAME)
    print("Report Text:", REPORT_TEXT)
    print("Inspect face front + both 45-degree views before saving/exporting.")
    print("=" * 72)


if __name__ == "__main__":
    main()
