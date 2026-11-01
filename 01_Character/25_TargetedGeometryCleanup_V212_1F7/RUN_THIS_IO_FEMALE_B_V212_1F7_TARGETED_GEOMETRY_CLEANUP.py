# IronOath Female B v212.1F7 — TARGETED GEOMETRY CLEANUP
# Blender 4.x / 5.x
# Requires v212.1F6. Targets side-cheek/ear transition high-frequency spikes.
# Conservative: topology, bones, weights, UVs, materials and morph DELTAS are preserved.

import bpy
from mathutils import Vector
import math

VERSION = "v212.1F7"
REQUIRES = "v212.1F6"
EXPECTED_VERTICES = 38012
BACKUP_COLLECTION = "_IO_BACKUP_v212_1F7"
REPORT_TEXT = "IO_V212_1F7_TARGETED_GEOMETRY_REPORT.txt"
GROUP_NAME = "IO_F7_TARGETED_CHEEK_EAR_REGION"

# Region and safety tuning. Values are normalized to the detected main body/head dimensions.
HEAD_START = 0.835
HEAD_END = 0.985
LOWER_FACE_MIN = 0.855
LOWER_FACE_MAX = 0.945
SIDE_MIN = 0.50
SIDE_MAX = 0.98
FRONT_MIN = -0.05
FRONT_MAX = 0.88
CURVATURE_TRIGGER = 0.135
MAX_STRENGTH = 0.16
MAX_DISPLACEMENT_FRAC = 0.00042  # <= 0.042% body height per pass
PASSES = 2
MIN_NEIGHBORS = 4


def log(lines, msg):
    lines.append(str(msg))
    print(f"[IronOath {VERSION}]", msg)


def smoothstep(a, b, x):
    if b <= a:
        return 0.0
    t = max(0.0, min(1.0, (x-a)/(b-a)))
    return t*t*(3.0-2.0*t)


def find_target(lines):
    cands=[]
    for o in bpy.context.scene.objects:
        if o.type == 'MESH' and len(o.data.vertices) == EXPECTED_VERTICES and o.get('IronOath_PolishVersion') == REQUIRES:
            cands.append(o)
    active=bpy.context.view_layer.objects.active
    if active in cands:
        log(lines, f"Target verified (active F6): {active.name}")
        return active
    if len(cands)==1:
        log(lines, f"Target verified (unique F6): {cands[0].name}")
        return cands[0]
    if not cands:
        raise RuntimeError("Не найден Female B v212.1F6. F7 запускается только поверх подтверждённого F6.")
    raise RuntimeError("Найдено несколько Female B v212.1F6. Выделите рабочий Mesh и запустите F7 снова.")


def ensure_object_mode(obj):
    if bpy.context.object and bpy.context.object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj


def ensure_backup(obj, lines):
    coll=bpy.data.collections.get(BACKUP_COLLECTION)
    if coll is None:
        coll=bpy.data.collections.new(BACKUP_COLLECTION)
        bpy.context.scene.collection.children.link(coll)
    name=obj.name+"__BACKUP_PRE_"+VERSION.replace('.','_')
    ex=bpy.data.objects.get(name)
    if ex:
        log(lines, f"Backup уже существует: {ex.name}")
        return ex
    dup=obj.copy(); dup.data=obj.data.copy(); dup.name=name
    coll.objects.link(dup); dup.hide_set(True); dup.hide_render=True
    log(lines, f"Создан скрытый backup: {dup.name}")
    return dup


def adjacency(mesh):
    adj=[set() for _ in mesh.vertices]
    for e in mesh.edges:
        a,b=e.vertices; adj[a].add(b); adj[b].add(a)
    return adj


def components(adj):
    seen=bytearray(len(adj)); out=[]
    for s in range(len(adj)):
        if seen[s]: continue
        stack=[s]; seen[s]=1; comp=[]
        while stack:
            i=stack.pop(); comp.append(i)
            for n in adj[i]:
                if not seen[n]: seen[n]=1; stack.append(n)
        out.append(comp)
    out.sort(key=len, reverse=True)
    return out


def detect_axes(coords, main):
    spans=[]
    for a in range(3):
        vals=[coords[i][a] for i in main]
        spans.append(max(vals)-min(vals))
    vertical=max(range(3), key=lambda a: spans[a])
    others=[a for a in range(3) if a != vertical]
    return vertical, others, spans


