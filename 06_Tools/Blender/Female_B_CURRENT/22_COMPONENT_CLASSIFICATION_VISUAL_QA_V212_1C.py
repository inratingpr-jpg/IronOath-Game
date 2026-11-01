# IronOath v212.1C — Stage 03 connected-component visual QA.
# Diagnostic only. Creates vertex groups and selects ONLY REVIEW components. Deletes nothing.
import bpy, json, math
from pathlib import Path
from collections import deque
EXPECTED_VERTS=38012
EXPECTED_COMPONENTS=43

def here():
    try:
        t=bpy.context.space_data.text
        if t and t.filepath: return Path(bpy.path.abspath(t.filepath)).resolve().parent
    except Exception: pass
    return Path(__file__).resolve().parent

def main():
    project=here().parents[2]
    rp=project/'01_Character/20_StrictOrder_V212_1C/STEP03_COMPONENT_CLASSIFICATION_V212_1C.json'
    report=json.loads(rp.read_text(encoding='utf-8'))
    meshes=[o for o in bpy.context.scene.objects if o.type=='MESH' and len(o.data.vertices)==EXPECTED_VERTS]
    if not meshes: raise RuntimeError('Female B 38012-vertex mesh not found')
    obj=max(meshes,key=lambda o:len(o.data.shape_keys.key_blocks) if o.data.shape_keys else 0)
    me=obj.data
    if obj.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
    adj=[[] for _ in me.vertices]
    for e in me.edges:
        a,b=e.vertices; adj[a].append(b); adj[b].append(a)
    seen=set(); comps=[]
    for start in range(len(me.vertices)):
        if start in seen: continue
        q=deque([start]); seen.add(start); ids=[]
        while q:
            cur=q.popleft(); ids.append(cur)
            for nb in adj[cur]:
                if nb not in seen: seen.add(nb); q.append(nb)
        co=[me.vertices[i].co for i in ids]
        centroid=[sum(float(c[j]) for c in co)/len(co) for j in range(3)]
        comps.append({'ids':ids,'size':len(ids),'centroid':centroid})
    comps.sort(key=lambda c:c['size'],reverse=True)
    if len(comps)!=EXPECTED_COMPONENTS: raise RuntimeError(f'Components {len(comps)} != {EXPECTED_COMPONENTS}')
    maincomp=comps[0]
    expected=report['components']
    unmatched=set(range(1,len(comps)))
    mapping={}
    # Robust match: same vertex count, nearest centroid.
    for rec in expected:
        ec=rec['centroid_m']; size=rec['vertices']
        candidates=[i for i in unmatched if comps[i]['size']==size]
        if not candidates: raise RuntimeError(f'No component size match for report component {rec["component"]}')
        best=min(candidates,key=lambda i:sum((comps[i]['centroid'][j]-ec[j])**2 for j in range(3)))
        dist=math.sqrt(sum((comps[best]['centroid'][j]-ec[j])**2 for j in range(3)))
        if dist>0.02: raise RuntimeError(f'Centroid mismatch component {rec["component"]}: {dist:.4f} m')
        mapping[rec['component']]=best; unmatched.remove(best)
    # Clear only our own QA groups.
    for vg in list(obj.vertex_groups):
        if vg.name.startswith('IO_CC_'): obj.vertex_groups.remove(vg)
    review_ids=set(); keep_ids=set()
    for rec in expected:
        comp=comps[mapping[rec['component']]]
        decision=rec['decision']
        name=f'IO_CC_{decision}_{rec["component"]:02d}_{rec["vertices"]}v'
        vg=obj.vertex_groups.new(name=name); vg.add(comp['ids'],1.0,'REPLACE')
        if decision.startswith('REVIEW_'): review_ids.update(comp['ids'])
        else: keep_ids.update(comp['ids'])
    # Main body group too.
    vg=obj.vertex_groups.new(name=f'IO_CC_KEEP_MAIN_{len(maincomp["ids"])}v'); vg.add(maincomp['ids'],1.0,'REPLACE')
    # Select only review islands.
    bpy.context.view_layer.objects.active=obj; obj.select_set(True)
    for v in me.vertices: v.select=(v.index in review_ids)
    me.update(); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='VERT')
    print('IRONOATH_V212_1C_COMPONENT_QA')
    print('TOTAL_COMPONENTS',len(comps),'REVIEW_COMPONENTS',len(report['visualReviewComponents']),'REVIEW_VERTS',len(review_ids))
    print('SELECTED_REVIEW_IDS',report['visualReviewComponents'])
    def draw(self,ctx):
        self.layout.label(text=f'Total components: {len(comps)}')
        self.layout.label(text=f'Review components: {len(report["visualReviewComponents"])} / {len(review_ids)} vertices')
        self.layout.label(text='Orange selection = REVIEW only. Nothing deleted.')
    bpy.context.window_manager.popup_menu(draw,title='IronOath v212.1C — Component QA',icon='INFO')
if __name__=='__main__': main()
