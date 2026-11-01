# IronOath v182 — Female B clothing intersection repair
# Run inside Blender 4.x/5.x: open this file in Scripting and Alt+P.
# This script works on a COPY. It never overwrites the source FBX.
import bpy, bmesh, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
SRC = ROOT / '01_Character/01_Models/Female_B/GameMesh_v211_REAL_MORPHS/IronOath_Female_B_v211_REAL_MORPHS.fbx'
OUTDIR = ROOT / '01_Character/01_Models/Female_B/GameMesh_v09_CLOTHING_REPAIR'
OUTFBX = OUTDIR / 'IronOath_Female_B_v09_CLOTHING_REPAIR.fbx'
REPORT = ROOT / '07_QA/CURRENT_FEMALE_B/FEMALE_B_V09_CLOTHING_REPAIR.json'
OFFSET_M = 0.0035

def clear():
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
    for datablocks in (bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.armatures):
        for b in list(datablocks):
            if b.users == 0: datablocks.remove(b)

def import_fbx(path):
    bpy.ops.import_scene.fbx(filepath=str(path), use_custom_normals=True, automatic_bone_orientation=False)
    return list(bpy.context.selected_objects)

def mesh_objects(): return [o for o in bpy.context.scene.objects if o.type == 'MESH']

def process_mesh(o):
    o.select_set(True); bpy.context.view_layer.objects.active=o
    # Preserve rig/weights; only repair surface normals and smoothing.
    bpy.ops.object.shade_smooth_by_angle()
    for p in o.data.polygons: p.use_smooth = True
    # Make a backup body copy for optional hidden collision/reference.
    body = o.copy(); body.data = o.data.copy(); body.name = o.name + '_BODY_REFERENCE'; bpy.context.collection.objects.link(body)
    body.hide_render = True; body.hide_viewport = True
    # Separate material islands when the source has explicit clothing slots.
    names = [m.name.lower() if m else '' for m in o.data.materials]
    clothing_slots = [i for i,n in enumerate(names) if any(k in n for k in ('cloth','bra','underwear','panty','lingerie','top','bottom','shirt'))]
    clothing = None
    if clothing_slots:
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT')
        for poly in o.data.polygons: poly.select = poly.material_index in clothing_slots
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='SELECT'); bpy.ops.object.mode_set(mode='OBJECT')
        separated = [x for x in mesh_objects() if x != o and x.name.startswith(o.name)]
        clothing = separated[-1] if separated else None
    if clothing:
        clothing.name = 'Female_B_Clothing_Separate'
        # Solidify provides a real visible shell; shrink/fatten creates clearance.
        bpy.context.view_layer.objects.active = clothing; clothing.select_set(True)
        bpy.ops.object.modifier_add(type='SOLIDIFY'); mod=clothing.modifiers[-1]; mod.thickness=0.0018; mod.offset=1.0
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.transform.shrink_fatten(value=OFFSET_M, use_even_offset=True); bpy.ops.object.mode_set(mode='OBJECT')
        for p in clothing.data.polygons: p.use_smooth=True
        return True, 'explicit_material_separation'
    return False, 'source_has_no_explicit_clothing_material_slots'

def main():
    OUTDIR.mkdir(parents=True, exist_ok=True); REPORT.parent.mkdir(parents=True, exist_ok=True)
    if not SRC.exists(): raise FileNotFoundError(SRC)
    clear(); imported=import_fbx(SRC)
    meshes=mesh_objects()
    if not meshes: raise RuntimeError('FBX imported without mesh')
    separated=False; mode='none'
    for o in meshes: s,m=process_mesh(o); separated |= s; mode=m if s else mode
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.fbx(filepath=str(OUTFBX), use_selection=True, object_types={'MESH','ARMATURE'}, add_leaf_bones=False, bake_space_transform=False, mesh_smooth_type='FACE', use_custom_props=True)
    report={'status':'READY_FOR_BLENDER_EXPORT_REVIEW','source':str(SRC),'output':str(OUTFBX),'meshCount':len(meshes),'clothingSeparated':separated,'mode':mode,'offsetMeters':OFFSET_M,'sourceUntouched':True,'notes':['If clothingSeparated=false, create/assign clothing masks or separate clothing mesh manually in Contour3D/Blender; geometry cannot be reliably guessed from a unified atlas.','Review chest/hip/shoulder deformation in pose mode before Unreal import.']}
    REPORT.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8'); print(json.dumps(report,ensure_ascii=False,indent=2))
main()
