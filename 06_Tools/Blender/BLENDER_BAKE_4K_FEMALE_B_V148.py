# IronOath Female B v148 -- selected-to-active 4K bake helper
# Run with Blender 4.x in background or UI:
#   blender --background --python BLENDER_BAKE_4K_FEMALE_B_V148.py
# Produces tangent-space OpenGL (+Y) normal and AO maps for the exact low/game UV.
# Unreal later: import normal as Normal Map and enable Flip Green Channel if using DirectX convention.

import bpy, os, math
from pathlib import Path

PROJECT_ROOT=Path(__file__).resolve().parents[2]
LOW=PROJECT_ROOT/'01_Character'/'01_Models'/'Female_B'/'GameMesh_v02'/'IronOath_Female_Base_B_FIXED_v02.fbx'
HIGH_DIR=PROJECT_ROOT/'01_Character'/'01_Models'/'Female_B'/'HighPoly_Source_v02'
HIGH=next(HIGH_DIR.glob('*.fbx'))
HIGH_NORMAL=next((p for p in HIGH_DIR.rglob('*') if p.is_file() and 'normal' in p.name.lower()),None)
OUT=PROJECT_ROOT/'01_Character'/'01_Models'/'Female_B'/'GameMesh_v02'/'Baked_v148'
OUT.mkdir(parents=True,exist_ok=True)
RES=4096
CAGE_EXTRUSION=0.0035
MAX_RAY_DISTANCE=0.012
MARGIN=24

# Clean scene.
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)

def import_fbx(path):
    before=set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=str(path),use_custom_normals=True)
    return list(set(bpy.data.objects)-before)

def largest_mesh(objects):
    meshes=[o for o in objects if o.type=='MESH']
    if not meshes: raise RuntimeError('No mesh imported')
    return max(meshes,key=lambda o:len(o.data.vertices))

low_objs=import_fbx(LOW); low=largest_mesh(low_objs); low.name='Female_B_LOW_v02'
high_objs=import_fbx(HIGH); high=largest_mesh(high_objs); high.name='Female_B_HIGH_Source_v02'

# Abort on obvious transform mismatch.
def world_bbox(o):
    pts=[o.matrix_world @ mathutils.Vector(c) for c in o.bound_box]
    mins=[min(p[i] for p in pts) for i in range(3)]; maxs=[max(p[i] for p in pts) for i in range(3)]
    return mins,maxs
import mathutils
lmin,lmax=world_bbox(low); hmin,hmax=world_bbox(high)
le=[lmax[i]-lmin[i] for i in range(3)]; he=[hmax[i]-hmin[i] for i in range(3)]
if max(abs(le[i]-he[i])/max(he[i],1e-8) for i in range(3))>0.03:
    raise RuntimeError(f'High/low bbox mismatch >3%: low={le}, high={he}')

# Make sure high source normal participates in the bake if present.
if not high.data.materials:
    high.data.materials.append(bpy.data.materials.new('M_High_Source_v148'))
mat=high.data.materials[0]; mat.use_nodes=True
nt=mat.node_tree; bsdf=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
if bsdf is None:
    bsdf=nt.nodes.new('ShaderNodeBsdfPrincipled')
    out=nt.nodes.get('Material Output') or nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(bsdf.outputs['BSDF'],out.inputs['Surface'])
if HIGH_NORMAL:
    tex=nt.nodes.new('ShaderNodeTexImage'); tex.image=bpy.data.images.load(str(HIGH_NORMAL)); tex.image.colorspace_settings.name='Non-Color'
    nm=nt.nodes.new('ShaderNodeNormalMap'); nm.space='TANGENT'; nt.links.new(tex.outputs['Color'],nm.inputs['Color']); nt.links.new(nm.outputs['Normal'],bsdf.inputs['Normal'])

# Low bake material / target image node.
if not low.data.materials:
    low.data.materials.append(bpy.data.materials.new('M_Low_BakeTarget_v148'))
lmat=low.data.materials[0]; lmat.use_nodes=True
lnt=lmat.node_tree

def make_target(name,float_buffer=False):
    img=bpy.data.images.new(name,width=RES,height=RES,alpha=False,float_buffer=float_buffer)
    node=lnt.nodes.new('ShaderNodeTexImage'); node.image=img
    for n in lnt.nodes: n.select=False
    node.select=True; lnt.nodes.active=node
    return img,node

def select_for_bake():
    bpy.ops.object.select_all(action='DESELECT'); high.select_set(True); low.select_set(True); bpy.context.view_layer.objects.active=low

scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE_NEXT'
# Baking operator uses Cycles; switch explicitly.
scene.render.engine='CYCLES'
scene.cycles.samples=16
scene.render.bake.use_selected_to_active=True
scene.render.bake.cage_extrusion=CAGE_EXTRUSION
scene.render.bake.max_ray_distance=MAX_RAY_DISTANCE
scene.render.bake.margin=MARGIN
scene.render.bake.use_clear=True

# Tangent-space normal. Blender output is OpenGL (+Y).
normal_img,normal_node=make_target('Female_B_Normal_4K_GL_v148')
select_for_bake(); scene.render.bake.normal_space='TANGENT'
bpy.ops.object.bake(type='NORMAL')
normal_img.filepath_raw=str(OUT/'Female_B_Normal_4K_GL_v148.png'); normal_img.file_format='PNG'; normal_img.save()

# Ambient occlusion.
ao_img,ao_node=make_target('Female_B_AO_4K_v148')
select_for_bake(); scene.cycles.samples=64
bpy.ops.object.bake(type='AO')
ao_img.filepath_raw=str(OUT/'Female_B_AO_4K_v148.png'); ao_img.file_format='PNG'; ao_img.save()

# Save a bake scene for visual inspection without modifying source FBX.
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Female_B_BakeInspection_v148.blend'))
print('IRONOATH_V148_BAKE_COMPLETE',OUT)
