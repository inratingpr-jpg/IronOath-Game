# IronOath v161 — Female B procedural BASE morph authoring pass (38 body + 36 face).
# Creates REAL Blender shape keys and exports them as FBX morph targets.
# This is a conservative first-pass for game editor QA, NOT a replacement for artist sculpt polish.
import bpy, sys, os, json, argparse, math
from mathutils import Vector

EXPECTED_VERTS=38012
BODY=['Body_Fat', 'Hips_Fullness', 'Thigh_Fullness', 'UpperArm_Fullness', 'Calf_Fullness', 'Back_Width', 'Ribcage_Width', 'Ribcage_Depth', 'Pelvis_Soft_Width', 'Belly_Fullness', 'Abdomen_Depth', 'Lower_Abdomen_Fullness', 'Flank_Fullness', 'Lumbar_Curve', 'Trapezius_Fullness', 'Neck_Base_Width', 'Shoulder_Roundness', 'Forearm_Fullness', 'Butt_Size', 'Butt_Projection', 'Glute_Width', 'Glute_Upper_Fullness', 'Glute_Lower_Fullness', 'OuterThigh_Fullness', 'Ankle_Width', 'Foot_Instep_Height', 'Breast_Size', 'Breast_Fullness', 'Breast_Height', 'Breast_Spacing', 'Breast_Projection', 'Underbust_Width', 'Breast_Upper_Fullness', 'Breast_Lower_Fullness', 'Breast_Base_Width', 'Palm_Thickness', 'Wrist_Width', 'Finger_Thickness']
FACE=['Face_Width', 'Face_Height', 'Jaw_Width', 'Jaw_Height', 'Jaw_Angle', 'Chin_Width', 'Chin_Height', 'Chin_Depth', 'Cheeks_Width', 'Cheeks_Height', 'Temples_Width', 'Eyes_Size', 'Eyes_Spacing', 'Eyes_Height', 'Eyes_Tilt', 'Eyes_Depth', 'Brows_Height', 'Brows_Width', 'Nose_Overall', 'Nose_Width', 'Nose_Length', 'Nose_Bridge', 'Nose_Tip', 'Mouth_Width', 'Mouth_Height', 'Lips_Fullness', 'Upper_Lip_Fullness', 'Lower_Lip_Fullness', 'Ears_Size', 'Ears_Length', 'Ears_Angle', 'Face_Asymmetry', 'Upper_Lid', 'Lower_Lid', 'Nose_Projection', 'Brows_Angle']
ALL=BODY+FACE

def args():
    av=sys.argv; av=av[av.index('--')+1:] if '--' in av else []
    p=argparse.ArgumentParser()
    p.add_argument('--input',required=True); p.add_argument('--output',required=True); p.add_argument('--report',required=True)
    p.add_argument('--front-sign',type=float,default=1.0,choices=[-1.0,1.0])
    return p.parse_args(av)

def clear():
    if bpy.context.object and bpy.context.object.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)

def import_fbx(p): bpy.ops.import_scene.fbx(filepath=p,automatic_bone_orientation=False)

def mesh_obj():
    ms=[o for o in bpy.context.scene.objects if o.type=='MESH']
    if not ms: raise RuntimeError('No mesh after import')
    exact=[o for o in ms if len(o.data.vertices)==EXPECTED_VERTS]
    if exact: return max(exact,key=lambda o:len(o.data.polygons))
    return max(ms,key=lambda o:len(o.data.vertices))

def smooth(x,a,b):
    if a==b:return 1.0 if x>=b else 0.0
    t=max(0.0,min(1.0,(x-a)/(b-a))); return t*t*(3-2*t)
def band(x,c,r,soft=0.35):
    d=abs(x-c)/max(r,1e-6)
    if d>=1:return 0.0
    # strong center, smooth edge
    return (1-d*d)**2

def add_axis(co,axis,amount): co[axis]+=amount

def make_context(obj):
    verts=[v.co.copy() for v in obj.data.vertices]
    mins=[min(v[i] for v in verts) for i in range(3)]; maxs=[max(v[i] for v in verts) for i in range(3)]
    spans=[maxs[i]-mins[i] for i in range(3)]
    h=max(range(3),key=lambda i:spans[i]); rem=[i for i in range(3) if i!=h]
    w=max(rem,key=lambda i:spans[i]); d=[i for i in rem if i!=w][0]
    ctr=[(mins[i]+maxs[i])*0.5 for i in range(3)]
    return {'base':verts,'mins':mins,'maxs':maxs,'spans':spans,'h':h,'w':w,'d':d,'ctr':ctr}

