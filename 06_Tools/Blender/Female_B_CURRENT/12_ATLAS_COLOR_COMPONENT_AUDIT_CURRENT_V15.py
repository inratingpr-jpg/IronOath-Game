# IronOath v190 - Female B Atlas Color / Component Audit for Blender 5.2+
# DIAGNOSTIC ONLY. Does not delete/move vertices or edit topology, UVs, materials, or Shape Keys.
# Selects polygons whose BaseColor UV sample is suspiciously neutral/grey in body-weighted zones.

import bpy, json, math
from pathlib import Path
from collections import Counter, defaultdict

EXPECTED_VERTS = 38012
EXPECTED_KEYS_TOTAL = 88
# Conservative greyness test. Diagnostic only.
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
    meshes=[o for o in bpy.context.scene.objects
            if o.type=='MESH' and o.data.shape_keys and
            'Basis' in o.data.shape_keys.key_blocks]
    if not meshes:
        raise RuntimeError('Female B mesh with Shape Keys/Basis not found')
    meshes.sort(key=lambda o: len(o.data.shape_keys.key_blocks), reverse=True)
    return meshes[0]


def find_basecolor_image(obj):
    # Prefer a material-linked color image by name. Fall back to the only linked image.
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
                if 'basecolor' in nm or 'base_color' in nm or 'albedo' in nm or 'diffuse' in nm:
                    score += 100
                # Prefer sRGB-ish color images over masks/normal maps.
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
    return Path.home()/'Desktop'/'IronOath_Female_B_v15_AtlasColor_QA'


def rgb_metrics(rgb):
    r,g,b=rgb
    hi=max(r,g,b); lo=min(r,g,b)
    sat=0.0 if hi <= 1e-8 else (hi-lo)/hi
    # Rec.709 approximate luma; enough for diagnostic.
    luma=0.2126*r+0.7152*g+0.0722*b
    return sat,luma


def sample_image_nearest(img, uv):
    w,h=img.size[:]
    if w <= 0 or h <= 0:
        raise RuntimeError('BaseColor image has invalid dimensions')
    u=max(0.0,min(0.999999,float(uv.x)))
    v=max(0.0,min(0.999999,float(uv.y)))
    x=min(w-1,max(0,int(u*w)))
    y=min(h-1,max(0,int(v*h)))
    idx=(y*w+x)*4
    px=img.pixels
    return (float(px[idx]),float(px[idx+1]),float(px[idx+2]))


def vertex_group_names(obj, vert):
    out=[]
    for g in vert.groups:
        if 0 <= g.group < len(obj.vertex_groups):
            out.append((obj.vertex_groups[g.group].name, float(g.weight)))
    return out


def poly_body_scores(obj, poly):
    body=0.0; focus=0.0
    per=[]
    for vid in poly.vertices:
        vg=vertex_group_names(obj, obj.data.vertices[vid])
        bv=sum(w for n,w in vg if any(t in n.lower() for t in BODY_GROUP_TOKENS))
        fv=sum(w for n,w in vg if any(t in n.lower() for t in FOCUS_GROUP_TOKENS))
        body += min(1.0,bv); focus += min(1.0,fv)
        per.append(vg)
    n=max(1,len(poly.vertices))
    return body/n, focus/n


