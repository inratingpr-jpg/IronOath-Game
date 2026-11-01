# IronOath v192 - FAST Female B Atlas/Body Audit for Blender 5.2+ (localized Basis fix)
# DIAGNOSTIC ONLY. Does not edit geometry, topology, UVs, materials, weights, or Shape Keys.
# Optimized replacement for v190: bulk-loads image pixels once and precomputes per-vertex body/focus weights.

import bpy, json, math, time
from pathlib import Path
from array import array

EXPECTED_VERTS = 38012
EXPECTED_KEYS_TOTAL = 88
GREY_SAT_MAX = 0.105
GREY_LUMA_MIN = 0.16
GREY_LUMA_MAX = 0.88
BODY_GROUP_TOKENS = (
    'pelvis','spine_','clavicle_','upperarm_','lowerarm_','hand_',
    'thigh_','calf_','foot_','ball_','neck_','head'
)
FOCUS_GROUP_TOKENS = ('calf_','foot_','thigh_','clavicle_','upperarm_')


def popup(title, lines, icon='INFO'):
    def draw(self, context):
        for line in lines:
            self.layout.label(text=str(line))
    bpy.context.window_manager.popup_menu(draw, title=title, icon=icon)


def find_female_mesh():
    # Blender localizes the display/name of the basis key in some imports (e.g. 'Основа').
    # Identify Female B by stable production gates instead of an English key name.
    exact=[]; fallback=[]
    for o in bpy.context.scene.objects:
        if o.type!='MESH' or not o.data.shape_keys:
            continue
        keys=o.data.shape_keys.key_blocks
        fallback.append(o)
        if len(o.data.vertices)==EXPECTED_VERTS and len(keys)==EXPECTED_KEYS_TOTAL:
            exact.append(o)
    if exact:
        exact.sort(key=lambda o: len(o.data.shape_keys.key_blocks), reverse=True)
        return exact[0]
    if fallback:
        fallback.sort(key=lambda o: len(o.data.shape_keys.key_blocks), reverse=True)
        return fallback[0]
    raise RuntimeError('Female B mesh with Shape Keys not found')


def find_basecolor_image(obj):
    candidates=[]
    for slot in obj.material_slots:
        mat=slot.material
        if not mat or not mat.use_nodes or not mat.node_tree:
            continue
        for n in mat.node_tree.nodes:
            if n.type=='TEX_IMAGE' and getattr(n,'image',None):
                img=n.image
                score=0
                nm=(img.name+' '+str(getattr(img,'filepath',''))).lower()
                if any(t in nm for t in ('basecolor','base_color','albedo','diffuse')):
                    score += 100
                try:
                    if img.colorspace_settings.name.lower() in ('srgb','standard'):
                        score += 20
                except Exception:
                    pass
                candidates.append((score,img))
    if not candidates:
        raise RuntimeError('No Image Texture linked to Female B material')
    candidates.sort(key=lambda x:x[0], reverse=True)
    return candidates[0][1]


def output_folder():
    if bpy.data.filepath:
        return Path(bpy.data.filepath).resolve().parent
    return Path.home()/'Desktop'/'IronOath_Female_B_v16_FastAtlas_QA'


def rgb_metrics(r,g,b):
    hi=max(r,g,b); lo=min(r,g,b)
    sat=0.0 if hi <= 1e-8 else (hi-lo)/hi
    luma=0.2126*r+0.7152*g+0.0722*b
    return sat,luma


