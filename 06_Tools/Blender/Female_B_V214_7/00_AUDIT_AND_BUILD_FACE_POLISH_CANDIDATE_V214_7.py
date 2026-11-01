"""IronOath Female B V214.7 safe audit / candidate builder.

Run only in Blender 5.2.x background mode against a clean scene:
  blender --background --factory-startup --python <this file>

Default mode is audit-only. No mesh, shape key, material, UV, vertex order,
skin weight, or armature data is edited. Candidate FBX export is gated behind
an explicit, visually approved list of same-topology vertex deltas.
"""
from __future__ import annotations

import bpy
import bmesh
import hashlib
import json
import math
import re
import shutil
from collections import Counter
from pathlib import Path


SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parents[2]
SOURCE_REL = Path("02_Animation/43_Jian_1H_Animation_Blockout_V204/GeneratorPackage/CharacterSource/FemaleB/IronOath_Female_B_v212_1P_FULL_CHARACTER_PRODUCTION_READY.fbx")
EXPECTED_GIT_BLOB_SHA1 = "80907a004ade8c72ceb518b9b00dd08b307efd12"
BLENDER_MAJOR_MINOR = (5, 2)

# Keep empty until a human has inspected the source and approved exact
# same-topology vertex corrections. Do not infer correction deltas from a
# previous V212 face patch.
APPROVED_CORRECTIONS = []
# Example record, intentionally not active:
# {"object": "Head", "vertex": 123, "delta_local": [0.0, 0.0, 0.0],
#  "reason": "...", "visual_reference": "...",
#  "approved_by": "artist_visual_review"}

