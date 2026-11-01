# IronOath Female B v212.1F5 — FACE CLOSE-UP POLISH
# Blender 4.x / 5.x
# Targeted corrective pass for an already approved v212.1F4 object.
# Does NOT change neutral geometry/topology/skin weights/current morph values.

import bpy

VERSION = "v212.1F5"
REQUIRES = "v212.1F4"
EXPECTED_VERTICES = 38012
BACKUP_COLLECTION = "_IO_BACKUP_v212_1F5"
REPORT_TEXT = "IO_V212_1F5_POLISH_REPORT.txt"
SENTINEL_NAME = "IO_POLISH_SENTINEL_v212_1F5"


def log(lines, msg):
    lines.append(str(msg))
    print(f"[IronOath {VERSION}]", msg)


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
        log(lines, f"Target verified (active F4): {active.name}")
        return active
    if len(candidates) == 1:
        log(lines, f"Target verified (unique F4): {candidates[0].name}")
        return candidates[0]
    if not candidates:
        raise RuntimeError("Не найден Female B v212.1F4. F5 запускается только поверх подтвержденного F4.")
    raise RuntimeError("Найдено несколько Female B v212.1F4. Выделите рабочий Mesh и запустите F5 снова.")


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
    log(lines, f"Создан backup: {dup.name}")
    return dup


def duplicate_materials(obj, lines):
    original = list(obj.data.materials)
    suffix = "__IO_POLISH_" + VERSION.replace('.', '_')
    for i, mat in enumerate(original):
        if not mat:
            continue
        m2 = mat.copy()
        m2.name = mat.name + suffix
        obj.data.materials[i] = m2
        log(lines, f"Material copied: {m2.name}")
    return original


def restore_materials(obj, original, lines):
    for i, mat in enumerate(original):
        if i < len(obj.data.materials):
            obj.data.materials[i] = mat
    log(lines, "ROLLBACK: материалы возвращены после ошибки.")


def find_by_label(nodes, label):
    for n in nodes:
        if n.label == label:
            return n
    return None


def find_principled(nodes):
    for n in nodes:
        if n.type == 'BSDF_PRINCIPLED':
            return n
    return None


def tweak_material(mat, lines):
    if not mat or not mat.use_nodes or not mat.node_tree:
        return False
    nt = mat.node_tree
    nodes = nt.nodes

    if nodes.get(SENTINEL_NAME):
        log(lines, f"{mat.name}: F5 уже применен, пропуск.")
        return False
    if not nodes.get("IO_POLISH_SENTINEL_v212_1F4"):
        raise RuntimeError(f"Материал {mat.name} не содержит подтвержденный F4 sentinel.")

    # --- Skin: slightly less matte / less flat ---
    n = find_by_label(nodes, "Skin Roughness Multiply")
    if n and len(n.inputs) > 1:
        n.inputs[1].default_value = 0.82
        log(lines, "Skin roughness multiplier -> 0.82")
    n = find_by_label(nodes, "Skin Roughness Lift")
    if n and len(n.inputs) > 1:
        n.inputs[1].default_value = 0.13
        log(lines, "Skin roughness lift -> 0.13")

    # --- Reduce mask influence at problematic boundaries ---
    scales = {
        "Eye Mask Softened": 0.62,
        "Hair Mask Softened": 0.42,
        "Brow Mask Softened": 0.68,
        "Lash Mask Softened": 0.68,
        "Lips Mask Softened": 0.82,
    }
    for label, value in scales.items():
        n = find_by_label(nodes, label)
        if n and len(n.inputs) > 1:
            n.inputs[1].default_value = value
            log(lines, f"{label} -> {value}")

    # --- Constants in the F4 roughness chain ---
    rough_targets = {
        "Hair Roughness": 0.36,
        "Eye Surface Roughness": 0.34,
        "Lip Roughness": 0.34,
        "Brow Roughness": 0.36,
        "Lash Roughness": 0.30,
    }
    for label, value in rough_targets.items():
        n = find_by_label(nodes, label)
        if n and n.type == 'MIX_RGB' and len(n.inputs) > 2:
            n.inputs[2].default_value = (value, value, value, 1.0)
            log(lines, f"{label} -> {value}")

    # --- Specular: soften forehead / cheek hotspot slightly ---
    bsdf = find_principled(nodes)
    if bsdf:
        spec = bsdf.inputs.get("Specular IOR Level") or bsdf.inputs.get("Specular")
        if spec and not spec.is_linked:
            try:
                spec.default_value = max(0.34, min(0.42, float(spec.default_value) * 0.90))
                log(lines, f"Specular -> {float(spec.default_value):.3f}")
            except Exception:
                pass

    # --- Normal-map response: tiny global reduction only if safely editable ---
    normal_nodes = [n for n in nodes if n.type == 'NORMAL_MAP']
    if len(normal_nodes) == 1:
        nm = normal_nodes[0]
        strength = nm.inputs.get("Strength")
        if strength and not strength.is_linked:
            old = float(strength.default_value)
            strength.default_value = max(0.75, old * 0.92)
            log(lines, f"Normal Map Strength {old:.3f} -> {float(strength.default_value):.3f}")
    elif len(normal_nodes) > 1:
        log(lines, "Normal Map: несколько узлов, F5 их не менял.")

    sentinel = nodes.new("ShaderNodeValue")
    sentinel.name = SENTINEL_NAME
    sentinel.label = f"IronOath {VERSION} FACE CLOSE-UP POLISH COMPLETE"
    sentinel.outputs[0].default_value = 1.0
    sentinel.location = (-1180, 1020)
    return True


def main():
    lines = [
        f"IronOath Female B {VERSION} FACE CLOSE-UP POLISH",
        f"Requires: {REQUIRES}",
        "Geometry/topology/skin weights/current morph values: PRESERVED",
        "",
    ]
    obj = find_target(lines)
    backup = ensure_backup(obj, lines)
    original_materials = duplicate_materials(obj, lines)
    old_version = obj.get("IronOath_PolishVersion")
    old_scope = obj.get("IronOath_PolishScope")

    try:
        changed = 0
        for mat in obj.data.materials:
            if tweak_material(mat, lines):
                changed += 1
        if changed == 0:
            raise RuntimeError("F5 не нашел подходящих F4 материалов для коррекции.")
    except Exception:
        restore_materials(obj, original_materials, lines)
        obj["IronOath_PolishVersion"] = old_version
        if old_scope is not None:
            obj["IronOath_PolishScope"] = old_scope
        raise

    obj["IronOath_PolishVersion"] = VERSION
    obj["IronOath_PolishScope"] = "face-closeup corrective polish; no geometry/topology/weights/current-morph edits"

    text = bpy.data.texts.get(REPORT_TEXT) or bpy.data.texts.new(REPORT_TEXT)
    text.clear()
    text.write("\n".join(lines) + "\n")

    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    print("\n" + "="*72)
    print(f"IronOath {VERSION} POLISH COMPLETE")
    print("Backup:", backup.name)
    print("Report Text:", REPORT_TEXT)
    print("Inspect face front + 90-degree profile before saving/exporting.")
    print("="*72)


if __name__ == "__main__":
    main()
