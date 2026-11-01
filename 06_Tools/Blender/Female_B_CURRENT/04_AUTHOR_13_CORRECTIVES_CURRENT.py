# IronOath v183 — Blender 5.2 compatibility fix for 13 corrective Shape Keys.
# Designed for Blender 4.x/4.5. Input: v06 production candidate with 38,012 verts + 74 base morphs.
import bpy, sys, os, json, argparse, math
from pathlib import Path
from mathutils import Vector

EXPECTED_VERTS=38012
EXPECTED_BASE=74
CORRECTIVES=[
 'Corrective_Shoulder_Raise_L','Corrective_Shoulder_Raise_R',
 'Corrective_Elbow_Flex_L','Corrective_Elbow_Flex_R',
 'Corrective_Knee_Flex_L','Corrective_Knee_Flex_R',
 'Corrective_Squat_Pelvis','Corrective_Lunge_Hip_L','Corrective_Lunge_Hip_R',
 'Corrective_Torso_Twist_L','Corrective_Torso_Twist_R','Corrective_Torso_Bend_Fwd','Corrective_Seated_Hip'
]

def parse_args():
    av=sys.argv; av=av[av.index('--')+1:] if '--' in av else []
    p=argparse.ArgumentParser()
    p.add_argument('--input',required=True)
    p.add_argument('--profiles',required=True)
    p.add_argument('--output-fbx',required=True)
    p.add_argument('--output-blend',required=True)
    p.add_argument('--report',required=True)
    return p.parse_args(av)

def clear_scene():
    if bpy.context.object and bpy.context.object.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)

def import_fbx(path):
    bpy.ops.import_scene.fbx(filepath=path, automatic_bone_orientation=False)

def mesh_obj():
    ms=[o for o in bpy.context.scene.objects if o.type=='MESH' and len(o.data.vertices)==EXPECTED_VERTS]
    if not ms: raise RuntimeError('Female B 38012-vertex mesh not found')
    return max(ms,key=lambda o:len(o.data.polygons))

def armature_obj(obj):
    for m in obj.modifiers:
        if m.type=='ARMATURE' and m.object: return m.object
    arms=[o for o in bpy.context.scene.objects if o.type=='ARMATURE']
    if not arms: raise RuntimeError('Armature not found')
    return max(arms,key=lambda a:len(a.data.bones))

def bone_exists(arm, name):
    # Blender 5.2 bpy_prop_collection.__contains__ accepts only str/tuple[str].
    # Some corrective profiles intentionally use null parent/child bones.
    return isinstance(name, str) and bool(name) and name in arm.data.bones

def bone_point(obj,arm,name,tail=False):
    if not bone_exists(arm, name): raise RuntimeError('Missing bone: '+str(name))
    b=arm.data.bones[name]
    p=b.tail_local if tail else b.head_local
    return obj.matrix_world.inverted() @ (arm.matrix_world @ p)

def bone_axis(obj,arm,name):
    a=bone_point(obj,arm,name,False); b=bone_point(obj,arm,name,True); v=b-a
    return v.normalized() if v.length>1e-8 else Vector((0,0,1))

def safe_norm(v,fallback):
    return v.normalized() if v.length>1e-8 else fallback.copy()

def character_axes(obj,arm):
    pelvis=bone_point(obj,arm,'pelvis')
    chest=bone_point(obj,arm,'spine_03')
    up=safe_norm(chest-pelvis,Vector((0,0,1)))
    fparts=[]
    for n in ('foot_l','foot_r'):
        if n in arm.data.bones:
            f=bone_axis(obj,arm,n); f=f-up*f.dot(up)
            if f.length>1e-8: fparts.append(f.normalized())
    if fparts:
        fwd=fparts[0].copy()
        for q in fparts[1:]: fwd += q
        fwd=safe_norm(fwd,Vector((0,1,0)))
    else:
        fwd=Vector((0,1,0)); fwd=fwd-up*fwd.dot(up); fwd=safe_norm(fwd,Vector((0,1,0)))
    side=safe_norm(up.cross(fwd),Vector((1,0,0)))
    # Calibrate +side toward R using shoulder positions.
    if 'upperarm_r' in arm.data.bones and 'upperarm_l' in arm.data.bones:
        lr=bone_point(obj,arm,'upperarm_r')-bone_point(obj,arm,'upperarm_l')
        if side.dot(lr)<0: side=-side
    fwd=safe_norm(side.cross(up),fwd)
    return up,side,fwd

def height_of(obj):
    coords=[v.co for v in obj.data.vertices]
    xs=[v.x for v in coords]; ys=[v.y for v in coords]; zs=[v.z for v in coords]
    return max(max(xs)-min(xs),max(ys)-min(ys),max(zs)-min(zs),1e-6)

def group_index(obj):
    return {g.index:g.name for g in obj.vertex_groups}

