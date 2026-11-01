import importlib.util, json, shutil, re, hashlib, zipfile, os
from pathlib import Path
import numpy as np
from scipy.sparse import csr_matrix
SRC=Path('/mnt/data/v2121d/unzip/IronOath_v212_1D_BOUNDARY_SEAM_QA')
OUT=Path('/mnt/data/IronOath_v212_1E_FACE_STRUCTURAL_POLISH')
if OUT.exists(): shutil.rmtree(OUT)
shutil.copytree(SRC,OUT)
modpath=SRC/'06_Tools/FBX/Female_B_V211/BUILD_FEMALE_B_V211_REAL_MORPHS_PURE_FBX.py'
spec=importlib.util.spec_from_file_location('fbxmod',modpath); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
old=OUT/'01_Character/01_Models/Female_B/GameMesh_v212_1D_SEAM_QA/IronOath_Female_B_v212_1D_SEAM_QA.fbx'
arch=OUT/'01_Character/99_SourceArchive/Female_B_v212_1D_SEAM_QA_BACKUP'; arch.mkdir(parents=True,exist_ok=True); shutil.move(str(old),str(arch/old.name)); shutil.rmtree(old.parent,ignore_errors=True)
newdir=OUT/'01_Character/01_Models/Female_B/GameMesh_v212_1E_FACE_STRUCTURAL_POLISH';newdir.mkdir(parents=True,exist_ok=True);newfbx=newdir/'IronOath_Female_B_v212_1E_FACE_STRUCTURAL_POLISH.fbx'
header,ver,nodes,footer=m.load_fbx(arch/old.name); objs=next(n for n in nodes if n.name=='Objects'); mesh=next(c for c in objs.children if c.name=='Geometry' and len(c.props)>2 and c.props[2][1]=='Mesh')
verts=np.asarray(m.child(mesh,'Vertices').props[0][1],float).reshape(-1,3); pvi=np.asarray(m.child(mesh,'PolygonVertexIndex').props[0][1],np.int64)
polys=[];cur=[]
for x in pvi:
    if x<0:cur.append(int(-x-1));polys.append(cur);cur=[]
    else:cur.append(int(x))
edges=set()
for p in polys:
    for a,b in zip(p,p[1:]+p[:1]):
        if a!=b:edges.add(tuple(sorted((a,b))))
edges=np.array(sorted(edges),np.int64);L0=np.linalg.norm(verts[edges[:,0]]-verts[edges[:,1]],axis=1)
sp=np.ptp(verts,axis=0);mins=verts.min(0);h=int(np.argmax(sp));H=(verts[:,h]-mins[h])/sp[h];head=H>.78
robust=head[edges[:,0]]&head[edges[:,1]]&(L0>0.001)
# head-only normalized adjacency sparse
rows=[];cols=[]
for a,b in edges:
    if head[a] and head[b]:rows.extend([int(a),int(b)]);cols.extend([int(b),int(a)])
data=np.ones(len(rows),float);A=csr_matrix((data,(rows,cols)),shape=(len(verts),len(verts)));deg=np.asarray(A.sum(1)).ravel(); inv=np.zeros_like(deg);inv[deg>0]=1/deg[deg>0];W=csr_matrix((inv,(np.arange(len(verts)),np.arange(len(verts)))),shape=A.shape)@A
lims=json.loads((OUT/'01_Character/18_FinalPolish_V212/FEMALE_B_MORPH_SAFE_LIMITS_V212.json').read_text())['limits']
shape_nodes={};orig={}
for c in objs.children:
    if c.name=='Geometry' and len(c.props)>2 and c.props[2][1]=='Shape':
        nm=m.clean_name(c.props[1][1]);shape_nodes[nm]=c;ix=np.asarray(m.child(c,'Indexes').props[0][1],np.int64);vals=np.asarray(m.child(c,'Vertices').props[0][1],float).reshape(-1,3);d=np.zeros_like(verts);d[ix]=vals;orig[nm]=d

def mm(nm,d):
    out={}
    for vn in ('min','max'):
        val=float(lims[nm][vn]);P=verts+d*val;L=np.linalg.norm(P[edges[:,0]]-P[edges[:,1]],axis=1);r=np.ones_like(L0);ok=L0>1e-12;r[ok]=L[ok]/L0[ok];rr=r[robust];out[vn]={'minRatio':float(rr.min()),'maxRatio':float(rr.max()),'below060':int((rr<.60).sum()),'above170':int((rr>1.70).sum())}
    return out