def ncoords(v,c):
    h,w,d=c['h'],c['w'],c['d']; sp=c['spans']; ctr=c['ctr']; mn=c['mins']
    H=(v[h]-mn[h])/max(sp[h],1e-9)
    W=(v[w]-ctr[w])/(max(sp[w],1e-9)*0.5)
    D=(v[d]-ctr[d])/(max(sp[d],1e-9)*0.5)
    return H,W,D

def vg_weight(obj,vid,names):
    s=0.0
    for n in names:
        g=obj.vertex_groups.get(n)
        if not g: continue
        try:s=max(s,g.weight(vid))
        except RuntimeError:pass
    return s

def body_delta(name,v,vid,obj,c,fs):
    H,W,D=ncoords(v,c); wA=c['w']; dA=c['d']; hA=c['h']; S=c['spans']; out=Vector((0,0,0))
    # normalized amplitude ~ percentage of local body span; intentionally conservative
    def radial(mask,aw=0.0,ad=0.0):
        out[wA]+=math.copysign(1,W if abs(W)>1e-5 else 1)*S[wA]*aw*mask
        out[dA]+=math.copysign(1,D if abs(D)>1e-5 else fs)*S[dA]*ad*mask
    if name=='Body_Fat': radial(band(H,.50,.38),.025,.035)
    elif name=='Hips_Fullness': radial(band(H,.47,.10),.04,.035)
    elif name=='Thigh_Fullness':
        m=max(vg_weight(obj,vid,['thigh_l','thigh_r','thigh_twist_01_l','thigh_twist_01_r']),band(H,.35,.13)*(1 if abs(W)>.18 else .35)); radial(m,.03,.03)
    elif name=='UpperArm_Fullness':
        m=vg_weight(obj,vid,['upperarm_l','upperarm_r','upperarm_twist_01_l','upperarm_twist_01_r']); radial(m,.025,.025)
    elif name=='Calf_Fullness':
        m=max(vg_weight(obj,vid,['calf_l','calf_r']),band(H,.18,.12)*(1 if abs(W)>.12 else .2)); radial(m,.025,.025)
    elif name=='Back_Width': radial(band(H,.66,.16),.035,0)
    elif name=='Ribcage_Width': radial(band(H,.62,.14),.03,0)
    elif name=='Ribcage_Depth': radial(band(H,.62,.14),0,.04)
    elif name=='Pelvis_Soft_Width': radial(band(H,.48,.09),.035,0)
    elif name=='Belly_Fullness': out[dA]+=fs*S[dA]*.06*band(H,.53,.09)*max(0.0,1-abs(W)*.7)
    elif name=='Abdomen_Depth': out[dA]+=fs*S[dA]*.045*band(H,.56,.14)*max(0.0,1-abs(W)*.8)
    elif name=='Lower_Abdomen_Fullness': out[dA]+=fs*S[dA]*.05*band(H,.49,.07)*max(0.0,1-abs(W)*.75)
    elif name=='Flank_Fullness': radial(band(H,.55,.10)*smooth(abs(W),.25,.7),.035,.018)
    elif name=='Lumbar_Curve': out[dA]+=-fs*S[dA]*.035*band(H,.57,.09)*max(0,1-abs(W))
    elif name=='Trapezius_Fullness': radial(band(H,.73,.07)*smooth(abs(W),.15,.55),.018,.018)
    elif name=='Neck_Base_Width': radial(band(H,.77,.045)*max(0,1-abs(W)*1.3),.02,0)
    elif name=='Shoulder_Roundness': radial(band(H,.72,.07)*smooth(abs(W),.35,.75),.022,.018)
    elif name=='Forearm_Fullness':
        m=vg_weight(obj,vid,['lowerarm_l','lowerarm_r','lowerarm_twist_01_l','lowerarm_twist_01_r']); radial(m,.02,.02)
    elif name=='Butt_Size': radial(band(H,.47,.09)*max(0,1-abs(W)*.35),.018,.05)
    elif name=='Butt_Projection': out[dA]+=-fs*S[dA]*.07*band(H,.48,.08)*max(0,1-abs(W)*.7)
    elif name=='Glute_Width': radial(band(H,.47,.085),.04,0)
    elif name=='Glute_Upper_Fullness': radial(band(H,.51,.055),.022,.03)
    elif name=='Glute_Lower_Fullness': radial(band(H,.43,.055),.022,.03)
    elif name=='OuterThigh_Fullness': radial(band(H,.38,.10)*smooth(abs(W),.18,.65),.035,.018)
    elif name=='Ankle_Width': radial(band(H,.08,.05),.018,0)
    elif name=='Foot_Instep_Height': out[hA]+=S[hA]*.012*band(H,.035,.035)
    elif name.startswith('Breast_') or name=='Underbust_Width':
        m=band(H,.66,.065)*max(0,1-abs(W)*.9)
        if name=='Breast_Size': out[dA]+=fs*S[dA]*.055*m; out[wA]+=math.copysign(1,W if W else 1)*S[wA]*.018*m
        elif name=='Breast_Fullness': out[dA]+=fs*S[dA]*.04*m
        elif name=='Breast_Height': out[hA]+=S[hA]*.018*m
        elif name=='Breast_Spacing': out[wA]+=math.copysign(1,W if W else 1)*S[wA]*.025*m
        elif name=='Breast_Projection': out[dA]+=fs*S[dA]*.06*m
        elif name=='Underbust_Width': out[wA]+=math.copysign(1,W if W else 1)*S[wA]*.025*band(H,.625,.035)
        elif name=='Breast_Upper_Fullness': out[dA]+=fs*S[dA]*.035*band(H,.69,.04)*max(0,1-abs(W)*.9)
        elif name=='Breast_Lower_Fullness': out[dA]+=fs*S[dA]*.035*band(H,.635,.04)*max(0,1-abs(W)*.9)
        elif name=='Breast_Base_Width': out[wA]+=math.copysign(1,W if W else 1)*S[wA]*.025*m
    elif name=='Palm_Thickness':
        m=vg_weight(obj,vid,['hand_l','hand_r']); radial(m,.012,.02)
    elif name=='Wrist_Width':
        m=max(vg_weight(obj,vid,['hand_l','hand_r','lowerarm_l','lowerarm_r']),0); radial(m*.55,.018,0)
    elif name=='Finger_Thickness':
        names=[f'{f}_{s}_{lr}' for f in ('thumb','index','middle','ring','pinky') for s in ('01','02','03') for lr in ('l','r')]
        m=vg_weight(obj,vid,names); radial(m,.012,.012)
    return out

