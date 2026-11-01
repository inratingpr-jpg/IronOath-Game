# IronOath v180 CURRENT — Female B one-pass production candidate generator.
# One Blender import -> conservative finger rest-skeleton correction -> 74 real shape keys -> one FBX export.
# Run:
# blender --background --python BUILD_FEMALE_B_PRODUCTION_CANDIDATE_V169.py -- --input <v03.fbx> --output <v06.fbx> --report <report.json>
import bpy, sys, os, json, argparse, importlib.util
from pathlib import Path

HERE=Path(__file__).resolve().parent

def load_module(name,path):
    spec=importlib.util.spec_from_file_location(name,str(path))
    mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
V160=load_module('ironoath_v160', HERE/'01_HAND_SKELETON_POLISH_CURRENT.py')
V161=load_module('ironoath_v161', HERE/'02_BASE_MORPHS_CURRENT.py')

EXPECTED_VERTS=38012
EXPECTED_MORPHS=74
THRESHOLD=10.0

def parse_args():
    av=sys.argv; av=av[av.index('--')+1:] if '--' in av else []
    p=argparse.ArgumentParser()
    p.add_argument('--input',required=True); p.add_argument('--output',required=True); p.add_argument('--report',required=True)
    p.add_argument('--front-sign',type=float,default=1.0,choices=[-1.0,1.0])
    p.add_argument('--threshold',type=float,default=THRESHOLD)
    return p.parse_args(av)

def correct_finger_skeleton(arm,threshold):
    bpy.context.view_layer.objects.active=arm; arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); eb=arm.data.edit_bones
    missing=[]
    for f in V160.FINGERS:
        for seg in V160.SEGMENTS:
            for side in ('l','r'):
                n=f'{f}_{seg}_{side}'
                if n not in eb: missing.append(n)
    if missing: raise RuntimeError('Missing finger bones: '+', '.join(missing))
    original={n:{'head':eb[n].head.copy(),'tail':eb[n].tail.copy(),'length':V160.bone_len(eb[n])}
              for f in V160.FINGERS for seg in V160.SEGMENTS for side in ('l','r') for n in [f'{f}_{seg}_{side}']}
    pair_rules={}
    for f in V160.FINGERS:
        for seg in V160.SEGMENTS:
            ln=f'{f}_{seg}_l'; rn=f'{f}_{seg}_r'; ll=original[ln]['length']; rr=original[rn]['length']; ap=V160.asym(ll,rr)
            pair_rules[(f,seg)]={'beforeL':ll,'beforeR':rr,'beforeAsymPct':ap,'apply':ap>threshold,'target':(ll+rr)/2.0}
    per_bone={}
    for side in ('l','r'):
        for f in V160.FINGERS:
            cursor=original[f'{f}_01_{side}']['head'].copy()
            for seg in V160.SEGMENTS:
                n=f'{f}_{seg}_{side}'; b=eb[n]; orig=original[n]; d=orig['tail']-orig['head']
                if d.length<1e-12: raise RuntimeError('Zero-length bone: '+n)
                d.normalize(); rule=pair_rules[(f,seg)]; target=rule['target'] if rule['apply'] else orig['length']
                new_head=cursor.copy(); new_tail=new_head+d*target
                b.use_connect=False; b.head=new_head; b.tail=new_tail; cursor=new_tail.copy()
                per_bone[n]={'originalLength':float(orig['length']),'targetLength':float(target),'headMove':float((new_head-orig['head']).length),'tailMove':float((new_tail-orig['tail']).length)}
    pairs=[]
    for f in V160.FINGERS:
        for seg in V160.SEGMENTS:
            ln=f'{f}_{seg}_l'; rn=f'{f}_{seg}_r'; ll=V160.bone_len(eb[ln]); rr=V160.bone_len(eb[rn]); r=pair_rules[(f,seg)]
            pairs.append({'left':ln,'right':rn,'beforeAsymPct':float(r['beforeAsymPct']),'corrected':bool(r['apply']),'afterL':float(ll),'afterR':float(rr),'afterAsymPct':float(V160.asym(ll,rr))})
    bpy.ops.object.mode_set(mode='OBJECT')
    return pairs,per_bone