def weights_for(obj):
    idx_to_name=group_index(obj)
    out=[]
    for v in obj.data.vertices:
        d={idx_to_name[g.group]:g.weight for g in v.groups if g.group in idx_to_name}
        out.append(d)
    return out

def gw(vw,names,mode='max'):
    vals=[vw.get(n,0.0) for n in names]
    if not vals:return 0.0
    if mode=='sum': return min(1.0,sum(vals))
    return max(vals)

def blendw(vw,a,b):
    wa=vw.get(a,0.0); wb=vw.get(b,0.0)
    return min(1.0, 2.0*math.sqrt(max(0.0,wa*wb)) + 0.18*max(wa,wb))

def smooth_falloff(d,r):
    if r<=1e-9 or d>=r:return 0.0
    t=1.0-d/r
    return t*t*(3.0-2.0*t)

def sgn(x): return -1.0 if x<0 else 1.0

def radial_perp(d,axis):
    q=d-axis*d.dot(axis)
    return safe_norm(q,Vector((0,0,0)))

def apply_profile(obj,arm,basis,kb,p,weights,up,side,fwd,H):
    kind=p['kind']; center=bone_point(obj,arm,p['centerBone'])
    radius=float(p['radiusRatio'])*H
    changed=0; maxd=0.0; sumd=0.0
    # Useful joint/limb axes.
    limb=bone_axis(obj,arm,p['centerBone']) if bone_exists(arm, p.get('centerBone')) else up
    if bone_exists(arm, p.get('parentBone')) and bone_exists(arm, p.get('childBone')):
        pa=bone_point(obj,arm,p['parentBone']); ch=bone_point(obj,arm,p['childBone'])
        line=ch-pa
        if line.length>1e-8: limb=line.normalized()
    for i,v in enumerate(obj.data.vertices):
        base=basis.data[i].co.copy(); d=base-center; dist=d.length
        fall=smooth_falloff(dist,radius)
        if fall<=0: continue
        vw=weights[i]
        names=p.get('groups',[])
        w=gw(vw,names,'max')
        # Joint blend emphasis where applicable.
        if kind in ('elbow','knee','hip') and p.get('parentBone') and p.get('centerBone'):
            w=max(w*0.65, blendw(vw,p['parentBone'],p['centerBone']))
        if kind=='shoulder':
            w=max(w*0.65, blendw(vw,p['parentBone'],p['centerBone']))
        if w<=0.015: continue
        w=min(1.0,w)*fall
        delta=Vector((0,0,0))
        if kind=='shoulder':
            rad=radial_perp(d,limb)
            delta += rad*(p['amplitudeRatio']*H*w)
            delta += up*(p.get('liftRatio',0.0)*H*w)
            depth=abs(d.dot(fwd))/max(radius,1e-9)
            delta += fwd*sgn(d.dot(fwd))*(p.get('frontBiasRatio',0.0)*H*w*min(1.0,depth*2.0))
        elif kind=='elbow':
            rad=radial_perp(d,limb)
            delta += rad*(p['amplitudeRatio']*H*w)
            delta += fwd*sgn(d.dot(fwd))*(p.get('forwardBiasRatio',0.0)*H*w*0.65)
        elif kind=='knee':
            rad=radial_perp(d,limb)
            delta += rad*(p['amplitudeRatio']*H*w)
            # Preserve patella/front-back depth around the bend.
            delta += fwd*sgn(d.dot(fwd))*(p.get('forwardBiasRatio',0.0)*H*w)
        elif kind in ('squat_pelvis','seated_hip'):
            lat=side*sgn(d.dot(side))
            backness=max(0.0,(-fwd).dot(d)/max(radius,1e-9))
            delta += lat*(p['lateralRatio']*H*w)
            delta += (-fwd)*(p['backRatio']*H*w*min(1.0,backness*2.5))
            delta += up*(p.get('upRatio',0.0)*H*w)
            # Separate inner thigh blend rather than collapsing toward center.
            if abs(d.dot(side)) < radius*0.45:
                delta += lat*(0.0025*H*w)
        elif kind=='hip':
            rad=radial_perp(d,limb)
            delta += rad*(p['amplitudeRatio']*H*w)
            backness=max(0.0,(-fwd).dot(d)/max(radius,1e-9))
            delta += (-fwd)*(p.get('backRatio',0.0)*H*w*min(1.0,backness*2.0))
        elif kind=='torso_twist':
            horiz=d-up*d.dot(up); out=safe_norm(horiz,Vector((0,0,0)))
            sidecoord=max(-1.0,min(1.0,d.dot(side)/max(radius,1e-9)))
            delta += out*(p['radialRatio']*H*w)
            delta += fwd*(float(p.get('sign',1))*sidecoord*p['shearRatio']*H*w)
        elif kind=='torso_bend':
            depth=fwd*sgn(d.dot(fwd))
            delta += depth*(p['depthRatio']*H*w)
            delta += up*(p.get('upRatio',0.0)*H*w)
        else:
            continue
        if delta.length>1e-8:
            kb.data[i].co=base+delta
            changed+=1; maxd=max(maxd,delta.length); sumd+=delta.length
    return {'changedVertices':changed,'maxDelta':maxd,'meanChangedDelta':(sumd/changed if changed else 0.0),'maxDeltaHeightRatio':maxd/H}

