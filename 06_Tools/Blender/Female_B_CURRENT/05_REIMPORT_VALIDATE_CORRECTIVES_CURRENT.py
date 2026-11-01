# IronOath v176 — reimport validation for the exported Female B FBX with 74 base + 13 corrective morphs.
import bpy, sys, os, json, argparse, math
EXPECTED_VERTS=38012
EXPECTED_BASE=74
CORRECTIVES=[
 'Corrective_Shoulder_Raise_L','Corrective_Shoulder_Raise_R','Corrective_Elbow_Flex_L','Corrective_Elbow_Flex_R',
 'Corrective_Knee_Flex_L','Corrective_Knee_Flex_R','Corrective_Squat_Pelvis','Corrective_Lunge_Hip_L','Corrective_Lunge_Hip_R',
 'Corrective_Torso_Twist_L','Corrective_Torso_Twist_R','Corrective_Torso_Bend_Fwd','Corrective_Seated_Hip'
]
PAIR_NAMES=[
 ('Corrective_Shoulder_Raise_L','Corrective_Shoulder_Raise_R'),('Corrective_Elbow_Flex_L','Corrective_Elbow_Flex_R'),
 ('Corrective_Knee_Flex_L','Corrective_Knee_Flex_R'),('Corrective_Lunge_Hip_L','Corrective_Lunge_Hip_R'),
 ('Corrective_Torso_Twist_L','Corrective_Torso_Twist_R')
]
def args():
 av=sys.argv; av=av[av.index('--')+1:] if '--' in av else []
 p=argparse.ArgumentParser(); p.add_argument('--input',required=True); p.add_argument('--report',required=True); return p.parse_args(av)
def clear():
 if bpy.context.object and bpy.context.object.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
 bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
def mesh():
 ms=[o for o in bpy.context.scene.objects if o.type=='MESH' and len(o.data.vertices)==EXPECTED_VERTS]
 if not ms: raise RuntimeError('Reimport: 38012-vertex mesh not found')
 return max(ms,key=lambda o:len(o.data.polygons))
def main():
 a=args(); src=os.path.abspath(a.input); rep=os.path.abspath(a.report)
 clear(); bpy.ops.import_scene.fbx(filepath=src,automatic_bone_orientation=False)
 obj=mesh(); keys=obj.data.shape_keys
 if not keys or 'Basis' not in keys.key_blocks: raise RuntimeError('Reimport: Basis missing')
 basis=keys.key_blocks['Basis']; names=[k.name for k in keys.key_blocks]
 # Critical import QA: FBX must open in a neutral character state.
 nonNeutral=[{'name':k.name,'value':float(k.value)} for k in keys.key_blocks if k.name!='Basis' and abs(k.value)>1e-6]
 base=[n for n in names if n!='Basis' and not n.startswith('Corrective_')]
 missing=[n for n in CORRECTIVES if n not in names]
 coords=[v.co for v in obj.data.vertices]; xs=[v.x for v in coords]; ys=[v.y for v in coords]; zs=[v.z for v in coords]
 H=max(max(xs)-min(xs),max(ys)-min(ys),max(zs)-min(zs),1e-6)
 stats={}; failed=[]
 for n in CORRECTIVES:
  if n not in keys.key_blocks:
   failed.append(n); continue
  kb=keys.key_blocks[n]; ch=0; maxd=0.; sumd=0.
  for i in range(EXPECTED_VERTS):
   d=(kb.data[i].co-basis.data[i].co).length
   if d>1e-6: ch+=1; maxd=max(maxd,d); sumd+=d
  ratio=maxd/H; ok=ch>=32 and ratio>=0.00015 and ratio<=0.035
  stats[n]={'changedVertices':ch,'maxDelta':maxd,'maxDeltaHeightRatio':ratio,'meanChangedDelta':sumd/ch if ch else 0.0,'pass':ok}
  if not ok: failed.append(n)
 pairAudit=[]
 for l,r in PAIR_NAMES:
  if l in stats and r in stats:
   a1=stats[l]['meanChangedDelta']; a2=stats[r]['meanChangedDelta']; den=max(a1,a2,1e-9)
   asym=abs(a1-a2)/den*100.0
   c1=stats[l]['changedVertices']; c2=stats[r]['changedVertices']; cden=max(c1,c2,1)
   casym=abs(c1-c2)/cden*100.0
   pairAudit.append({'left':l,'right':r,'meanDeltaAsymPct':asym,'changedVertexCountAsymPct':casym,'warning':asym>25.0 or casym>35.0})
 payload={'version':'v184','source':src,'vertices':len(obj.data.vertices),'baseMorphTargetsDetected':len(base),'correctiveTargetsDetected':len([n for n in CORRECTIVES if n in names]),'totalNonBasisShapeKeys':len(names)-1,'nonNeutralDefaults':nonNeutral,'correctiveStats':stats,'pairAudit':pairAudit,'failed':failed,'status':'PASS_REIMPORT_NEUTRAL_DEFAULTS_GEOMETRY_VISUAL_STRESS_QA_REQUIRED' if not failed and not nonNeutral and len(base)>=EXPECTED_BASE else 'FAIL'}
 os.makedirs(os.path.dirname(rep),exist_ok=True); json.dump(payload,open(rep,'w',encoding='utf-8'),ensure_ascii=False,indent=2)
 if len(base)<EXPECTED_BASE: raise RuntimeError(f'Reimport: base morph count {len(base)} < {EXPECTED_BASE}')
 if nonNeutral: raise RuntimeError('Reimport: non-neutral morph defaults: '+', '.join(f"{x['name']}={x['value']:.3f}" for x in nonNeutral[:12]))
 if failed: raise RuntimeError('Reimport corrective failure: '+', '.join(failed))
 print('IRONOATH_V176_REIMPORT_PASS',src)
if __name__=='__main__': main()
