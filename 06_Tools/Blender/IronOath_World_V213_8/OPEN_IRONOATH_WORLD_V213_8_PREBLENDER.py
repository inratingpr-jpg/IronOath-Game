# IronOath V213.8 PRE-BLENDER world loader
# Run from Blender's Scripting workspace or with --python.
# Non-destructive: creates/refreshes collection IO_V213_8_PREBLENDER only.

import bpy
import csv
import json
from pathlib import Path
import numpy as np

SCRIPT_PATH = Path(__file__).resolve()
BUILD_ROOT = SCRIPT_PATH.parents[3]
REGISTRY_PATH = BUILD_ROOT / "05_World/00_Master_V213_8_PreBlender_Sync/PREBLENDER_ASSET_REGISTRY_V213_8.json"
ROOT_COLLECTION_NAME = "IO_V213_8_PREBLENDER"

def load_json(path):
    with open(path, "r", encoding="utf-8-sig") as f:
        return json.load(f)

def abs_build(rel):
    return BUILD_ROOT / rel

def remove_collection_tree(name):
    col = bpy.data.collections.get(name)
    if not col:
        return
    for obj in list(col.all_objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.collections.remove(col)

def new_collection(name, parent):
    col = bpy.data.collections.new(name)
    parent.children.link(col)
    return col

def make_mesh_object(name, verts, edges=None, faces=None, collection=None):
    mesh = bpy.data.meshes.new(name + "_MESH")
    mesh.from_pydata(verts, edges or [], faces or [])
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    (collection or bpy.context.scene.collection).objects.link(obj)
    return obj

def build_terrain_preview(reg, parent_col):
    meta = load_json(abs_build(reg["preblender"]["terrain_preview_metadata"]))
    z = np.load(abs_build(reg["preblender"]["terrain_preview_npy"]))
    src_w, src_h = meta["source_grid"]
    step = int(meta["sample_step"])
    xidx = list(range(0, src_w, step))
    yidx = list(range(0, src_h, step))
    if xidx[-1] != src_w - 1:
        xidx.append(src_w - 1)
    if yidx[-1] != src_h - 1:
        yidx.append(src_h - 1)
    xmin = meta["world_bounds_m"]["xmin"]
    xmax = meta["world_bounds_m"]["xmax"]
    ymin = meta["world_bounds_m"]["ymin"]
    ymax = meta["world_bounds_m"]["ymax"]

    xs = [xmin + (i/(src_w-1))*(xmax-xmin) for i in xidx]
    ys = [ymax - (j/(src_h-1))*(ymax-ymin) for j in yidx]  # north-up source
    verts = [(float(x), float(y), float(z[j, i])) for j, y in enumerate(ys) for i, x in enumerate(xs)]
    cols = len(xs)
    rows = len(ys)
    faces = []
    for j in range(rows - 1):
        a = j * cols
        b = (j + 1) * cols
        for i in range(cols - 1):
            v0 = a + i
            v1 = v0 + 1
            v2 = b + i + 1
            v3 = b + i
            faces.append((v0, v1, v2, v3))
    obj = make_mesh_object("Terrain_V212_9_1_PREVIEW", verts, faces=faces, collection=parent_col)
    obj["io_full_resolution_heightmap"] = reg["world_authority"]["heightmap"]
    obj["io_world_size_km"] = "16x9"
    obj["io_preview_only"] = True
    return obj

def curve_from_geojson(path, name, collection, z_offset=0.35, closed_polygons=False):
    data = load_json(path)
    curve = bpy.data.curves.new(name + "_CURVE", type="CURVE")
    curve.dimensions = "3D"
    curve.resolution_u = 1
    curve.bevel_depth = 0.55
    curve.bevel_resolution = 0

    def add_line(coords, cyclic=False):
        if not coords:
            return
        spl = curve.splines.new("POLY")
        spl.points.add(len(coords)-1)
        for idx, c in enumerate(coords):
            x, y = float(c[0]), float(c[1])
            z = float(c[2]) if len(c) >= 3 else 0.0
            spl.points[idx].co = (x, y, z + z_offset, 1.0)
        spl.use_cyclic_u = cyclic

    for feat in data.get("features", []):
        geom = feat.get("geometry", {})
        gtype = geom.get("type")
        coords = geom.get("coordinates", [])
        if gtype == "LineString":
            add_line(coords, False)
        elif gtype == "MultiLineString":
            for line in coords:
                add_line(line, False)
        elif gtype == "Polygon":
            for ring in coords:
                # If no Z is supplied, keep at 0; this is a plan/placement reference.
                add_line(ring, closed_polygons)
        elif gtype == "MultiPolygon":
            for poly in coords:
                for ring in poly:
                    add_line(ring, closed_polygons)

    obj = bpy.data.objects.new(name, curve)
    collection.objects.link(obj)
    return obj

def marker_empty(name, loc, collection, display_type="SPHERE", size=12.0):
    obj = bpy.data.objects.new(name, None)
    obj.empty_display_type = display_type
    obj.empty_display_size = size
    obj.location = loc
    collection.objects.link(obj)
    return obj

def build_passes(path, collection):
    data = load_json(path)
    for p in data.get("passes", []):
        z = float(p.get("v212_9_1_surface_z", p.get("target_center_z_approx", 0.0)))
        obj = marker_empty("PASS_" + p["road"], (float(p["x"]), float(p["y"]), z), collection, "CIRCLE", 18.0)
        obj["road"] = p["road"]
        obj["terrain_authority"] = "V212.9.1"

def build_pois(path, key, prefix, collection, display_type):
    data = load_json(path)
    for item in data.get(key, []):
        obj = marker_empty(prefix + item["id"], (float(item["x"]), float(item["y"]), float(item["z"])), collection, display_type, 10.0)
        for prop in ("biome","ore","type","risk","nearest_road","road_distance_m","terrain_authority","road_authority"):
            if prop in item:
                obj[prop] = item[prop]

def build_vertical_markers_from_csv(path, name, collection):
    verts = []
    edges = []
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            x, y, z = float(row["x"]), float(row["y"]), float(row["z"])
            h = max(0.5, min(float(row.get("h", 1.0))*0.08, 2.0))
            i = len(verts)
            verts.append((x,y,z))
            verts.append((x,y,z+h))
            edges.append((i,i+1))
    obj = make_mesh_object(name, verts, edges=edges, collection=collection)
    obj.display_type = "WIRE"
    return obj

def build_oasis_vegetation(path, collection):
    data = load_json(path)
    groups = {}
    for p in data.get("placements", []):
        groups.setdefault(p["species_id"], []).append(p)
    for species, items in groups.items():
        verts, edges = [], []
        for p in items:
            x, y, z = float(p["x"]), float(p["y"]), float(p["z_surface_m"])
            i = len(verts)
            verts.extend([(x,y,z),(x,y,z+1.0)])
            edges.append((i,i+1))
        obj = make_mesh_object("OASIS_" + species.upper(), verts, edges=edges, collection=collection)
        obj.display_type = "WIRE"

def main():
    reg = load_json(REGISTRY_PATH)

    remove_collection_tree(ROOT_COLLECTION_NAME)
    root = bpy.data.collections.new(ROOT_COLLECTION_NAME)
    bpy.context.scene.collection.children.link(root)

    terrain_col = new_collection("01_TERRAIN", root)
    roads_col = new_collection("02_ROADS", root)
    water_col = new_collection("03_WATER_REFERENCE", root)
    poi_col = new_collection("04_POI", root)
    veg_col = new_collection("05_VEGETATION_POINTS", root)

    build_terrain_preview(reg, terrain_col)

    roads_obj = curve_from_geojson(abs_build(reg["world_authority"]["roads"]), "ROADS_V212_9_2", roads_col, 0.45)
    roads_obj["status"] = "PASS_43_OF_43"

    river_obj = curve_from_geojson(abs_build(reg["world_authority"]["rivers"]), "RIVERS_V212_2_REFERENCE", water_col, 0.25)
    river_obj["note"] = "Reference centerlines; UE5 Water binding remains separate."

    oasis_obj = curve_from_geojson(abs_build(reg["world_authority"]["oasis_water"]), "OASIS_WATER_V212_8_1_REFERENCE", water_col, 0.0, True)
    oasis_obj["note"] = "Plan reference polygons; not final water surface mesh."

    build_passes(abs_build(reg["world_authority"]["mountain_passes"]), poi_col)
    build_pois(abs_build(reg["preblender"]["mines"]), "mines", "MINE_", poi_col, "CUBE")
    build_pois(abs_build(reg["preblender"]["caves"]), "caves", "CAVE_", poi_col, "SPHERE")

    for key, rel in reg["preblender"]["vegetation_csv"].items():
        build_vertical_markers_from_csv(abs_build(rel), "VEG_" + key.upper(), veg_col)
    build_oasis_vegetation(abs_build(reg["preblender"]["oasis_vegetation"]), veg_col)

    root["project"] = "IronOath"
    root["version"] = "V213.8_PREBLENDER"
    root["world_size_km"] = "16x9"
    root["terrain_authority"] = "V212.9.1"
    root["roads_authority"] = "V212.9.2"
    root["ue5_compile_pie"] = "NOT_RUN"

    print("[IronOath] V213.8 PRE-BLENDER load complete.")
    print("[IronOath] Terrain is a reduced preview. Full 4033x2269 U16 heightmap remains UE5 authority.")

if __name__ == "__main__":
    main()