def main():
    a=parse_args(); src=os.path.abspath(a.input); out=os.path.abspath(a.output); rep=os.path.abspath(a.report)
    if src==out: raise RuntimeError('Refusing to overwrite source FBX')
    V161.clear(); V161.import_fbx(src)
    arm=V160.find_armature(); obj=V161.mesh_obj()
    if len(obj.data.vertices)!=EXPECTED_VERTS: raise RuntimeError(f'Vertex count {len(obj.data.vertices)} != {EXPECTED_VERTS}')
    pairs,bone_moves=correct_finger_skeleton(arm,a.threshold)
    corrected=[p for p in pairs if p['corrected']]
    # Do NOT require a historical fixed count here. The number of pairs above the
    # threshold depends on the exact source FBX / exporter version. What matters is
    # that every pair is within tolerance after correction.
    remaining=[p for p in pairs if p['afterAsymPct'] > (a.threshold + 1e-4)]
    if remaining:
        details=', '.join(f"{p['left']}/{p['right']}={p['afterAsymPct']:.3f}%" for p in remaining)
        raise RuntimeError(f'Finger symmetry QA failed after correction: {details}')
    print(f'IRONOATH_FINGER_QA_PASS corrected={len(corrected)} threshold={a.threshold:.2f}% total_pairs={len(pairs)}')
    # Shape keys are created only after the final rest-skeleton candidate exists in the same scene.
    if obj.data.shape_keys:
        existing=[k.name for k in obj.data.shape_keys.key_blocks]
        if any(n in existing for n in V161.ALL): raise RuntimeError('Source already contains production morph target names')
    obj.shape_key_add(name='Basis',from_mix=False)
    ctx=V161.make_context(obj); results=[]
    for name in V161.ALL:
        changed,maxd=V161.create_key(obj,name,ctx,a.front_sign)
        results.append({'name':name,'changedVertices':int(changed),'maxDeltaLocal':float(maxd)})
    names=[k.name for k in obj.data.shape_keys.key_blocks]
    missing=[n for n in V161.ALL if n not in names]
    if missing or len(V161.ALL)!=EXPECTED_MORPHS: raise RuntimeError('Morph generation mismatch: '+', '.join(missing))
    # FBX neutral-default gate: every non-Basis shape key must export at value 0.0.
    for kb in obj.data.shape_keys.key_blocks:
        if kb.name != 'Basis':
            kb.value = 0.0
    active=[(kb.name,float(kb.value)) for kb in obj.data.shape_keys.key_blocks if kb.name!='Basis' and abs(kb.value)>1e-8]
    if active:
        raise RuntimeError('Non-neutral base morph defaults before export: '+str(active[:8]))
    V161.export(out)
    os.makedirs(os.path.dirname(rep),exist_ok=True)
    payload={
      'version':'v182-current','system':'IronOath.FemaleB.OnePassProductionCandidate','source':src,'output':out,
      'vertices':len(obj.data.vertices),'correctedFingerPairsActual':len(corrected),'fingerPairTolerancePct':a.threshold,'fingerPairs':pairs,'boneMoves':bone_moves,
      'baseMorphTargets':len(V161.ALL),'bodyMorphs':len(V161.BODY),'faceMorphs':len(V161.FACE),'morphResults':results,
      'topologyEdited':False,'sourceOverwritten':False,'correctiveMorphsAuthored':0,
      'status':'FBX_EXPORTED_REQUIRES_REIMPORT_VALIDATION_VISUAL_STRESS_QA_UE5_VALIDATION'
    }
    with open(rep,'w',encoding='utf-8') as f: json.dump(payload,f,ensure_ascii=False,indent=2)
    print('IRONOATH_V169_PRODUCTION_CANDIDATE_EXPORTED',out)

if __name__=='__main__': main()