def head_frame(coords, main, vertical, others):
    vals=[coords[i][vertical] for i in main]
    vmin,vmax=min(vals),max(vals); H=max(vmax-vmin,1e-9)
    head=[i for i in main if HEAD_START <= (coords[i][vertical]-vmin)/H <= HEAD_END]
    if len(head)<500:
        raise RuntimeError(f"Недостаточно head vertices для F7: {len(head)}")
    center=Vector((0,0,0))
    for i in head: center += coords[i]
    center /= len(head)
    hs={}
    for a in others:
        vv=[coords[i][a] for i in head]; hs[a]=max(vv)-min(vv)
    lateral=max(others, key=lambda a: hs[a])
    depth=[a for a in others if a != lateral][0]
    halfw=max(hs[lateral]*0.5,1e-9)
    depthspan=max(hs[depth],1e-9)
    # Infer front sign from central-lateral upper/mid face. The nose/front should be the stronger depth extreme.
    central=[]
    for i in head:
        h=(coords[i][vertical]-vmin)/H
        lat=abs((coords[i][lateral]-center[lateral])/halfw)
        if 0.865 <= h <= 0.945 and lat < 0.33:
            central.append(i)
    if not central:
        central=head
    pos=max(coords[i][depth]-center[depth] for i in central)
    neg=max(center[depth]-coords[i][depth] for i in central)
    front_sign=1.0 if pos >= neg else -1.0
    return dict(vmin=vmin,vmax=vmax,H=H,head=head,center=center,lateral=lateral,depth=depth,
                halfw=halfw,depthspan=depthspan,front_sign=front_sign)


def candidate_weights(coords, adj, mainset, frame, lines):
    v=frame
    weights={}; raw=[]
    for i in mainset:
        h=(coords[i][v['vertical']]-v['vmin'])/v['H'] if 'vertical' in v else 0
    # vertical is injected below
    for i in mainset:
        h=(coords[i][v['vertical']]-v['vmin'])/v['H']
        if not (LOWER_FACE_MIN <= h <= LOWER_FACE_MAX): continue
        lat=abs((coords[i][v['lateral']]-v['center'][v['lateral']])/v['halfw'])
        if not (SIDE_MIN <= lat <= SIDE_MAX): continue
        front=v['front_sign']*(coords[i][v['depth']]-v['center'][v['depth']]) / max(v['depthspan']*0.5,1e-9)
        if not (FRONT_MIN <= front <= FRONT_MAX): continue
        nbr=[n for n in adj[i] if n in mainset]
        if len(nbr)<MIN_NEIGHBORS: continue
        co=coords[i]; avg=Vector((0,0,0)); mean=0.0
        for n in nbr:
            avg += coords[n]; mean += (coords[n]-co).length
        avg/=len(nbr); mean/=len(nbr)
        if mean<=1e-12: continue
        lap=(avg-co); curv=lap.length/mean
        if curv < CURVATURE_TRIGGER: continue
        # Strongest around the visible cheek/ear transition, weaker near eye/jaw bounds.
        side_w=smoothstep(SIDE_MIN, 0.72, lat) * (1.0-smoothstep(0.90, SIDE_MAX, lat))
        h_w=smoothstep(LOWER_FACE_MIN, 0.885, h) * (1.0-smoothstep(0.925, LOWER_FACE_MAX, h))
        curv_w=max(0.0,min(1.0,(curv-CURVATURE_TRIGGER)/0.22))
        w=max(0.0,min(1.0, side_w*h_w*(0.35+0.65*curv_w)))
        if w>0.02:
            weights[i]=w; raw.append((curv,i,lat,h,front))
    raw.sort(reverse=True)
    log(lines, f"F7 candidate vertices: {len(weights)}")
    if raw:
        log(lines, "Top curvature candidates: "+", ".join(f"{i}:c={c:.3f}" for c,i,_,_,_ in raw[:8]))
    return weights


def make_group(obj, weights, lines):
    old=obj.vertex_groups.get(GROUP_NAME)
    if old: obj.vertex_groups.remove(old)
    vg=obj.vertex_groups.new(name=GROUP_NAME)
    for i,w in weights.items(): vg.add([i],float(w),'REPLACE')
    log(lines, f"Vertex group: {GROUP_NAME} ({len(weights)} vertices)")