def main():
    obj=find_female_mesh(); mesh=obj.data; keys=mesh.shape_keys.key_blocks
    if len(mesh.vertices) != EXPECTED_VERTS:
        raise RuntimeError(f'VERTEX COUNT GATE: expected {EXPECTED_VERTS}, got {len(mesh.vertices)}')
    if len(keys) != EXPECTED_KEYS_TOTAL:
        raise RuntimeError(f'SHAPE KEY GATE: expected {EXPECTED_KEYS_TOTAL}, got {len(keys)}')
    for k in keys:
        if k.name!='Basis':
            k.value=0.0

    uv_layer=mesh.uv_layers.active
    if not uv_layer:
        raise RuntimeError('No active UV layer')
    uvdata=uv_layer.data
    img=find_basecolor_image(obj)
    # Force-load packed/external image pixels.
    try:
        img.reload()
    except Exception:
        pass
    if len(img.pixels) < 4:
        raise RuntimeError('BaseColor image pixels unavailable')

    suspects=[]; focus_suspects=[]; records=[]
    neutral_count=0
    for p in mesh.polygons:
        if not p.loop_indices:
            continue
        # Sample UV centroid plus loop UVs; centroid catches island center, loops catch narrow wedges.
        uvs=[uvdata[li].uv.copy() for li in p.loop_indices]
        cu=sum(float(u.x) for u in uvs)/len(uvs)
        cv=sum(float(u.y) for u in uvs)/len(uvs)
        samples=[sample_image_nearest(img, type(uvs[0])((cu,cv)))]
        for u in uvs[:4]:
            samples.append(sample_image_nearest(img,u))
        rgb=tuple(sum(c[i] for c in samples)/len(samples) for i in range(3))
        sat,luma=rgb_metrics(rgb)
        body_score,focus_score=poly_body_scores(obj,p)
        grey=(sat <= GREY_SAT_MAX and GREY_LUMA_MIN <= luma <= GREY_LUMA_MAX)
        if grey:
            neutral_count += 1
        # Require substantial body skinning to avoid most hair/garment-only islands.
        if grey and body_score >= 0.70:
            suspects.append(p.index)
            if focus_score >= 0.45:
                focus_suspects.append(p.index)
            records.append({
                'face': int(p.index),
                'rgb': [round(x,5) for x in rgb],
                'saturation': round(sat,5),
                'luma': round(luma,5),
                'bodyWeightScore': round(body_score,4),
                'focusWeightScore': round(focus_score,4),
                'uvCentroid':[round(cu,6),round(cv,6)],
                'center':[round(float(x),6) for x in p.center],
            })

    # Select focus candidates first; if none, select all body-grey candidates.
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

    # Persist a face-selection attribute as QA-only metadata when available.
    try:
        if obj.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
        attr=mesh.attributes.get('QA_V190_GREY_ATLAS') or mesh.attributes.new('QA_V190_GREY_ATLAS','BOOLEAN','FACE')
        for i,d in enumerate(attr.data): d.value=(i in selection)
        if selection:
            bpy.ops.object.mode_set(mode='EDIT')
    except Exception:
        pass

    report={
        'version':'v190', 'object':obj.name,
        'vertices':len(mesh.vertices),'shapeKeys':len(keys),
        'image':img.name,'imageSize':list(img.size[:]),
        'thresholds':{'satMax':GREY_SAT_MAX,'lumaMin':GREY_LUMA_MIN,'lumaMax':GREY_LUMA_MAX},
        'neutralGreyFacesAll':neutral_count,
        'bodyGreySuspects':len(suspects),
        'focusLegShoulderSuspects':len(focus_suspects),
        'selectedFaceCount':len(selection),
        'selectedFaces':sorted(selection),
        'records':sorted(records,key=lambda r:(-r['focusWeightScore'],r['saturation']))[:5000],
        'status':'REVIEW_ATLAS_COLOR_CANDIDATES' if selection else 'NO_GREY_BODY_CANDIDATES',
        'notes':'Diagnostic only. Selection means UV samples a neutral/grey BaseColor area while polygon is strongly weighted to body/limb bones. No geometry, UV, material or Shape Key data changed.'
    }
    out=output_folder(); out.mkdir(parents=True,exist_ok=True)
    rp=out/'IronOath_Female_B_v15_ATLAS_COLOR_COMPONENT_QA.json'
    rp.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    txt=bpy.data.texts.get('IRONOATH_V190_ATLAS_COLOR_QA') or bpy.data.texts.new('IRONOATH_V190_ATLAS_COLOR_QA')
    txt.clear(); txt.write(json.dumps(report,ensure_ascii=False,indent=2))
    print('IRONOATH V190 ATLAS COLOR AUDIT')
    print('BaseColor:',img.name,list(img.size[:]))
    print('Body grey suspects:',len(suspects),'focus leg/shoulder:',len(focus_suspects),'selected:',len(selection))
    print('Report:',rp)
    popup('IronOath Female B v190 — Atlas Color QA',[
        f'BaseColor: {img.name} {img.size[0]}x{img.size[1]}',
        f'Grey faces in atlas (all mesh): {neutral_count}',
        f'Body-weighted grey candidates: {len(suspects)}',
        f'Leg/shoulder focus candidates: {len(focus_suspects)}',
        f'Selected for visual review: {len(selection)}',
        f'Report: {rp.name}',
        'DIAGNOSTIC ONLY — nothing was changed.'
    ], icon='INFO' if selection else 'CHECKMARK')

if __name__=='__main__':
    main()
