import importlib.util,json,numpy as np
from pathlib import Path
from scipy.spatial import cKDTree
R=Path('/mnt/data/IronOath_v212_1E_FACE_STRUCTURAL_POLISH')
modpath=R/'06_Tools/FBX/Female_B_V211/BUILD_FEMALE_B_V211_REAL_MORPHS_PURE_FBX.py';spec=importlib.util.spec_from_file_location('m',modpath);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
fbx=R/'01_Character/01_Models/Female_B/GameMesh_v212_1E_FACE_STRUCTURAL_POLISH/IronOath_Female_B_v212_1E_FACE_STRUCTURAL_POLISH.fbx';_,_,nodes,_=m.load_fbx(fbx);objs=next(n for n in nodes if n.name=='Objects');mesh=next(c for c in objs.children if c.name=='Geometry' and len(c.props)>2 and c.props[2][1]=='Mesh');v=np.asarray(m.child(mesh,'Vertices').props[0][1],float).reshape(-1,3);pvi=np.asarray(m.child(mesh,'PolygonVertexIndex').props[0][1],np.int64)
adj=[[] for _ in range(len(v))];cur=[]
for x in pvi:
 if x<0:
  cur.append(int(-x-1));
  for a,b in zip(cur,cur[1:]+cur[:1]):adj[a].append(b);adj[b].append(a)
  cur=[]
 else:cur.append(int(x))
seen=np.zeros(len(v),bool);comps=[]
for i in range(len(v)):
 if seen[i]:continue
 st=[i];seen[i]=1;c=[]
 while st:
  a=st.pop();c.append(a)
  for b in adj[a]:
   if not seen[b]:seen[b]=1;st.append(b)
 comps.append(c)
main=np.array(max(comps,key=len));mm=np.zeros(len(v),bool);mm[main]=1
sp=np.ptp(v,axis=0);mins=v.min(0);h=int(np.argmax(sp));rem=[i for i in range(3) if i!=h];w=rem[int(np.argmax(sp[rem]))];H=(v[:,h]-mins[h])/sp[h];face=mm&(H>.80)&(H<.99)&(np.abs(v[:,w])<.115);inds=np.where(face)[0];pts=v[face];li=pts[:,w]<-.0005;ri=pts[:,w]>.0005;L=pts[li];Li=inds[li];Rv=pts[ri];Ri=inds[ri];center=(np.median(L[:,w])+np.median(Rv[:,w]))/2;Lr=L.copy();Lr[:,w]=2*center-Lr[:,w];dist,ix=cKDTree(Rv).query(Lr);candL=Li[dist>.008];candR=np.unique(Ri[ix[dist>.008]]);cand=np.unique(np.r_[candL,candR]).astype(int)
rep={'version':'v212.1E','method':'main-component head-front mirror nearest-point review','mirrorPlaneWidthAxisOffsetM':float(center),'leftSamples':int(len(dist)),'medianMismatchM':float(np.median(dist)),'p90MismatchM':float(np.quantile(dist,.9)),'p95MismatchM':float(np.quantile(dist,.95)),'p99MismatchM':float(np.quantile(dist,.99)),'maxMismatchM':float(dist.max()),'leftPointsOver8mm':int((dist>.008).sum()),'reviewVertexCountUniqueBothSides':int(len(cand)),'reviewVertexIndices':cand.tolist(),'policy':'REVIEW_ONLY_NO_AUTOMATIC_SYMMETRIZE'}
q=R/'07_QA/CURRENT_FEMALE_B/FEMALE_B_V212_1E_NEUTRAL_FACE_SYMMETRY_REVIEW.json';q.write_text(json.dumps(rep,indent=2),encoding='utf-8');(R/'01_Character/20_StrictOrder_V212_1E/STEP05B_NEUTRAL_FACE_SYMMETRY_REVIEW_V212_1E.json').write_text(json.dumps(rep,indent=2),encoding='utf-8')
script=R/'06_Tools/Blender/Female_B_CURRENT/25_NEUTRAL_FACE_SYMMETRY_REVIEW_V212_1E.py';script.write_text(f'''import bpy\nIDS={cand.tolist()}\no=next((x for x in bpy.context.scene.objects if x.type=="MESH"),None)\nif not o: raise RuntimeError("Female B mesh not found")\nvg=o.vertex_groups.get("IO_FACE_SYMMETRY_REVIEW") or o.vertex_groups.new(name="IO_FACE_SYMMETRY_REVIEW")\nvg.add(IDS,1.0,"REPLACE")\nbpy.context.view_layer.objects.active=o;o.select_set(True)\nbpy.ops.object.mode_set(mode="EDIT");bpy.ops.mesh.select_all(action="DESELECT");bpy.ops.object.mode_set(mode="OBJECT")\nfor i in IDS:\n if i < len(o.data.vertices): o.data.vertices[i].select=True\nbpy.ops.object.mode_set(mode="EDIT")\nprint("Selected neutral-face symmetry review vertices:",len(IDS))\n''',encoding='utf-8')
print(json.dumps({k:v for k,v in rep.items() if k!='reviewVertexIndices'},indent=2))
