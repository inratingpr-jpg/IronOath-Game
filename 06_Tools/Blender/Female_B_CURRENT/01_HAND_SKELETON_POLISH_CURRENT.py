# IronOath Female B v160 — conservative finger rest-skeleton polish.
# Standalone usage:
# blender --background --python BLENDER_FEMALE_B_HAND_SKELETON_POLISH_V160.py -- --input <source.fbx> --output <candidate.fbx> --report <report.json>
import bpy, sys, os, json, argparse, math
from mathutils import Vector

THRESHOLD_PCT = 10.0
FINGERS = ('thumb','index','middle','ring','pinky')
SEGMENTS = ('01','02','03')

def parse_args():
    argv=sys.argv
    argv=argv[argv.index('--')+1:] if '--' in argv else []
    ap=argparse.ArgumentParser()
    ap.add_argument('--input', required=True)
    ap.add_argument('--output', required=True)
    ap.add_argument('--report', required=True)
    ap.add_argument('--threshold', type=float, default=THRESHOLD_PCT)
    return ap.parse_args(argv)

def clear_scene():
    bpy.ops.object.mode_set(mode='OBJECT') if bpy.context.object and bpy.context.object.mode!='OBJECT' else None
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)

def import_fbx(path):
    bpy.ops.import_scene.fbx(filepath=path, automatic_bone_orientation=False)

def find_armature():
    arms=[o for o in bpy.context.scene.objects if o.type=='ARMATURE']
    if not arms: raise RuntimeError('No ARMATURE found after FBX import')
    # Prefer armature containing pelvis and finger chains.
    arms.sort(key=lambda o: ('pelvis' in o.data.bones and 'index_01_l' in o.data.bones), reverse=True)
    return arms[0]

def export_fbx(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.fbx(
        filepath=path,
        use_selection=False,
        apply_unit_scale=True,
        apply_scale_options='FBX_SCALE_ALL',
        use_space_transform=True,
        bake_space_transform=False,
        object_types={'ARMATURE','MESH','EMPTY'},
        use_mesh_modifiers=True,
        add_leaf_bones=False,
        primary_bone_axis='Y',
        secondary_bone_axis='X',
        use_armature_deform_only=False,
        bake_anim=False,
        path_mode='AUTO'
    )

def bone_len(b): return (b.tail-b.head).length

def asym(a,b):
    m=max(a,b)
    return 0.0 if m<=1e-12 else abs(a-b)/m*100.0

def vec(v): return [float(v.x),float(v.y),float(v.z)]

def main():
    a=parse_args()
    src=os.path.abspath(a.input); out=os.path.abspath(a.output); report=os.path.abspath(a.report)
    if os.path.samefile(src,out) if os.path.exists(out) else (src==out):
        raise RuntimeError('Refusing to overwrite source FBX')
    clear_scene(); import_fbx(src)
    arm=find_armature(); bpy.context.view_layer.objects.active=arm; arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    eb=arm.data.edit_bones
    missing=[]
    for f in FINGERS:
        for seg in SEGMENTS:
            for side in ('l','r'):
                n=f'{f}_{seg}_{side}'
                if n not in eb: missing.append(n)
    if missing: raise RuntimeError('Missing finger bones: '+', '.join(missing))

    # Snapshot original geometry before editing.
    original={n:{'head':eb[n].head.copy(),'tail':eb[n].tail.copy(),'length':bone_len(eb[n])}
              for f in FINGERS for seg in SEGMENTS for side in ('l','r') for n in [f'{f}_{seg}_{side}']}

    pair_rules={}
    for f in FINGERS:
        for seg in SEGMENTS:
            ln=f'{f}_{seg}_l'; rn=f'{f}_{seg}_r'
            ll=original[ln]['length']; rr=original[rn]['length']; ap=asym(ll,rr)
            pair_rules[(f,seg)]={'beforeL':ll,'beforeR':rr,'beforeAsymPct':ap,'apply':ap>a.threshold,'target':(ll+rr)/2.0}

    # Rebuild each finger chain from its anchored base head, preserving each original bone direction.
    per_bone={}
    for side in ('l','r'):
        for f in FINGERS:
            cursor=original[f'{f}_01_{side}']['head'].copy()
            for seg in SEGMENTS:
                n=f'{f}_{seg}_{side}'; b=eb[n]
                orig=original[n]
                d=orig['tail']-orig['head']
                if d.length<1e-12: raise RuntimeError(f'Zero-length bone: {n}')
                d.normalize()
                rule=pair_rules[(f,seg)]
                target=rule['target'] if rule['apply'] else orig['length']
                new_head=cursor.copy(); new_tail=new_head+d*target
                b.use_connect=False
                b.head=new_head; b.tail=new_tail
                cursor=new_tail.copy()
                per_bone[n]={
                    'originalLength':float(orig['length']),'targetLength':float(target),
                    'headMove':float((new_head-orig['head']).length),
                    'tailMove':float((new_tail-orig['tail']).length),
                    'originalHead':vec(orig['head']),'newHead':vec(new_head),
                    'originalTail':vec(orig['tail']),'newTail':vec(new_tail)
                }

    after=[]
    for f in FINGERS:
        for seg in SEGMENTS:
            ln=f'{f}_{seg}_l'; rn=f'{f}_{seg}_r'; ll=bone_len(eb[ln]); rr=bone_len(eb[rn])
            r=pair_rules[(f,seg)]
            after.append({'left':ln,'right':rn,'beforeAsymPct':r['beforeAsymPct'],'corrected':r['apply'],
                          'afterL':float(ll),'afterR':float(rr),'afterAsymPct':asym(ll,rr)})
    bpy.ops.object.mode_set(mode='OBJECT')
    export_fbx(out)
    os.makedirs(os.path.dirname(report),exist_ok=True)
    payload={
        'version':'v160','source':src,'output':out,'thresholdPct':a.threshold,
        'policy':'mean pair length for >threshold; preserve original per-side direction; anchor each finger base head',
        'topologyEdited':False,'weightsEdited':False,'sourceOverwritten':False,
        'pairs':after,'boneMoves':per_bone,
        'status':'CANDIDATE_EXPORTED_VISUAL_STRESS_QA_REQUIRED'
    }
    with open(report,'w',encoding='utf-8') as f: json.dump(payload,f,ensure_ascii=False,indent=2)
    print('IRONOATH_V160_CANDIDATE_EXPORTED',out)

if __name__=='__main__': main()
