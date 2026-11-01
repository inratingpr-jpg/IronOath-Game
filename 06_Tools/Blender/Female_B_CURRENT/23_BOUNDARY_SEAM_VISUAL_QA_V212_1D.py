# IronOath v212.1D - strict STEP 4 boundary/seam visual QA. No geometry edits.
import bpy, json
from pathlib import Path
CONFIRMED={0,1,2,3,4,5,7,9,10}; PROBABLE={8}; REVIEW={6}

def project_root():
    try:
        t=bpy.context.space_data.text
        if t and t.filepath: return Path(bpy.path.abspath(t.filepath)).resolve().parents[3]
    except Exception: pass
    return Path(__file__).resolve().parents[3]

def boundary_groups(obj):
    me=obj.data; ec={}; adj={}
    for p in me.polygons:
        vs=list(p.vertices)
        for i,a in enumerate(vs):
            b=vs[(i+1)%len(vs)]; e=(a,b) if a<b else (b,a); ec[e]=ec.get(e,0)+1
    edges=[e for e,c in ec.items() if c==1]
    # Largest connected mesh component first, then its boundary only.
    vadj=[set() for _ in me.vertices]
    for p in me.polygons:
        vs=list(p.vertices)
        for i,a in enumerate(vs): b=vs[(i+1)%len(vs)]; vadj[a].add(b); vadj[b].add(a)
    seen=set(); comps=[]
    for i in range(len(me.vertices)):
        if i in seen: continue
        st=[i]; seen.add(i); g=[]
        while st:
            u=st.pop(); g.append(u)
            for v in vadj[u]:
                if v not in seen: seen.add(v); st.append(v)
        comps.append(g)
    main=set(max(comps,key=len))
    medges=[e for e in edges if e[0] in main and e[1] in main]
    badj={}
    for a,b in medges: badj.setdefault(a,set()).add(b); badj.setdefault(b,set()).add(a)
    bseen=set(); gs=[]
    for s in badj:
        if s in bseen: continue
        st=[s]; bseen.add(s); g=[]
        while st:
            u=st.pop(); g.append(u)
            for v in badj[u]:
                if v not in bseen: bseen.add(v); st.append(v)
        gs.append(g)
    return sorted(gs,key=lambda g:(-len(g),min(g))), edges

def vg(obj,name,verts):
    old=obj.vertex_groups.get(name)
    if old: obj.vertex_groups.remove(old)
    g=obj.vertex_groups.new(name=name); g.add(list(verts),1.0,'REPLACE'); return g

def main():
    meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
    if not meshes: raise RuntimeError('No mesh in scene. Run 00_RUN_IN_BLENDER_UI_CURRENT.py first.')
    obj=max(meshes,key=lambda o:len(o.data.vertices)); groups, all_edges=boundary_groups(obj)
    if len(groups)!=11 or sum(len(g) for g in groups)!=77: raise RuntimeError(f'Unexpected main boundaries: {len(groups)} loops / {sum(len(g) for g in groups)} vertices')
    cats={'CONFIRMED':set(),'PROBABLE':set(),'REVIEW':set()}
    for i,g in enumerate(groups):
        name=f'IO_SEAM_MAIN_{i:02d}_' + ('CONFIRMED_TECH' if i in CONFIRMED else 'PROBABLE_TECH' if i in PROBABLE else 'REVIEW_GAP')
        vg(obj,name,g)
        cats['CONFIRMED' if i in CONFIRMED else 'PROBABLE' if i in PROBABLE else 'REVIEW'].update(g)
    vg(obj,'IO_SEAM_CONFIRMED_TECH_ALL',cats['CONFIRMED'])
    vg(obj,'IO_SEAM_PROBABLE_TECH_ALL',cats['PROBABLE'])
    reviewg=vg(obj,'IO_SEAM_REVIEW_GAP_LOOP06',cats['REVIEW'])
    # Select only the unresolved 6-edge loop.
    bpy.context.view_layer.objects.active=obj; obj.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT')
    for i in cats['REVIEW']: obj.data.vertices[i].select=True
    bpy.ops.object.mode_set(mode='EDIT')
    print('IRONOATH_V212_1D_SEAM_QA_PASS mainLoops=11 mainBoundary=77 totalBoundary=',len(all_edges),'reviewLoop=6 reviewVerts=',len(cats['REVIEW']))
    print('Inspect selected loop visually. DO NOT Fill/Weld until its function is confirmed.')

if __name__=='__main__': main()