def safe(z):return all(v['below060']==0 and v['above170']==0 for v in z.values())
def smooth(d):
    active=(np.linalg.norm(d,axis=1)>1e-12)&head;work=active.copy()
    for _ in range(2): work|=(np.asarray((A@work.astype(float))).ravel()>0)&head
    x=d.copy(); mask=work[:,None]
    for _ in range(20): x=((1-.5)*x+.5*(W@x))*mask
    a=np.sqrt(np.mean(np.sum(d[active]**2,axis=1)));b=np.sqrt(np.mean(np.sum(x[active]**2,axis=1)))
    if b>1e-12:x*=a/b
    return x
def fac(nm,d):
    if safe(mm(nm,d)):return 1.0
    lo,hi=0.,1.
    for _ in range(36):
        md=(lo+hi)/2
        if safe(mm(nm,d*md)):lo=md
        else:hi=md
    return lo
report={'version':'v212.1E','stage':5,'source':'v212.1D','neutralGeometryChanged':False,'topologyChanged':False,'thresholds':{'baseEdgeMinM':0.001,'ratioMin':.60,'ratioMax':1.70,'smoothingIterations':20,'lambda':.5},'morphs':{}}
changed=[]
for nm in m.FACE:
    d=orig[nm];before=mm(nm,d)
    if safe(before):final=d.copy();f=1.;did=False
    else:
        sd=smooth(d);f=fac(nm,sd);final=sd*f;did=True;changed.append(nm)
    after=mm(nm,final);sn=shape_nodes[nm];ix=np.where(np.linalg.norm(final,axis=1)>1e-12)[0].astype(np.int32);vals=final[ix].astype(np.float64).reshape(-1)
    m.child(sn,'Indexes').props[0]=('i',ix);m.child(sn,'Vertices').props[0]=('d',vals);nr=m.child(sn,'Normals');
    if nr is not None:nr.props[0]=('d',np.zeros_like(vals))
    report['morphs'][nm]={'changed':did,'factor':float(f),'before':before,'after':after,'changedVerticesBefore':int((np.linalg.norm(d,axis=1)>1e-12).sum()),'changedVerticesAfter':int(len(ix)),'maxDeltaBeforeM':float(np.linalg.norm(d,axis=1).max()),'maxDeltaAfterM':float(np.linalg.norm(final,axis=1).max())}
report['changedMorphs']=changed;report['changedMorphCount']=len(changed);report['safeAfterCount']=sum(safe(report['morphs'][n]['after']) for n in m.FACE);report['status']='PASS' if report['safeAfterCount']==36 else 'REVIEW'
m.save_fbx(newfbx,header,ver,nodes,footer)
# reparse basic structural checks
_,_,nn,_=m.load_fbx(newfbx);oo=next(n for n in nn if n.name=='Objects');me=next(c for c in oo.children if c.name=='Geometry' and len(c.props)>2 and c.props[2][1]=='Mesh');assert np.array_equal(np.asarray(m.child(me,'Vertices').props[0][1]).reshape(-1,3),verts);assert np.array_equal(np.asarray(m.child(me,'PolygonVertexIndex').props[0][1]),pvi)
sh=[c for c in oo.children if c.name=='Geometry' and len(c.props)>2 and c.props[2][1]=='Shape'];assert len(sh)==87
# nonface unchanged
for c in sh:
    nm=m.clean_name(c.props[1][1])
    if nm not in m.FACE:
        ix=np.asarray(m.child(c,'Indexes').props[0][1],np.int64);va=np.asarray(m.child(c,'Vertices').props[0][1],float).reshape(-1,3);d=np.zeros_like(verts);d[ix]=va;assert np.array_equal(d,orig[nm]),nm