def main():
    t0=time.perf_counter()
    obj=find_female_mesh(); mesh=obj.data; keys=mesh.shape_keys.key_blocks
    if len(mesh.vertices) != EXPECTED_VERTS:
        raise RuntimeError(f'VERTEX COUNT GATE: expected {EXPECTED_VERTS}, got {len(mesh.vertices)}')
    if len(keys) != EXPECTED_KEYS_TOTAL:
        raise RuntimeError(f'SHAPE KEY GATE: expected {EXPECTED_KEYS_TOTAL}, got {len(keys)}')
    # The first Shape Key is always the relative basis/reference key; its localized name is irrelevant.
    for i,k in enumerate(keys):
        if i != 0:
            k.value=0.0

    uv_layer=mesh.uv_layers.active
    if not uv_layer:
        raise RuntimeError('No active UV layer')
    uvdata=uv_layer.data
    img=find_basecolor_image(obj)
    try:
        img.reload()
    except Exception:
        pass
    w,h=img.size[:]
    if w<=0 or h<=0:
        raise RuntimeError('BaseColor image has invalid dimensions')

    # Precompute group classification by group index once.
    group_flags=[]
    for vg in obj.vertex_groups:
        n=vg.name.lower()
        group_flags.append((any(t in n for t in BODY_GROUP_TOKENS), any(t in n for t in FOCUS_GROUP_TOKENS)))

    body_v=[0.0]*len(mesh.vertices)
    focus_v=[0.0]*len(mesh.vertices)
    for v in mesh.vertices:
        b=f=0.0
        for ge in v.groups:
            if 0 <= ge.group < len(group_flags):
                is_body,is_focus=group_flags[ge.group]
                if is_body: b += ge.weight
                if is_focus: f += ge.weight
        body_v[v.index]=min(1.0,b)
        focus_v[v.index]=min(1.0,f)

    # Candidate polygons first: don't touch image pixels for hair/garment-only faces.
    candidates=[]
    for p in mesh.polygons:
        n=max(1,len(p.vertices))
        bs=sum(body_v[vid] for vid in p.vertices)/n
        if bs < 0.70:
            continue
        fs=sum(focus_v[vid] for vid in p.vertices)/n
        candidates.append((p,bs,fs))

    # Bulk-fetch image pixels once. This is the key optimization vs v190.
    total_px=w*h*4
    pix=array('f',[0.0])*total_px
    img.pixels.foreach_get(pix)

    def sample_uv(u,v):
        u=max(0.0,min(0.999999,float(u)))
        v=max(0.0,min(0.999999,float(v)))
        x=min(w-1,max(0,int(u*w)))
        y=min(h-1,max(0,int(v*h)))
        i=(y*w+x)*4
        return pix[i],pix[i+1],pix[i+2]

    suspects=[]; focus_suspects=[]; records=[]
    for p,body_score,focus_score in candidates:
        lis=p.loop_indices
        if not lis:
            continue
        # Fast 3-sample strategy: centroid + first and opposite loop.
        us=[uvdata[li].uv for li in lis]
        cu=sum(float(u.x) for u in us)/len(us)
        cv=sum(float(u.y) for u in us)/len(us)
        sample_ids=[0, len(us)//2]
        samples=[sample_uv(cu,cv)]
        for idx in sample_ids:
            u=us[idx]
            samples.append(sample_uv(u.x,u.y))
        r=sum(s[0] for s in samples)/len(samples)
        g=sum(s[1] for s in samples)/len(samples)
        b=sum(s[2] for s in samples)/len(samples)
        sat,luma=rgb_metrics(r,g,b)
        grey=(sat <= GREY_SAT_MAX and GREY_LUMA_MIN <= luma <= GREY_LUMA_MAX)
        if grey:
            suspects.append(p.index)
            if focus_score >= 0.45:
                focus_suspects.append(p.index)
            if len(records) < 5000:
                records.append({
                    'face':int(p.index),'rgb':[round(r,5),round(g,5),round(b,5)],
                    'saturation':round(sat,5),'luma':round(luma,5),
                    'bodyWeightScore':round(body_score,4),'focusWeightScore':round(focus_score,4),
                    'uvCentroid':[round(cu,6),round(cv,6)],
                    'center':[round(float(x),6) for x in p.center],
                })

    selection=set(focus_suspects if focus_suspects else suspects)
    if obj.mode!='OBJECT':
        try: bpy.ops.object.mode_set(mode='OBJECT')
        except Exception: pass
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    for p in mesh.polygons:
        p.select=(p.index in selection)
    mesh.update()
    if selection:
        try:
            bpy.ops.object.mode_set(mode='EDIT')
            bpy.context.tool_settings.mesh_select_mode=(False,False,True)
        except Exception:
            pass

    elapsed=time.perf_counter()-t0
    report={
        'version':'v192','object':obj.name,'vertices':len(mesh.vertices),'shapeKeys':len(keys),
        'image':img.name,'imageSize':[w,h],
        'bodyCandidateFaces':len(candidates),
        'bodyGreySuspects':len(suspects),'focusLegShoulderSuspects':len(focus_suspects),
        'selectedFaceCount':len(selection),'selectedFaces':sorted(selection),
        'elapsedSeconds':round(elapsed,3),'records':records,
        'status':'REVIEW_FAST_ATLAS_CANDIDATES' if selection else 'NO_GREY_BODY_CANDIDATES',
        'notes':'Diagnostic only. Bulk pixel read; no geometry/UV/material/weights/Shape Key edits.'
    }
    out=output_folder(); out.mkdir(parents=True,exist_ok=True)
    rp=out/'IronOath_Female_B_v16_FAST_ATLAS_BODY_QA.json'
    rp.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    txt=bpy.data.texts.get('IRONOATH_V192_FAST_ATLAS_QA') or bpy.data.texts.new('IRONOATH_V192_FAST_ATLAS_QA')
    txt.clear(); txt.write(json.dumps(report,ensure_ascii=False,indent=2))
    print('IRONOATH V192 FAST ATLAS AUDIT')
    print('Body candidates:',len(candidates),'grey:',len(suspects),'focus:',len(focus_suspects),'selected:',len(selection),'elapsed:',elapsed)
    print('Report:',rp)
    popup('IronOath Female B v192 — Fast Atlas QA',[
        f'BaseColor: {img.name} {w}x{h}',
        f'Body candidate faces scanned: {len(candidates)}',
        f'Body-grey candidates: {len(suspects)}',
        f'Leg/shoulder focus candidates: {len(focus_suspects)}',
        f'Selected for visual review: {len(selection)}',
        f'Elapsed: {elapsed:.2f}s',
        'DIAGNOSTIC ONLY — nothing was changed.'
    ], icon='INFO' if selection else 'CHECKMARK')

if __name__=='__main__':
    main()