def face_delta(name,v,vid,obj,c,fs):
    H,W,D=ncoords(v,c); wA,dA,hA=c['w'],c['d'],c['h']; S=c['spans']; out=Vector((0,0,0))
    face= smooth(H,.79,.84)
    # face local bands (bbox-normalized); conservative by design
    jaw=band(H,.835,.055)*face; chin=band(H,.805,.032)*face; cheeks=band(H,.885,.045)*face; eyes=band(H,.925,.030)*face
    brows=band(H,.95,.022)*face; nose=band(H,.90,.060)*face*max(0,1-abs(W)*2.8); mouth=band(H,.855,.030)*face*max(0,1-abs(W)*2.6); ears=band(H,.91,.075)*smooth(abs(W),.68,.9)
    sgnW=math.copysign(1,W if abs(W)>1e-6 else 1)
    if name=='Face_Width': out[wA]+=sgnW*S[wA]*.03*face
    elif name=='Face_Height': out[hA]+=S[hA]*.018*face*smooth(H,.82,.98)
    elif name=='Jaw_Width': out[wA]+=sgnW*S[wA]*.035*jaw
    elif name=='Jaw_Height': out[hA]-=S[hA]*.015*jaw
    elif name=='Jaw_Angle': out[wA]+=sgnW*S[wA]*.025*jaw*smooth(abs(W),.30,.75)
    elif name=='Chin_Width': out[wA]+=sgnW*S[wA]*.025*chin
    elif name=='Chin_Height': out[hA]-=S[hA]*.018*chin
    elif name=='Chin_Depth': out[dA]+=fs*S[dA]*.035*chin*max(0,1-abs(W)*1.6)
    elif name=='Cheeks_Width': out[wA]+=sgnW*S[wA]*.03*cheeks
    elif name=='Cheeks_Height': out[hA]+=S[hA]*.012*cheeks
    elif name=='Temples_Width': out[wA]+=sgnW*S[wA]*.02*band(H,.95,.045)*face
    elif name=='Eyes_Size': out[wA]+=sgnW*S[wA]*.010*eyes; out[hA]+=math.copysign(1,H-.925)*S[hA]*.006*eyes
    elif name=='Eyes_Spacing': out[wA]+=sgnW*S[wA]*.018*eyes
    elif name=='Eyes_Height': out[hA]+=S[hA]*.012*eyes
    elif name=='Eyes_Tilt': out[hA]+=S[hA]*.010*eyes*sgnW
    elif name=='Eyes_Depth': out[dA]+=fs*S[dA]*.018*eyes
    elif name=='Brows_Height': out[hA]+=S[hA]*.012*brows
    elif name=='Brows_Width': out[wA]+=sgnW*S[wA]*.018*brows
    elif name=='Nose_Overall': out[dA]+=fs*S[dA]*.03*nose; out[hA]+=S[hA]*.006*nose
    elif name=='Nose_Width': out[wA]+=sgnW*S[wA]*.014*nose
    elif name=='Nose_Length': out[hA]-=S[hA]*.018*nose
    elif name=='Nose_Bridge': out[dA]+=fs*S[dA]*.018*band(H,.93,.04)*max(0,1-abs(W)*3.5)
    elif name=='Nose_Tip': out[dA]+=fs*S[dA]*.025*band(H,.875,.025)*max(0,1-abs(W)*3.5)
    elif name=='Mouth_Width': out[wA]+=sgnW*S[wA]*.02*mouth
    elif name=='Mouth_Height': out[hA]+=math.copysign(1,H-.855)*S[hA]*.006*mouth
    elif name=='Lips_Fullness': out[dA]+=fs*S[dA]*.022*mouth
    elif name=='Upper_Lip_Fullness': out[dA]+=fs*S[dA]*.024*band(H,.865,.014)*max(0,1-abs(W)*2.6)
    elif name=='Lower_Lip_Fullness': out[dA]+=fs*S[dA]*.024*band(H,.845,.014)*max(0,1-abs(W)*2.6)
    elif name=='Ears_Size': out[wA]+=sgnW*S[wA]*.018*ears; out[hA]+=math.copysign(1,H-.91)*S[hA]*.008*ears
    elif name=='Ears_Length': out[hA]+=math.copysign(1,H-.91)*S[hA]*.014*ears
    elif name=='Ears_Angle': out[dA]-=fs*S[dA]*.02*ears
    elif name=='Face_Asymmetry': out[wA]+=S[wA]*.006*face*(1 if W>0 else -.35)
    elif name=='Upper_Lid': out[hA]-=S[hA]*.005*band(H,.936,.012)*face
    elif name=='Lower_Lid': out[hA]+=S[hA]*.005*band(H,.914,.012)*face
    elif name=='Nose_Projection': out[dA]+=fs*S[dA]*.035*nose
    elif name=='Brows_Angle': out[hA]+=S[hA]*.008*brows*sgnW
    return out

