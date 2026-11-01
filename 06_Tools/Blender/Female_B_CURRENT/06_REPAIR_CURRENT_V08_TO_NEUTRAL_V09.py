# IronOath v184 - run INSIDE Blender on the currently opened/reimported Female B v08 scene.
# Resets all non-Basis Shape Keys to 0 and exports a new non-destructive v09 FBX beside the current .blend.
import bpy, os, json
from pathlib import Path
EXPECTED_NON_BASIS=87
meshes=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.data.shape_keys and 'Basis' in o.data.shape_keys.key_blocks]
if not meshes:
    raise RuntimeError('No mesh with Shape Keys/Basis found in current Blender scene')
obj=max(meshes,key=lambda o: len(o.data.shape_keys.key_blocks))
keys=obj.data.shape_keys.key_blocks
if len(keys)-1 < EXPECTED_NON_BASIS:
    raise RuntimeError(f'Expected at least {EXPECTED_NON_BASIS} non-Basis Shape Keys, got {len(keys)-1}')
before=[(k.name,float(k.value)) for k in keys if k.name!='Basis' and abs(k.value)>1e-6]
for k in keys:
    if k.name!='Basis':
        k.value=0.0
after=[(k.name,float(k.value)) for k in keys if k.name!='Basis' and abs(k.value)>1e-6]
if after:
    raise RuntimeError('Failed to reset all Shape Key values: '+str(after[:10]))
# Resolve output folder from current blend; fallback to Desktop if scene is unsaved.
if bpy.data.filepath:
    folder=Path(bpy.data.filepath).resolve().parent
else:
    folder=Path.home()/'Desktop'
out=folder/'IronOath_Female_Base_B_FIXED_v09_13_CORRECTIVES_NEUTRAL.fbx'
report=folder/'IronOath_Female_Base_B_v09_NEUTRAL_DEFAULTS_QA.json'
# Export only game-relevant object types; source v08 is not overwritten.
for o in bpy.context.scene.objects:
    o.select_set(o.type in {'ARMATURE','MESH','EMPTY'})
bpy.ops.export_scene.fbx(filepath=str(out),use_selection=True,apply_unit_scale=True,apply_scale_options='FBX_SCALE_ALL',use_space_transform=True,bake_space_transform=False,object_types={'ARMATURE','MESH','EMPTY'},use_mesh_modifiers=False,add_leaf_bones=False,bake_anim=False,path_mode='AUTO')
payload={'version':'v184-repair','mesh':obj.name,'shapeKeysTotal':len(keys),'nonBasis':len(keys)-1,'nonNeutralBeforeCount':len(before),'nonNeutralAfterCount':len(after),'output':str(out),'status':'PASS_NEUTRAL_EXPORT'}
report.write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf-8')
print('IRONOATH_V184_NEUTRAL_REPAIR_PASS',out)
def draw(self,context):
    self.layout.label(text='Morph values reset to 0.0')
    self.layout.label(text=f'Exported: {out.name}')
bpy.context.window_manager.popup_menu(draw,title='IronOath Female B v184 — PASS',icon='CHECKMARK')