REQUIRED_VISUAL_CHECKS = [
    "FRONT", "LEFT_3_4", "RIGHT_3_4", "LEFT_PROFILE", "RIGHT_PROFILE",
    "EYES_CLOSEUP", "LIPS_CLOSEUP", "LEFT_EAR", "RIGHT_EAR",
    "EYES_OPEN", "BLINK", "MOUTH_CLOSED", "MOUTH_OPEN", "SMILE",
]
MORPH_GROUP_PATTERNS = {
    "blink": r"blink|close.?eye|eye.?close",
    "eyes": r"eye|look|gaze|lid",
    "brows": r"brow",
    "jaw": r"jaw",
    "mouth_open": r"mouth.?open|open.?mouth|jaw.?open",
    "smile": r"smile|grin",
    "frown": r"frown|sad|angry",
    "lips": r"lip|mouth|pucker|phoneme|viseme",
    "cheeks": r"cheek",
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def git_blob_sha1(path: Path) -> str:
    size = path.stat().st_size
    digest = hashlib.sha1()
    digest.update(f"blob {size}\0".encode("ascii"))
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def mesh_snapshot(objects):
    result = {}
    for obj in objects:
        if obj.type != "MESH":
            continue
        keys = []
        if obj.data.shape_keys:
            keys = [block.name for block in obj.data.shape_keys.key_blocks]
        result[obj.name] = {
            "vertices": len(obj.data.vertices),
            "edges": len(obj.data.edges),
            "polygons": len(obj.data.polygons),
            "shape_key_names_including_basis": keys,
            "uv_layer_names": [uv.name for uv in obj.data.uv_layers],
            "material_slots": [slot.material.name if slot.material else None for slot in obj.material_slots],
            "vertex_group_names": [group.name for group in obj.vertex_groups],
        }
    return result


def skeleton_snapshot(objects):
    armatures = [obj for obj in objects if obj.type == "ARMATURE"]
    result = {}
    for obj in armatures:
        result[obj.name] = [
            {"name": bone.name, "parent": bone.parent.name if bone.parent else None,
             "deform": bool(bone.use_deform)}
            for bone in obj.data.bones
        ]
    return result


def topology_metrics(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    try:
        duplicate_map = bmesh.ops.find_doubles(bm, verts=list(bm.verts), dist=1e-6).get("targetmap", {})
        return {
            "duplicate_vertex_candidates_at_1e-6": len(duplicate_map),
            "loose_vertices": sum(1 for vert in bm.verts if vert.is_wire),
            "non_manifold_edges": sum(1 for edge in bm.edges if not edge.is_manifold),
            "zero_length_face_normals": sum(1 for poly in obj.data.polygons if poly.normal.length < 1e-8),
        }
    finally:
        bm.free()


def collect_texture_status():
    entries, missing = [], []
    for image in bpy.data.images:
        if image.source in {"GENERATED", "VIEWER"}:
            continue
        path = bpy.path.abspath(image.filepath) if image.filepath else ""
        packed = bool(image.packed_file)
        exists = packed or (bool(path) and Path(path).exists())
        record = {"name": image.name, "filepath": image.filepath, "resolved_path": path,
                  "packed": packed, "exists": exists}
        entries.append(record)
        if not exists:
            missing.append(image.name)
    return entries, missing


def audit_scene(imported_objects, before_mesh, before_skeleton):
    meshes = [obj for obj in imported_objects if obj.type == "MESH"]
    armatures = [obj for obj in imported_objects if obj.type == "ARMATURE"]
    topology = {obj.name: topology_metrics(obj) for obj in meshes}
    textures, missing_textures = collect_texture_status()
    dupes = [name for name, n in Counter(re.sub(r"\.\d{3}$", "", obj.name)
                                            for obj in imported_objects).items() if n > 1]
    shape_groups = {group: [] for group in MORPH_GROUP_PATTERNS}
    all_key_names = []
    for obj in meshes:
        if obj.data.shape_keys:
            all_key_names.extend(block.name for block in obj.data.shape_keys.key_blocks[1:])
    for group, pattern in MORPH_GROUP_PATTERNS.items():
        rx = re.compile(pattern, re.IGNORECASE)
        shape_groups[group] = [name for name in all_key_names if rx.search(name)]
    scales = {obj.name: list(obj.scale) for obj in imported_objects}
    invalid_scales = [name for name, values in scales.items()
                      if any(not math.isfinite(v) or v <= 1e-8 for v in values)]
    eye_named = [obj.name for obj in imported_objects
                 if obj.type == "MESH" and re.search(r"eye|eyeball|sclera|iris|cornea|lid", obj.name, re.I)]
    return {
        "object_count": len(imported_objects),
        "mesh_object_count": len(meshes),
        "armature_count": len(armatures),
        "mesh_metrics": {name: {"vertices": data["vertices"], "edges": data["edges"],
                                "polygons": data["polygons"]} for name, data in before_mesh.items()},
        "mesh_topology": topology,
        "skeleton": before_skeleton,
        "bone_count_by_armature": {name: len(bones) for name, bones in before_skeleton.items()},
        "shape_keys_by_mesh": {name: data["shape_key_names_including_basis"] for name, data in before_mesh.items()},
        "shape_key_count_by_mesh_including_basis": {
            name: len(data["shape_key_names_including_basis"]) for name, data in before_mesh.items()},
        "facial_morph_mapping": shape_groups,
        "materials": sorted({slot.material.name for obj in meshes for slot in obj.material_slots if slot.material}),
        "material_count": len({slot.material.name for obj in meshes for slot in obj.material_slots if slot.material}),
        "textures": textures,
        "missing_textures": missing_textures,
        "duplicate_object_base_names": dupes,
        "invalid_scales": invalid_scales,
        "eye_related_mesh_names": eye_named,
        "eye_L_R_symmetry": "VISUAL_QA_REQUIRED; imported object names alone cannot establish eye landmarks or mirror axis",
        "eyelid_eyeball_proximity": "VISUAL_QA_REQUIRED",
        "lip_seam_distance": "VISUAL_QA_REQUIRED",
        "ear_head_proximity": "VISUAL_QA_REQUIRED",
        "head_neck_seam": "VISUAL_QA_REQUIRED",
        "normals_orientation": "VISUAL_QA_REQUIRED; no normals were recalculated",
    }


def apply_approved_corrections(imported_objects):
    if not APPROVED_CORRECTIONS:
        return 0
    by_name = {obj.name: obj for obj in imported_objects}
    applied = 0
    for correction in APPROVED_CORRECTIONS:
        required = {"object", "vertex", "delta_local", "reason", "visual_reference", "approved_by"}
        if not required.issubset(correction) or correction["approved_by"] != "artist_visual_review":
            raise RuntimeError("Correction record lacks explicit visual approval and evidence")
        obj = by_name.get(correction["object"])
        if not obj or obj.type != "MESH":
            raise RuntimeError("Correction target mesh not found: " + str(correction["object"]))
        idx = int(correction["vertex"])
        if idx < 0 or idx >= len(obj.data.vertices):
            raise RuntimeError("Correction vertex index out of range")
        delta = correction["delta_local"]
        if len(delta) != 3 or any(not math.isfinite(float(v)) for v in delta):
            raise RuntimeError("Correction delta must contain three finite numbers")
        offset = tuple(float(v) for v in delta)
        # Apply the same delta to Basis and every key block to preserve each
        # morph's relative displacement at this vertex.
        if obj.data.shape_keys:
            for block in obj.data.shape_keys.key_blocks:
                co = block.data[idx].co
                block.data[idx].co = (co.x + offset[0], co.y + offset[1], co.z + offset[2])
        else:
            co = obj.data.vertices[idx].co
            obj.data.vertices[idx].co = (co.x + offset[0], co.y + offset[1], co.z + offset[2])
        applied += 1
    return applied


def main():
    if tuple(bpy.app.version[:2]) != BLENDER_MAJOR_MINOR:
        raise RuntimeError("Use Blender 5.2.x; got " + bpy.app.version_string)
    if not bpy.app.background:
        raise RuntimeError("Run in Blender background mode to avoid resetting an interactive scene")
    source = PROJECT_ROOT / SOURCE_REL
    if not source.is_file():
        raise FileNotFoundError(source)
    actual_git_sha1 = git_blob_sha1(source)
    if actual_git_sha1 != EXPECTED_GIT_BLOB_SHA1:
        raise RuntimeError("Source Git blob SHA mismatch; stop and re-audit active Female B source")
    source_sha256 = sha256_file(source)

    out_dir = SCRIPT_DIR / "Generated"
    backup_dir = out_dir / "SourceBackup"
    qa_dir = SCRIPT_DIR / "QA"
    backup_dir.mkdir(parents=True, exist_ok=True)
    qa_dir.mkdir(parents=True, exist_ok=True)
    backup = backup_dir / source.name
    shutil.copy2(source, backup)
    if sha256_file(backup) != source_sha256:
        raise RuntimeError("Source backup hash mismatch")

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(source), use_anim=False, use_custom_normals=True,
                             use_image_search=True, automatic_bone_orientation=False)
    imported_objects = list(bpy.context.scene.objects)
    if not any(obj.type == "MESH" for obj in imported_objects):
        raise RuntimeError("FBX import produced no mesh objects")
    if not any(obj.type == "ARMATURE" for obj in imported_objects):
        raise RuntimeError("FBX import produced no armature")

    before_mesh = mesh_snapshot(imported_objects)
    before_skeleton = skeleton_snapshot(imported_objects)
    before_materials = sorted({slot.material.name for obj in imported_objects if obj.type == "MESH"
                               for slot in obj.material_slots if slot.material})
    before_object_names = sorted(obj.name for obj in imported_objects)
    before_shape_names = {name: data["shape_key_names_including_basis"] for name, data in before_mesh.items()}
    before_bone_data = before_skeleton
    source_blend_backup = out_dir / "IronOath_Female_B_v214_7_FACE_SOURCE_BACKUP.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(source_blend_backup))
    corrections_applied = apply_approved_corrections(imported_objects)

    after_mesh = mesh_snapshot(imported_objects)
    after_skeleton = skeleton_snapshot(imported_objects)
    if sorted(obj.name for obj in imported_objects) != before_object_names:
        raise RuntimeError("Object set changed; candidate export blocked")
    if {name: data["shape_key_names_including_basis"] for name, data in after_mesh.items()} != before_shape_names:
        raise RuntimeError("Morph names/count changed; candidate export blocked")
    if after_skeleton != before_bone_data:
        raise RuntimeError("Skeleton hierarchy changed; candidate export blocked")
    if {name: data["vertices"] for name, data in after_mesh.items()} != {name: data["vertices"] for name, data in before_mesh.items()}:
        raise RuntimeError("Vertex count changed; topology-changing operation detected")
    if sorted({slot.material.name for obj in imported_objects if obj.type == "MESH"
               for slot in obj.material_slots if slot.material}) != before_materials:
        raise RuntimeError("Material set changed; candidate export blocked")

    audit = audit_scene(imported_objects, after_mesh, after_skeleton)
    candidate_ready = corrections_applied > 0
    if candidate_ready:
        blend_path = out_dir / "IronOath_Female_B_v214_7_FACE_POLISH_CANDIDATE.blend"
        fbx_path = out_dir / "IronOath_Female_B_v214_7_FACE_POLISH_CANDIDATE.fbx"
    else:
        blend_path = out_dir / "IronOath_Female_B_v214_7_FACE_SOURCE_AUDIT.blend"
        fbx_path = None
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

    if candidate_ready:
        bpy.ops.object.select_all(action="DESELECT")
        for obj in imported_objects:
            obj.select_set(True)
        bpy.context.view_layer.objects.active = next(obj for obj in imported_objects if obj.type == "ARMATURE")
        bpy.ops.export_scene.fbx(filepath=str(fbx_path), use_selection=True,
                                 object_types={"MESH", "ARMATURE", "EMPTY"},
                                 add_leaf_bones=False, bake_anim=False,
                                 use_mesh_modifiers=False, use_custom_props=True)

    result = {
        "version": "V214.7",
        "source_path": str(source.relative_to(PROJECT_ROOT)),
        "source_bytes": source.stat().st_size,
        "source_git_blob_sha1": actual_git_sha1,
        "source_sha256": source_sha256,
        "source_backup": str(backup.relative_to(PROJECT_ROOT)),
        "source_blend_backup": str(source_blend_backup.relative_to(PROJECT_ROOT)),
        "blender_version": bpy.app.version_string,
        "mode": "CANDIDATE" if candidate_ready else "AUDIT_ONLY",
        "geometry_changed": bool(corrections_applied),
        "approved_correction_count": corrections_applied,
        "candidate_blend": str(blend_path.relative_to(PROJECT_ROOT)),
        "candidate_fbx": str(fbx_path.relative_to(PROJECT_ROOT)) if fbx_path else "NOT_EXPORTED_NO_APPROVED_CORRECTIONS",
        "mesh_before": before_mesh,
        "mesh_after": after_mesh,
        "skeleton_before": before_skeleton,
        "skeleton_after": after_skeleton,
        "audit": audit,
        "visual_checkpoints": {name: "VISUAL_QA_REQUIRED" for name in REQUIRED_VISUAL_CHECKS},
        "ue58_import": "NOT RUN",
        "pie": "NOT RUN",
        "status": "VISUAL_QA_REQUIRED" if candidate_ready else "AUDIT_ONLY_NO_FACE_CORRECTIONS",
    }
    report_path = qa_dir / "FEMALE_B_FACE_POLISH_QA_V214_7.json"
    report_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("FEMALE_B_FACE_POLISH_V214_7", json.dumps({"mode": result["mode"], "blend": str(blend_path),
          "fbx": str(fbx_path) if fbx_path else None, "qa": str(report_path)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