def smooth_local_polygons(mesh, weights, lines):
    region=set(weights); changed=0; touched=0
    for p in mesh.polygons:
        hit=sum(1 for i in p.vertices if i in region)
        if hit>=2:
            touched+=1
            if not p.use_smooth:
                p.use_smooth=True; changed+=1
    log(lines, f"Targeted smooth shading: touched={touched}, newly_smooth={changed}")
    return changed


def compute_pass(coords, adj, mainset, weights, height):
    out={}; maxd=MAX_DISPLACEMENT_FRAC*height
    for i,w in weights.items():
        nbr=[n for n in adj[i] if n in mainset]
        if len(nbr)<MIN_NEIGHBORS: continue
        avg=Vector((0,0,0))
        for n in nbr: avg += coords[n]
        avg/=len(nbr)
        d=(avg-coords[i])*(MAX_STRENGTH*w)
        if d.length>maxd and d.length>1e-12: d*=maxd/d.length
        if d.length>height*1e-8: out[i]=d
    return out


def apply_same_delta_all_keys(obj, deltas):
    sk=obj.data.shape_keys
    if sk:
        for kb in sk.key_blocks:
            for i,d in deltas.items(): kb.data[i].co += d
    else:
        for i,d in deltas.items(): obj.data.vertices[i].co += d
    obj.data.update()


def main():
    lines=[
        f"IronOath Female B {VERSION} TARGETED GEOMETRY CLEANUP",
        f"Requires: {REQUIRES}",
        "Target: side cheek/ear transition high-frequency spikes",
        "Topology/bones/weights/UV/materials: PRESERVED",
        "Morph deltas: PRESERVED by applying identical delta to every shape key",
        "",
    ]
    obj=find_target(lines); ensure_object_mode(obj); backup=ensure_backup(obj,lines)
    mesh=obj.data; adj=adjacency(mesh); comps=components(adj)
    if not comps or len(comps[0])<10000: raise RuntimeError("Main body component не определён безопасно.")
    main=comps[0]; mainset=set(main); coords=[Vector(x.co) for x in mesh.vertices]
    vertical,others,spans=detect_axes(coords,main)
    frame=head_frame(coords,main,vertical,others); frame['vertical']=vertical
    log(lines, f"Detected axes: vertical={'XYZ'[vertical]}, lateral={'XYZ'[frame['lateral']]}, depth={'XYZ'[frame['depth']]}, front_sign={frame['front_sign']:+.0f}")
    weights=candidate_weights(coords,adj,mainset,frame,lines)
    if not (8 <= len(weights) <= 1200):
        raise RuntimeError(f"F7 safety stop: candidate count={len(weights)} вне безопасного диапазона 8..1200.")
    make_group(obj,weights,lines); smooth_changed=smooth_local_polygons(mesh,weights,lines)
    total=0; max_seen=0.0
    for p in range(PASSES):
        coords=[Vector(v.co) for v in mesh.vertices] if not mesh.shape_keys else [Vector(mesh.shape_keys.key_blocks[0].data[i].co) for i in range(len(mesh.vertices))]
        d=compute_pass(coords,adj,mainset,weights,frame['H'])
        if not d: break
        apply_same_delta_all_keys(obj,d); total+=len(d)
        max_seen=max(max_seen,max(x.length for x in d.values()))
        log(lines, f"Pass {p+1}/{PASSES}: relaxed={len(d)}, max_delta={max(x.length for x in d.values()):.8f}")
    obj['IronOath_PolishVersion']=VERSION
    obj['IronOath_PolishScope']='targeted-cheek-ear-geometry-cleanup; morph deltas preserved'
    obj['IronOath_F7_RegionVertices']=len(weights)
    obj['IronOath_F7_TotalRelaxOps']=total
    obj['IronOath_F7_SmoothPolygons']=smooth_changed
    text=bpy.data.texts.get(REPORT_TEXT) or bpy.data.texts.new(REPORT_TEXT)
    text.clear(); text.write('\n'.join(lines)+'\n')
    bpy.context.view_layer.objects.active=obj; obj.select_set(True)
    print('\n'+'='*72)
    print(f"IronOath {VERSION} TARGETED CLEANUP COMPLETE")
    print('Backup:', backup.name)
    print('Vertex Group:', GROUP_NAME)
    print('Report:', REPORT_TEXT)
    print('Inspect front + problem-side 45/90-degree views before saving/exporting.')
    print('='*72)

if __name__=='__main__':
    main()