def main():
    a=parse_args(); src=os.path.abspath(a.input); profpath=os.path.abspath(a.profiles)
    outfbx=os.path.abspath(a.output_fbx); outblend=os.path.abspath(a.output_blend); report=os.path.abspath(a.report)
    if src==outfbx: raise RuntimeError('Refusing to overwrite source FBX')
    profiles=json.load(open(profpath,encoding='utf-8'))
    clear_scene(); import_fbx(src)
    obj=mesh_obj(); arm=armature_obj(obj)
    keys=obj.data.shape_keys
    if not keys or 'Basis' not in keys.key_blocks: raise RuntimeError('Input must contain Basis + 74 base morphs')
    existing=[k.name for k in keys.key_blocks]
    base=[n for n in existing if n!='Basis' and not n.startswith('Corrective_')]
    if len(base)<EXPECTED_BASE: raise RuntimeError(f'Need at least {EXPECTED_BASE} base morphs, got {len(base)}')
    basis=keys.key_blocks['Basis']; H=height_of(obj); weights=weights_for(obj); up,side,fwd=character_axes(obj,arm)
    results=[]
    # Remove any old/empty corrective key and recreate cleanly from Basis.
    for p in profiles['targets']:
        name=p['name']
        if name in obj.data.shape_keys.key_blocks:
            obj.shape_key_remove(obj.data.shape_keys.key_blocks[name])
        kb=obj.shape_key_add(name=name,from_mix=False); kb.slider_min=0.0; kb.slider_max=1.0
        r=apply_profile(obj,arm,basis,kb,p,weights,up,side,fwd,H); r.update({'name':name,'pose':p['pose'],'kind':p['kind']}); results.append(r)
    names=[k.name for k in obj.data.shape_keys.key_blocks]
    missing=[n for n in CORRECTIVES if n not in names]
    if missing: raise RuntimeError('Corrective creation failed: '+', '.join(missing))
    # Production geometry gate: every corrective must be truly non-zero and modest.
    lim=profiles['limits']; failed=[]
    for r in results:
        if r['changedVertices']<lim['minimumChangedVerticesPerMorph'] or r['maxDeltaHeightRatio']<lim['minimumMaxDeltaHeightRatio'] or r['maxDeltaHeightRatio']>lim['maximumMaxDeltaHeightRatio']:
            failed.append(r['name'])
    payload={
      'version':'v176','system':'IronOath.FemaleB.ManualProfileCorrectiveSculpts','source':src,
      'mesh':obj.name,'vertices':len(obj.data.vertices),'baseMorphTargetsDetected':len(base),'correctiveTargets':len(CORRECTIVES),
      'characterHeightLocal':H,'axes':{'up':list(up),'side':list(side),'forward':list(fwd)},
      'results':results,'failedGeometryGate':failed,'status':'PASS_NONZERO_CORRECTIVE_GEOMETRY' if not failed else 'FAIL_CORRECTIVE_GEOMETRY_GATE',
      'visualStressQA':'REQUIRED_AFTER_EXPORT_IN_BLENDER_OR_UE5'
    }
    os.makedirs(os.path.dirname(report),exist_ok=True); json.dump(payload,open(report,'w',encoding='utf-8'),ensure_ascii=False,indent=2)
    if failed: raise RuntimeError('Geometry gate failed: '+', '.join(failed))
    # Neutral runtime state is mandatory: all 74 base + 13 corrective morphs export at 0.0.
    for kb in obj.data.shape_keys.key_blocks:
        if kb.name != 'Basis':
            kb.value = 0.0
    active=[(kb.name,float(kb.value)) for kb in obj.data.shape_keys.key_blocks if kb.name!='Basis' and abs(kb.value)>1e-8]
    if active:
        raise RuntimeError('Non-neutral morph defaults before corrective export: '+str(active[:8]))
    obj['IronOathCorrectiveVersion']='v184'; obj['IronOathCorrectiveState']='13_NONZERO_SCULPT_PROFILES_NEUTRAL_DEFAULTS_VISUAL_QA_REQUIRED'
    os.makedirs(os.path.dirname(outblend),exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=outblend)
    os.makedirs(os.path.dirname(outfbx),exist_ok=True)
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.fbx(filepath=outfbx,use_selection=False,apply_unit_scale=True,apply_scale_options='FBX_SCALE_ALL',use_space_transform=True,bake_space_transform=False,object_types={'ARMATURE','MESH','EMPTY'},use_mesh_modifiers=False,add_leaf_bones=False,bake_anim=False,path_mode='AUTO')
    print('IRONOATH_V176_13_CORRECTIVES_EXPORTED',outfbx)
if __name__=='__main__': main()
