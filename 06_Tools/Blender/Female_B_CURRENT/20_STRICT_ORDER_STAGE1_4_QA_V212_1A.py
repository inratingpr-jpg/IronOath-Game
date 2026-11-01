# IronOath v212.1A strict QA: no destructive edits.
import bpy, math, json
from pathlib import Path

EXPECTED_VERTS=38012
EXPECTED_BONES=61
EXPECTED_MORPHS=87
EXPECTED_HEIGHT=1.76

def project_root():
    try:
        t=bpy.context.space_data.text
        if t and t.filepath: return Path(bpy.path.abspath(t.filepath)).resolve().parents[3]
    except Exception: pass
    return Path(__file__).resolve().parents[3]

def components(mesh):
    n=len(mesh.data.vertices)
    adj=[set() for _ in range(n)]
    boundary=0
    ec={}
    for p in mesh.data.polygons:
        vs=list(p.vertices)
        for i,a in enumerate(vs):
            b=vs[(i+1)%len(vs)]
            adj[a].add(b); adj[b].add(a)
            e=(a,b) if a<b else (b,a)
            ec[e]=ec.get(e,0)+1
    boundary=sum(1 for v in ec.values() if v==1)
    seen=set(); sizes=[]
    for i in range(n):
        if i in seen: continue
        st=[i]; seen.add(i); c=0
        while st:
            u=st.pop(); c+=1
            for v in adj[u]:
                if v not in seen: seen.add(v); st.append(v)
        sizes.append(c)
    return sorted(sizes,reverse=True), boundary, sum(1 for v in ec.values() if v>2)

def main():
    meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
    arms=[o for o in bpy.context.scene.objects if o.type=='ARMATURE']
    mesh=max(meshes,key=lambda o:len(o.data.vertices))
    arm=max(arms,key=lambda o:len(o.data.bones))
    keys=list(mesh.data.shape_keys.key_blocks.keys()) if mesh.data.shape_keys else []
    # world-space bbox height
    pts=[mesh.matrix_world @ v.co for v in mesh.data.vertices]
    h=max(p.z for p in pts)-min(p.z for p in pts)
    sizes,boundary,nonman=components(mesh)
    print('=== IRONOATH v212.1A STRICT QA ===')
    print('verts',len(mesh.data.vertices),'bones',len(arm.data.bones),'morphs',max(0,len(keys)-1),'height',h)
    print('components',len(sizes),'largest',sizes[:10],'boundary',boundary,'nonmanifold>2',nonman)
    if len(mesh.data.vertices)!=EXPECTED_VERTS: raise RuntimeError('vertex mismatch')
    if len(arm.data.bones)!=EXPECTED_BONES: raise RuntimeError('bone mismatch')
    if max(0,len(keys)-1)!=EXPECTED_MORPHS: raise RuntimeError('morph mismatch')
    if abs(h-EXPECTED_HEIGHT)>0.03: print('WARNING: imported world height differs from 1.76m; inspect FBX unit conversion before any Apply Scale.')
    report=project_root()/'01_Character/20_StrictOrder_V212_1A/STRICT_ORDER_STATUS_V212_1A.json'
    if report.exists():
        txt=bpy.data.texts.get('IRONOATH_STRICT_ORDER_STATUS') or bpy.data.texts.new('IRONOATH_STRICT_ORDER_STATUS')
        txt.clear(); txt.write(report.read_text(encoding='utf-8'))
    print('NEXT: STEP 2 hands/fingers. Do not jump to face or FaceAnim yet.')

if __name__=='__main__': main()