def create_key(obj,name,c,fs):
    kb=obj.shape_key_add(name=name,from_mix=False)
    changed=0; maxd=0.0
    for i,v in enumerate(c['base']):
        d=body_delta(name,v,i,obj,c,fs) if name in BODY else face_delta(name,v,i,obj,c,fs)
        if d.length>1e-10: changed+=1; maxd=max(maxd,d.length)
        kb.data[i].co=v+d
    kb.slider_min=-0.65 if name!='Face_Asymmetry' else -0.35; kb.slider_max=1.0 if name!='Face_Asymmetry' else .35
    return changed,maxd

def export(path):
    os.makedirs(os.path.dirname(path),exist_ok=True)
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.fbx(filepath=path,use_selection=False,apply_unit_scale=True,apply_scale_options='FBX_SCALE_ALL',use_space_transform=True,bake_space_transform=False,object_types={'ARMATURE','MESH','EMPTY'},use_mesh_modifiers=False,add_leaf_bones=False,bake_anim=False,path_mode='AUTO')

def main():
    a=args(); src=os.path.abspath(a.input); out=os.path.abspath(a.output); rep=os.path.abspath(a.report)
    if src==out: raise RuntimeError('Refusing source overwrite')
    clear(); import_fbx(src); obj=mesh_obj()
    if len(obj.data.vertices)!=EXPECTED_VERTS: raise RuntimeError(f'Vertex count {len(obj.data.vertices)} != {EXPECTED_VERTS}')
    if obj.data.shape_keys:
        # protect against duplicate production pass
        existing=[k.name for k in obj.data.shape_keys.key_blocks]
        if any(n in existing for n in ALL): raise RuntimeError('Source already contains v161 target names; use clean source')
    obj.shape_key_add(name='Basis',from_mix=False)
    c=make_context(obj); results=[]
    for n in ALL:
        ch,mx=create_key(obj,n,c,a.front_sign); results.append({'name':n,'changedVertices':ch,'maxDeltaLocal':mx})
    export(out)
    os.makedirs(os.path.dirname(rep),exist_ok=True)
    report={'version':'v161','source':src,'output':out,'mesh':obj.name,'vertices':len(obj.data.vertices),'heightAxis':c['h'],'widthAxis':c['w'],'depthAxis':c['d'],'frontSign':a.front_sign,'basisPlusMorphs':1+len(ALL),'body':len(BODY),'face':len(FACE),'topologyEdited':False,'sourceOverwritten':False,'results':results,'status':'EXPORTED_REQUIRES_VISUAL_QA_AND_UE_MORPH_COUNT_CHECK'}
    with open(rep,'w',encoding='utf-8') as f: json.dump(report,f,ensure_ascii=False,indent=2)
    print('IRONOATH_V161_BASE_MORPHS_EXPORTED',out)

if __name__=='__main__': main()
