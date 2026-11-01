"""IronOath Female B V214.7 face audit and safe candidate pipeline.

Run in Blender 5.2.x:
  blender --background --factory-startup --python IO_FEMALE_B_FACE_POLISH_V214_7.py

Can also run with regular Python for source FBX binary audit only. In that mode
it writes QA JSON but never edits or exports geometry.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import shutil
import struct
import zlib
from collections import Counter
from pathlib import Path

import numpy as np

try:
    import bpy
    import bmesh
except ImportError:
    bpy = None
    bmesh = None

SCRIPT_DIR = Path(__file__).resolve().parent
SOURCE_SUFFIX = Path(
    "02_Animation/43_Jian_1H_Animation_Blockout_V204/GeneratorPackage/"
    "CharacterSource/FemaleB/"
    "IronOath_Female_B_v212_1P_FULL_CHARACTER_PRODUCTION_READY.fbx"
)
EXPECTED_SHA256 = "84315441f246f14b222a13789374f4b3f663b3be1c4bebcaeb55d1eb96b0ea1b"
EXPECTED_GIT_BLOB_SHA1 = "80907a004ade8c72ceb518b9b00dd08b307efd12"
EXPECTED_VERTEX_COUNT = 38012
EXPECTED_SHAPE_COUNT = 87
EXPECTED_BONE_COUNT = 61
BLENDER_VERSION = (5, 2)

FACE_MORPHS = [
    "Face_Width", "Face_Height", "Jaw_Width", "Jaw_Height", "Jaw_Angle",
    "Chin_Width", "Chin_Height", "Chin_Depth", "Cheeks_Width",
    "Cheeks_Height", "Temples_Width", "Eyes_Size", "Eyes_Spacing",
    "Eyes_Height", "Eyes_Tilt", "Eyes_Depth", "Brows_Height", "Brows_Width",
    "Nose_Overall", "Nose_Width", "Nose_Length", "Nose_Bridge", "Nose_Tip",
    "Mouth_Width", "Mouth_Height", "Lips_Fullness", "Upper_Lip_Fullness",
    "Lower_Lip_Fullness", "Ears_Size", "Ears_Length", "Ears_Angle",
    "Face_Asymmetry", "Upper_Lid", "Lower_Lid", "Nose_Projection",
    "Brows_Angle",
]
VISUAL_CHECKS = [
    "FRONT", "LEFT_3_4", "RIGHT_3_4", "LEFT_PROFILE", "RIGHT_PROFILE",
    "EYES_CLOSEUP", "LIPS_CLOSEUP", "LEFT_EAR", "RIGHT_EAR",
    "EYES_OPEN", "BLINK", "MOUTH_CLOSED", "MOUTH_OPEN", "SMILE",
]

# No blind face sculpt is enabled. Add only corrections reviewed against an
# actual Blender view and represented as low-count landmarks, not thousands
# of hand-entered vertex values. A correction translates a named feature group
# in local space and applies the same delta to Basis and every key block.
# With the current single joined mesh and no feature vertex groups, this list
# must remain empty until an artist-authored group/landmark map exists.
APPROVED_FEATURE_CORRECTIONS = []


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def git_blob_sha1(path: Path) -> str:
    h = hashlib.sha1()
    h.update(f"blob {path.stat().st_size}\0".encode("ascii"))
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def locate_source():
    override = os.environ.get("IRONOATH_PROJECT_ROOT")
    candidates = [Path(override).expanduser().resolve()] if override else []
    candidates.extend([SCRIPT_DIR, *SCRIPT_DIR.parents])
    seen = set()
    for base in candidates:
        if base in seen:
            continue
        seen.add(base)
        for root in (base, base / "build"):
            path = root / SOURCE_SUFFIX
            if path.is_file():
                return root, path
    raise FileNotFoundError(
        "Female B source not found. Expected build/02_Animation/... or "
        "02_Animation/... under the project root."
    )


class Node:
    __slots__ = ("name", "props", "children")

    def __init__(self, name, props=(), children=()):
        self.name, self.props, self.children = name, props, children


def read_prop(stream):
    kind = stream.read(1).decode("ascii")
    fixed = {"Y": ("h", 2), "C": ("?", 1), "I": ("i", 4),
             "F": ("f", 4), "D": ("d", 8), "L": ("q", 8)}
    if kind in fixed:
        fmt, size = fixed[kind]
        return kind, struct.unpack("<" + fmt, stream.read(size))[0]
    if kind in ("R", "S"):
        size = struct.unpack("<I", stream.read(4))[0]
        data = stream.read(size)
        return kind, data.decode("utf-8", "replace") if kind == "S" else data
    if kind in "fdlibc":
        count, encoding, size = struct.unpack("<III", stream.read(12))
        raw = stream.read(size)
        if encoding:
            raw = zlib.decompress(raw)
        dtype = {"f": "<f4", "d": "<f8", "l": "<i8", "i": "<i4",
                 "b": "i1", "c": "i1"}[kind]
        return kind, np.frombuffer(raw, dtype=dtype).copy()[:count]
    raise ValueError("Unsupported FBX property type: " + kind)


def read_node(stream, version):
    header_size = 25 if version >= 7500 else 13
    header = stream.read(header_size)
    if len(header) < header_size:
        return None
    if version >= 7500:
        end, prop_count, prop_bytes, name_len = struct.unpack("<QQQB", header)
    else:
        end, prop_count, prop_bytes, name_len = struct.unpack("<IIIB", header)
    if end == 0:
        return None
    name = stream.read(name_len).decode("utf-8", "replace")
    props = [read_prop(stream) for _ in range(prop_count)]
    children = []
    while stream.tell() < end - header_size:
        before = stream.tell()
        child = read_node(stream, version)
        if child is None:
            break
        children.append(child)
        if stream.tell() <= before:
            raise RuntimeError("FBX parser did not advance")
    stream.seek(end)
    return Node(name, props, children)


def parse_fbx(path):
    with path.open("rb") as f:
        header = f.read(23)
        if not header.startswith(b"Kaydara FBX Binary"):
            raise RuntimeError("Expected binary FBX source")
        version = struct.unpack("<I", f.read(4))[0]
        roots = []
        while True:
            node = read_node(f, version)
            if node is None:
                break
            roots.append(node)
    return version, roots


def child(node, name):
    return next((n for n in node.children if n.name == name), None)


def object_name(node):
    if len(node.props) > 1 and isinstance(node.props[1][1], str):
        return node.props[1][1].split("\0", 1)[0]
    return ""


def object_type(node):
    if len(node.props) > 2 and isinstance(node.props[2][1], str):
        return node.props[2][1].split("\0", 1)[0]
    return ""


def array_summary(parent, name):
    node = child(parent, name) if parent else None
    if not node or not node.props:
        return {"present": False}
    arr = np.asarray(node.props[0][1])
    return {
        "present": True, "count": int(arr.size),
        "finite": bool(np.isfinite(arr).all()) if arr.size else True,
        "min": float(arr.min()) if arr.size else None,
        "max": float(arr.max()) if arr.size else None,
    }


def binary_audit(source):
    version, roots = parse_fbx(source)
    objects = next(n for n in roots if n.name == "Objects")
    connections = next(n for n in roots if n.name == "Connections")
    items = objects.children
    geometries = [n for n in items if n.name == "Geometry"]
    mesh = next(n for n in geometries if object_type(n) == "Mesh")
    shapes = [n for n in geometries if object_type(n) == "Shape"]
    models = [n for n in items if n.name == "Model"]
    bones = [n for n in models if object_type(n) == "LimbNode"]
    material_names = [object_name(n) for n in items if n.name == "Material"]
    texture_names = [object_name(n) for n in items if n.name == "Texture"]
    video_names = [object_name(n) for n in items if n.name == "Video"]
    texture_files = []
    for texture in (n for n in items if n.name == "Texture"):
        filenames = {}
        for key in ("FileName", "RelativeFilename"):
            prop_node = child(texture, key)
            if prop_node and prop_node.props:
                filenames[key] = str(prop_node.props[0][1])
        relative = filenames.get("RelativeFilename") or filenames.get("FileName")
        texture_files.append({
            "name": object_name(texture), "paths": filenames,
            "relative_file_exists": bool(relative and (source.parent / relative).is_file()),
        })

    vertices = np.asarray(child(mesh, "Vertices").props[0][1], dtype=np.float64).reshape(-1, 3)
    raw_indices = np.asarray(child(mesh, "PolygonVertexIndex").props[0][1], dtype=np.int64)
    polygons, current = [], []
    for value in raw_indices:
        current.append(int(-value - 1 if value < 0 else value))
        if value < 0:
            polygons.append(current)
            current = []
    edge_uses = Counter()
    referenced = set()
    for polygon in polygons:
        referenced.update(polygon)
        for a, b in zip(polygon, polygon[1:] + polygon[:1]):
            edge_uses[tuple(sorted((a, b)))] += 1
    edge_lengths = np.array([
        np.linalg.norm(vertices[a] - vertices[b]) for a, b in edge_uses
    ], dtype=np.float64)
    component_parent = list(range(len(vertices)))

    def component_find(index):
        while component_parent[index] != index:
            component_parent[index] = component_parent[component_parent[index]]
            index = component_parent[index]
        return index

    for a, b in edge_uses:
        root_a, root_b = component_find(a), component_find(b)
        if root_a != root_b:
            component_parent[root_b] = root_a
    component_vertices = {}
    for index in range(len(vertices)):
        component_vertices.setdefault(component_find(index), []).append(index)
    component_summary = []
    for indices in component_vertices.values():
        points = vertices[indices]
        component_summary.append({
            "vertices": len(indices), "bounds_min": points.min(axis=0).tolist(),
            "bounds_max": points.max(axis=0).tolist(),
        })
    component_summary.sort(key=lambda item: item["vertices"], reverse=True)

    uv_layers = []
    for layer in (n for n in mesh.children if n.name == "LayerElementUV"):
        uv_layers.append({
            "name": child(layer, "Name").props[0][1]
            if child(layer, "Name") else "",
            "uv": array_summary(layer, "UV"),
            "indices": array_summary(layer, "UVIndex"),
            "mapping": child(layer, "MappingInformationType").props[0][1]
            if child(layer, "MappingInformationType") else None,
            "reference": child(layer, "ReferenceInformationType").props[0][1]
            if child(layer, "ReferenceInformationType") else None,
        })

    model_by_id = {int(n.props[0][1]): n for n in models}
    parent_by_id = {}
    for link in connections.children:
        if len(link.props) >= 3 and link.props[0][1] == "OO":
            child_id, parent_id = int(link.props[1][1]), int(link.props[2][1])
            if child_id in model_by_id and parent_id in model_by_id:
                parent_by_id[child_id] = parent_id
    skeleton = {
        object_name(b): (
            object_name(model_by_id[parent_by_id[int(b.props[0][1])]])
            if int(b.props[0][1]) in parent_by_id else None
        ) for b in bones
    }
    morph_names = [object_name(s) for s in shapes]
    morph_metrics = {}
    for shape in shapes:
        indices_node, deltas_node = child(shape, "Indexes"), child(shape, "Vertices")
        indices = np.asarray(indices_node.props[0][1], dtype=np.int64) if indices_node else np.array([])
        deltas = np.asarray(deltas_node.props[0][1], dtype=np.float64).reshape(-1, 3) \
            if deltas_node else np.zeros((0, 3), dtype=np.float64)
        morph_metrics[object_name(shape)] = {
            "affected_vertex_count": int(len(indices)),
            "indices_valid": bool(len(indices) == len(deltas)
                                   and (len(indices) == 0 or
                                        (indices.min() >= 0 and indices.max() < len(vertices)))),
            "deltas_finite": bool(np.isfinite(deltas).all()),
            "max_delta_length": float(np.linalg.norm(deltas, axis=1).max())
            if len(deltas) else 0.0,
        }
    face_names = [name for name in FACE_MORPHS if name in morph_names]
    all_object_names = [object_name(n) for n in items if n.name in ("Model", "Geometry")]
    separate_eye_objects = [
        name for name in all_object_names
        if any(token in name.lower() for token in
               ("eyeball", "sclera", "iris", "pupil", "cornea", "eyelash", "eyebrow"))
    ]
    normals_node = child(mesh, "LayerElementNormal")
    normal_values = array_summary(normals_node, "Normals")
    cluster_count = sum(
        1 for n in items
        if n.name == "Deformer" and object_type(n) == "Cluster"
    )
    skin_sum = np.zeros(len(vertices), dtype=np.float64)
    skin_influence_count = np.zeros(len(vertices), dtype=np.int32)
    for cluster in (n for n in items
                    if n.name == "Deformer" and object_type(n) == "Cluster"):
        index_node, weight_node = child(cluster, "Indexes"), child(cluster, "Weights")
        if not index_node or not weight_node:
            continue
        indices = np.asarray(index_node.props[0][1], dtype=np.int64)
        weights = np.asarray(weight_node.props[0][1], dtype=np.float64)
        if len(indices) != len(weights) or (len(indices) and
                (indices.min() < 0 or indices.max() >= len(vertices))):
            raise RuntimeError("Skin cluster has invalid vertex indices/weights")
        np.add.at(skin_sum, indices, weights)
        np.add.at(skin_influence_count, indices, 1)
    return {
        "fbx_version": version,
        "object_counts": {
            "geometry_total": len(geometries), "mesh_geometry": 1,
            "shape_geometry": len(shapes), "model_total": len(models),
            "limb_bones": len(bones), "skin_clusters": cluster_count,
            "materials": len(material_names), "textures": len(texture_names),
            "videos": len(video_names),
        },
        "mesh": {
            "name": object_name(mesh), "vertices": int(len(vertices)),
            "polygons": int(len(polygons)),
            "polygon_vertex_indices": int(len(raw_indices)),
            "triangles_if_fan_triangulated": int(sum(len(p) - 2 for p in polygons)),
            "edges": len(edge_uses),
            "connected_component_count": len(component_summary),
            "connected_components": component_summary,
            "loose_vertices": int(len(vertices) - len(referenced)),
            "duplicate_position_groups_1e-6": int(
                (np.unique(np.round(vertices / 1e-6).astype(np.int64),
                           axis=0, return_counts=True)[1] > 1).sum()
            ),
            "boundary_edges": sum(1 for used in edge_uses.values() if used == 1),
            "edges_used_by_more_than_two_polygons": sum(
                1 for used in edge_uses.values() if used > 2
            ),
            "zero_length_edges": int((edge_lengths < 1e-12).sum()),
            "bounds_min": vertices.min(axis=0).tolist(),
            "bounds_max": vertices.max(axis=0).tolist(),
            "uv_layers": uv_layers,
            "normal_values": normal_values,
        },
        "morphs": {
            "count": len(morph_names), "unique": len(set(morph_names)) == len(morph_names),
            "names": morph_names, "facial_names": face_names,
            "per_morph_metrics": morph_metrics,
            "blink_or_eye_close_names": [
                name for name in morph_names
                if any(token in name.lower() for token in ("blink", "eyeclose", "closeeye"))
            ],
        },
        "skeleton": {"count": len(bones), "parent_by_bone": skeleton,
                     "facial_bones": [name for name in skeleton
                                      if any(k in name.lower() for k in
                                             ("eye", "jaw", "face", "lid", "brow"))]},
        "skin_weights": {
            "all_weights_finite": bool(np.isfinite(skin_sum).all()),
            "zero_weight_vertices": int((skin_sum <= 1e-8).sum()),
            "vertices_outside_unit_sum_tolerance_0_001": int(
                ((skin_sum < 0.999) | (skin_sum > 1.001)).sum()
            ),
            "minimum_vertex_weight_sum": float(skin_sum.min()),
            "maximum_vertex_weight_sum": float(skin_sum.max()),
            "max_influences_per_vertex": int(skin_influence_count.max()),
        },
        "materials": material_names,
        "textures": texture_names,
        "texture_files": texture_files,
        "separate_eye_related_objects": separate_eye_objects,
    }


def blender_snapshot(objects):
    meshes = [obj for obj in objects if obj.type == "MESH"]
    arms = [obj for obj in objects if obj.type == "ARMATURE"]
    mesh_data = {}
    for obj in meshes:
        keys = list(obj.data.shape_keys.key_blocks) if obj.data.shape_keys else []
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        try:
            topo = {
                "loose_vertices": sum(v.is_wire for v in bm.verts),
                "non_manifold_edges": sum(not e.is_manifold for e in bm.edges),
                "duplicate_vertex_candidates_1e-6": len(
                    bmesh.ops.find_doubles(bm, verts=list(bm.verts), dist=1e-6)
                    .get("targetmap", {})
                ),
            }
        finally:
            bm.free()
        mesh_data[obj.name] = {
            "vertices": len(obj.data.vertices), "edges": len(obj.data.edges),
            "polygons": len(obj.data.polygons),
            "shape_key_names": [k.name for k in keys],
            "shape_key_count_including_basis": len(keys),
            "uv_layers": [uv.name for uv in obj.data.uv_layers],
            "material_slots": [slot.material.name if slot.material else None
                               for slot in obj.material_slots],
            "vertex_groups": [group.name for group in obj.vertex_groups],
            "topology": topo,
        }
    skeleton = {}
    for arm in arms:
        skeleton[arm.name] = [
            {"name": bone.name, "parent": bone.parent.name if bone.parent else None,
             "deform": bool(bone.use_deform)}
            for bone in arm.data.bones
        ]
    return {"objects": [obj.name for obj in objects], "meshes": mesh_data,
            "armatures": skeleton}


def apply_feature_corrections(objects):
    if not APPROVED_FEATURE_CORRECTIONS:
        return []
    by_name = {obj.name: obj for obj in objects}
    applied = []
    for correction in APPROVED_FEATURE_CORRECTIONS:
        required = {"object", "vertex_indices", "delta_local", "feature",
                    "visual_review_id"}
        if not required.issubset(correction):
            raise RuntimeError("Correction profile is missing its review record")
        obj = by_name.get(correction["object"])
        if not obj or obj.type != "MESH" or not obj.data.shape_keys:
            raise RuntimeError("Correction mesh or shape keys not found")
        indices = [int(i) for i in correction["vertex_indices"]]
        delta = tuple(float(v) for v in correction["delta_local"])
        if len(delta) != 3 or any(not math.isfinite(v) for v in delta):
            raise RuntimeError("Correction delta must be three finite values")
        if not indices or any(i < 0 or i >= len(obj.data.vertices) for i in indices):
            raise RuntimeError("Correction vertex list is invalid")
        for key in obj.data.shape_keys.key_blocks:
            for index in indices:
                co = key.data[index].co
                key.data[index].co = (co.x + delta[0], co.y + delta[1], co.z + delta[2])
        applied.append({"feature": correction["feature"], "vertices": len(indices),
                        "visual_review_id": correction["visual_review_id"]})
    return applied


def run_blender(root, source, source_audit):
    if tuple(bpy.app.version[:2]) != BLENDER_VERSION:
        raise RuntimeError("This pipeline requires Blender 5.2.x; got " + bpy.app.version_string)
    actual_sha = sha256_file(source)
    actual_git = git_blob_sha1(source)
    if actual_sha != EXPECTED_SHA256 or actual_git != EXPECTED_GIT_BLOB_SHA1:
        raise RuntimeError("Source hash differs from audited V214.5 Female B; stop.")

    out_dir = SCRIPT_DIR / "Generated"
    backup_dir = out_dir / "SourceBackup"
    qa_dir = SCRIPT_DIR / "QA"
    backup_dir.mkdir(parents=True, exist_ok=True)
    qa_dir.mkdir(parents=True, exist_ok=True)
    backup = backup_dir / source.name
    shutil.copy2(source, backup)
    if sha256_file(backup) != actual_sha:
        raise RuntimeError("Source FBX backup hash mismatch")

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(source), use_anim=False,
                             use_custom_normals=True, use_image_search=True,
                             automatic_bone_orientation=False)
    objects = list(bpy.context.scene.objects)
    if not any(o.type == "MESH" for o in objects):
        raise RuntimeError("FBX import did not produce a mesh")
    if not any(o.type == "ARMATURE" for o in objects):
        raise RuntimeError("FBX import did not produce an armature")

    before = blender_snapshot(objects)
    before_mesh = {name: (data["vertices"], data["shape_key_names"])
                   for name, data in before["meshes"].items()}
    before_skeleton = before["armatures"]
    before_materials = {name: data["material_slots"]
                        for name, data in before["meshes"].items()}

    backup_blend = out_dir / "IronOath_Female_B_v214_7_FACE_SOURCE_BACKUP.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(backup_blend))
    applied = apply_feature_corrections(objects)
    after = blender_snapshot(objects)

    if {name: (data["vertices"], data["shape_key_names"])
        for name, data in after["meshes"].items()} != before_mesh:
        raise RuntimeError("Vertex count or morph list changed; candidate blocked")
    if after["armatures"] != before_skeleton:
        raise RuntimeError("Skeleton hierarchy changed; candidate blocked")
    if {name: data["material_slots"] for name, data in after["meshes"].items()} != before_materials:
        raise RuntimeError("Material slots changed; candidate blocked")

    # Candidate outputs are emitted for inspection even when the correction
    # list is empty. QA explicitly records whether geometry changed.
    blend_path = out_dir / "IronOath_Female_B_v214_7_FACE_POLISH_CANDIDATE.blend"
    fbx_path = out_dir / "IronOath_Female_B_v214_7_FACE_POLISH_CANDIDATE.fbx"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = next(o for o in objects if o.type == "ARMATURE")
    bpy.ops.export_scene.fbx(
        filepath=str(fbx_path), use_selection=True,
        object_types={"MESH", "ARMATURE", "EMPTY"}, add_leaf_bones=False,
        bake_anim=False, use_mesh_modifiers=False, use_custom_props=True,
    )

    textures, missing = [], []
    for image in bpy.data.images:
        if image.source in {"GENERATED", "VIEWER"}:
            continue
        resolved = bpy.path.abspath(image.filepath) if image.filepath else ""
        exists = bool(image.packed_file) or (bool(resolved) and Path(resolved).is_file())
        textures.append({"name": image.name, "path": image.filepath,
                         "exists": exists, "packed": bool(image.packed_file)})
        if not exists:
            missing.append(image.name)

    qa = {
        "version": "V214.7",
        "source_path": str(source.relative_to(root)),
        "source_sha256": actual_sha, "source_git_blob_sha1": actual_git,
        "source_bytes": source.stat().st_size,
        "blender_version": bpy.app.version_string,
        "binary_fbx_audit": source_audit,
        "blender_import_snapshot_before": before,
        "blender_import_snapshot_after": after,
        "source_backup": str(backup),
        "blend_backup": str(backup_blend),
        "candidate_blend": str(blend_path),
        "candidate_fbx": str(fbx_path),
        "approved_feature_corrections": applied,
        "geometry_changed": bool(applied),
        "textures": textures, "missing_textures": missing,
        "visual_checkpoints": {name: "VISUAL_QA_REQUIRED" for name in VISUAL_CHECKS},
        "ue58_import": "NOT RUN", "pie": "NOT RUN",
        "status": "CANDIDATE_REQUIRES_VISUAL_REVIEW" if applied
                  else "NO_FACE_GEOMETRY_CORRECTIONS; VISUAL_REVIEW_REQUIRED",
    }
    qa_dir.mkdir(parents=True, exist_ok=True)
    (qa_dir / "FEMALE_B_FACE_POLISH_QA_V214_7.json").write_text(
        json.dumps(qa, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("V214.7 candidate files saved:", blend_path, fbx_path)
    print("geometry_changed =", bool(applied), "| visual review remains required")


def main():
    root, source = locate_source()
    if sha256_file(source) != EXPECTED_SHA256:
        raise RuntimeError("FBX SHA-256 does not match the audited V214.5 source")
    audit = binary_audit(source)
    qa_dir = SCRIPT_DIR / "QA"
    qa_dir.mkdir(parents=True, exist_ok=True)
    if root.name == "build" and (root.parent / "build").is_dir():
        source_display_path = str(Path("build") / source.relative_to(root))
    else:
        source_display_path = str(source.relative_to(root))
    offline_qa = {
        "version": "V214.7", "source_path": source_display_path,
        "source_bytes": source.stat().st_size,
        "source_sha256": sha256_file(source),
        "source_git_blob_sha1": git_blob_sha1(source),
        "binary_fbx_audit": audit,
        "blender": "NOT AVAILABLE" if bpy is None else "AVAILABLE",
        "blender_import": "NOT RUN", "geometry_changed": False,
        "candidate_blend": "NOT GENERATED",
        "candidate_fbx": "NOT GENERATED",
        "visual_checkpoints": {name: "VISUAL_QA_REQUIRED" for name in VISUAL_CHECKS},
        "status": "BINARY_AUDIT_ONLY; NO_FACE_GEOMETRY_CHANGED",
    }
    if bpy is None:
        (qa_dir / "FEMALE_B_FACE_POLISH_QA_V214_7.json").write_text(
            json.dumps(offline_qa, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({
            "source": str(source), "vertices": audit["mesh"]["vertices"],
            "bones": audit["skeleton"]["count"], "morphs": audit["morphs"]["count"],
            "qa": str(qa_dir / "FEMALE_B_FACE_POLISH_QA_V214_7.json"),
            "mode": "BINARY_AUDIT_ONLY_NO_BLENDER",
        }, ensure_ascii=False))
        return
    run_blender(root, source, audit)


if __name__ == "__main__":
    main()