# reports and tools
qa=OUT/'07_QA/CURRENT_FEMALE_B';qa.mkdir(parents=True,exist_ok=True);(qa/'FEMALE_B_V212_1E_FACE_STRUCTURAL_POLISH_QA.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
st=OUT/'01_Character/20_StrictOrder_V212_1E';st.mkdir(parents=True,exist_ok=True);(st/'STEP05_FACE_STRUCTURAL_POLISH_V212_1E.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
bt=OUT/'06_Tools/Blender/Female_B_CURRENT';preview=bt/'24_FACE_STRUCTURAL_VISUAL_QA_V212_1E.py';preview.write_text("""import bpy\nFACE=%r\no=next((x for x in bpy.context.scene.objects if x.type=='MESH' and x.data.shape_keys),None)\nif not o: raise RuntimeError('Female B mesh with shape keys not found')\nmissing=[n for n in FACE if n not in o.data.shape_keys.key_blocks]\nif missing: raise RuntimeError('Missing: '+', '.join(missing))\nfor kb in o.data.shape_keys.key_blocks: kb.value=0\nfor i,n in enumerate(FACE):\n kb=o.data.shape_keys.key_blocks[n];f=1+i*10;kb.keyframe_insert('value',frame=f-1);kb.value=.45;kb.keyframe_insert('value',frame=f+3);kb.value=0;kb.keyframe_insert('value',frame=f+7)\nbpy.context.scene.frame_start=1;bpy.context.scene.frame_end=1+len(FACE)*10\nprint('v212.1E face visual QA ready',len(FACE))\n"""%m.FACE,encoding='utf-8')
# update runner path
runner=bt/'00_RUN_IN_BLENDER_UI_CURRENT.py'
if runner.exists():
 s=runner.read_text(errors='ignore');s=s.replace('GameMesh_v212_1D_SEAM_QA/IronOath_Female_B_v212_1D_SEAM_QA.fbx','GameMesh_v212_1E_FACE_STRUCTURAL_POLISH/IronOath_Female_B_v212_1E_FACE_STRUCTURAL_POLISH.fbx').replace('v212.1D','v212.1E');runner.write_text(s,encoding='utf-8')
# schema/build
prev=OUT/'01_Character/00_Schema/FEMALE_B_ACTIVE_ASSET_V212_1D.json'
if prev.exists():prev.rename(prev.with_name('FEMALE_B_ACTIVE_ASSET_V212_1D_ARCHIVED.json'))
(OUT/'01_Character/00_Schema/FEMALE_B_ACTIVE_ASSET_V212_1E.json').write_text(json.dumps({'version':'v212.1E','activeFbx':str(newfbx.relative_to(OUT)).replace('\\','/'),'vertices':38012,'morphTargets':87,'faceMorphs':36,'skeletonBones':61,'baseHeightM':1.76,'status':'ACTIVE_PREBLENDER_STAGE05'},indent=2),encoding='utf-8')
oldcb=OUT/'00_Project/CURRENT_BUILD_V212_1D.json'
if oldcb.exists():oldcb.rename(oldcb.with_name('CURRENT_BUILD_V212_1D_ARCHIVED.json'))
(OUT/'00_Project/CURRENT_BUILD_V212_1E.json').write_text(json.dumps({'version':'v212.1E','base':'v212.1D','strictOrderStage':5,'activeFemaleB':str(newfbx.relative_to(OUT)).replace('\\','/'),'changedFaceMorphs':len(changed),'safeFaceMorphsAfter':report['safeAfterCount'],'note':'neutral face unchanged; only unsafe face morph delta fields stabilized'},indent=2),encoding='utf-8')
(OUT/'README_FIRST_V212_1E_RU.txt').write_text('IRONOATH v212.1E — FACE STRUCTURAL POLISH\n\nЭтап №5. Нейтральная геометрия лица не менялась. Технически нестабильные face morph delta-поля сглажены и ограничены по деформации рёбер. 36 face morphs / 87 total сохранены. Следом Blender visual pass: форма головы, глаза/веки, нос, губы, подбородок/челюсть, щёки/виски.\n',encoding='utf-8')
# update launcher name
bat=OUT/'START_IRONOATH_V212_1D_PREBLENDER.bat'
if bat.exists():bat.rename(OUT/'START_IRONOATH_V212_1E_PREBLENDER.bat')
# remove caches
for p in list(OUT.rglob('__pycache__')):shutil.rmtree(p,ignore_errors=True)
for p in list(OUT.rglob('*.pyc')):p.unlink(missing_ok=True)
# validate text sources
jerr=[];jcnt=0
for p in OUT.rglob('*.json'):
 jcnt+=1
 try:json.loads(p.read_text(encoding='utf-8'))
 except Exception as e:jerr.append((str(p.relative_to(OUT)),str(e)))
perr=[];pc=0
for p in OUT.rglob('*.py'):
 pc+=1
 try:compile(p.read_text(encoding='utf-8'),'x','exec')
 except Exception as e:perr.append((str(p.relative_to(OUT)),str(e)))
active=list((OUT/'01_Character/01_Models/Female_B').rglob('*.fbx'))
# animation tree hash
def treehash(root):
 h=hashlib.sha256()
 for p in sorted(root.rglob('*')):
  if p.is_file():h.update(str(p.relative_to(root)).encode());h.update(hashlib.sha256(p.read_bytes()).digest())
 return h.hexdigest()
anim_hash=treehash(OUT/'02_Animation');src_anim_hash=treehash(SRC/'02_Animation')
pack={'jsonCount':jcnt,'jsonErrors':jerr,'pythonCount':pc,'pythonErrors':perr,'activeFbxCount':len(active),'activeFbx':[str(p.relative_to(OUT)) for p in active],'animationTreeHashUnchanged':anim_hash==src_anim_hash,'faceQAStatus':report['status'],'changedFaceMorphCount':len(changed)}
(OUT/'07_QA/V212_1E_FINAL_PACKAGE_QA.json').write_text(json.dumps(pack,indent=2),encoding='utf-8')
print(json.dumps(pack,indent=2));print('CHANGED',changed)
