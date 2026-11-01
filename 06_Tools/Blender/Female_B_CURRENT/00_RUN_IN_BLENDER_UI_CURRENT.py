# IronOath v212.1E — STRICT ORDER Blender handoff runner.
# Imports the current active Female B only. Does not rebuild morphs, bones or topology.
import bpy, json
from pathlib import Path
EXPECTED_VERTS=38012
EXPECTED_MORPHS=87
EXPECTED_BONES=61
EXPECTED_HEIGHT_M=1.76

def here():
    try:
        t=bpy.context.space_data.text
        if t and t.filepath: return Path(bpy.path.abspath(t.filepath)).resolve().parent
    except Exception: pass
    return Path(__file__).resolve().parent

def popup(title,msg,icon='INFO'):
    def draw(self,ctx):
        for line in str(msg).splitlines(): self.layout.label(text=line[:180])
    try: bpy.context.window_manager.popup_menu(draw,title=title,icon=icon)
    except Exception: pass

def main():
    project=here().parents[2]
    fbx=project/'01_Character/01_Models/Female_B/GameMesh_v212_1E_FACE_STRUCTURAL_POLISH/IronOath_Female_B_v212_1E_FACE_STRUCTURAL_POLISH.fbx'
    report=project/'01_Character/20_StrictOrder_V212_1D/STEP04_BOUNDARY_SEAM_QA_V212_1D.json'
    if not fbx.exists(): raise FileNotFoundError(fbx)
    if bpy.context.object and bpy.context.object.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
    bpy.ops.import_scene.fbx(filepath=str(fbx),automatic_bone_orientation=False,use_custom_normals=True)
    meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
    arms=[o for o in bpy.context.scene.objects if o.type=='ARMATURE']
    mesh=max(meshes,key=lambda o:len(o.data.vertices)) if meshes else None
    arm=max(arms,key=lambda o:len(o.data.bones)) if arms else None
    if not mesh or not arm: raise RuntimeError('Female B mesh/armature not found')
    v=len(mesh.data.vertices); bones=len(arm.data.bones)
    morphs=max(0,len(mesh.data.shape_keys.key_blocks)-1) if mesh.data.shape_keys else 0
    if v!=EXPECTED_VERTS: raise RuntimeError(f'Vertices {v} != {EXPECTED_VERTS}')
    if bones!=EXPECTED_BONES: raise RuntimeError(f'Bones {bones} != {EXPECTED_BONES}')
    if morphs!=EXPECTED_MORPHS: raise RuntimeError(f'Morphs {morphs} != {EXPECTED_MORPHS}')
    if mesh.data.shape_keys:
        for k in mesh.data.shape_keys.key_blocks: k.value=0.0
    arm['IronOath_Build']='v212.1E_SEAM_QA'
    arm['IronOath_AnimationContract']='PRESERVE_61_BONES_HIERARCHY'
    if report.exists():
        data=json.loads(report.read_text(encoding='utf-8'))
        txt=bpy.data.texts.get('IRONOATH_SEAM_QA_V212_1D') or bpy.data.texts.new('IRONOATH_SEAM_QA_V212_1D')
        txt.clear(); txt.write(json.dumps(data,ensure_ascii=False,indent=2))
    out=project/'01_Character/20_BlenderWork_V213/Female_B_v212_1D_SEAM_QA.blend'
    out.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out))
    popup('IronOath v212.1E READY',f'{v} verts / {bones} bones / {morphs} morphs\nNext run: 22_COMPONENT_CLASSIFICATION_VISUAL_QA_V212_1C.py\nDo not delete components before visual confirmation.')
    print('IRONOATH_V212_1D_HANDOFF_PASS',v,bones,morphs,out)
if __name__=='__main__': main()
