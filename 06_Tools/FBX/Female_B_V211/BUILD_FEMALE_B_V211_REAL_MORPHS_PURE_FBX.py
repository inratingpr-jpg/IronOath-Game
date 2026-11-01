import os, sys, struct, zlib, json, math, shutil, csv, hashlib
from pathlib import Path
import numpy as np

SRC_ROOT=Path('/mnt/data/IronOath_v210_FEMALE_B_FINAL_PRODUCTION_MERGE')
OUT_ROOT=Path('/mnt/data/IronOath_v211_FEMALE_B_REAL_MORPH_EXPORT')
SRC_FBX=SRC_ROOT/'01_Character/01_Models/Female_B/GameMesh_v210_UE5_SOURCE/IronOath_Female_B_v210_UE5_SOURCE.fbx'
PROFILE=SRC_ROOT/'01_Character/04_Morphs/V176_Corrective_Sculpts/FEMALE_B_CORRECTIVE_SCULPT_PROFILES_V176.json'

BODY=['Body_Fat','Hips_Fullness','Thigh_Fullness','UpperArm_Fullness','Calf_Fullness','Back_Width','Ribcage_Width','Ribcage_Depth','Pelvis_Soft_Width','Belly_Fullness','Abdomen_Depth','Lower_Abdomen_Fullness','Flank_Fullness','Lumbar_Curve','Trapezius_Fullness','Neck_Base_Width','Shoulder_Roundness','Forearm_Fullness','Butt_Size','Butt_Projection','Glute_Width','Glute_Upper_Fullness','Glute_Lower_Fullness','OuterThigh_Fullness','Ankle_Width','Foot_Instep_Height','Breast_Size','Breast_Fullness','Breast_Height','Breast_Spacing','Breast_Projection','Underbust_Width','Breast_Upper_Fullness','Breast_Lower_Fullness','Breast_Base_Width','Palm_Thickness','Wrist_Width','Finger_Thickness']
FACE=['Face_Width','Face_Height','Jaw_Width','Jaw_Height','Jaw_Angle','Chin_Width','Chin_Height','Chin_Depth','Cheeks_Width','Cheeks_Height','Temples_Width','Eyes_Size','Eyes_Spacing','Eyes_Height','Eyes_Tilt','Eyes_Depth','Brows_Height','Brows_Width','Nose_Overall','Nose_Width','Nose_Length','Nose_Bridge','Nose_Tip','Mouth_Width','Mouth_Height','Lips_Fullness','Upper_Lip_Fullness','Lower_Lip_Fullness','Ears_Size','Ears_Length','Ears_Angle','Face_Asymmetry','Upper_Lid','Lower_Lid','Nose_Projection','Brows_Angle']
CORRECTIVES=['Corrective_Shoulder_Raise_L','Corrective_Shoulder_Raise_R','Corrective_Elbow_Flex_L','Corrective_Elbow_Flex_R','Corrective_Knee_Flex_L','Corrective_Knee_Flex_R','Corrective_Squat_Pelvis','Corrective_Lunge_Hip_L','Corrective_Lunge_Hip_R','Corrective_Torso_Twist_L','Corrective_Torso_Twist_R','Corrective_Torso_Bend_Fwd','Corrective_Seated_Hip']
ALL=BODY+FACE+CORRECTIVES
EXPECTED_VERTS=38012

class Node:
    __slots__=('name','props','children')
    def __init__(self,name,props=None,children=None):
        self.name=name; self.props=props or []; self.children=children or []

def read_prop(f):
    tb=f.read(1)
    if not tb: raise EOFError
    t=tb.decode('ascii')
    if t=='Y': return t,struct.unpack('<h',f.read(2))[0]
    if t=='C': return t,struct.unpack('<?',f.read(1))[0]
    if t=='I': return t,struct.unpack('<i',f.read(4))[0]
    if t=='F': return t,struct.unpack('<f',f.read(4))[0]
    if t=='D': return t,struct.unpack('<d',f.read(8))[0]
    if t=='L': return t,struct.unpack('<q',f.read(8))[0]
    if t in ('R','S'):
        n=struct.unpack('<I',f.read(4))[0]; b=f.read(n)
        return t,(b.decode('utf-8','replace') if t=='S' else b)
    if t in 'fdlibc':
        n,enc,cl=struct.unpack('<III',f.read(12)); b=f.read(cl); raw=zlib.decompress(b) if enc else b
        fmt={'f':'f','d':'d','l':'q','i':'i','b':'b','c':'b'}[t]; sz={'f':4,'d':8,'l':8,'i':4,'b':1,'c':1}[t]
        arr=np.frombuffer(raw[:n*sz],dtype={'f':'<f4','d':'<f8','l':'<i8','i':'<i4','b':'i1','c':'i1'}[t]).copy()
        return t,arr
    raise ValueError('unknown prop '+t)

def read_node(f,ver):
    hs=25 if ver>=7500 else 13
    h=f.read(hs)
    if len(h)<hs:return None
    if ver>=7500: end,np_,plen,nlen=struct.unpack('<QQQB',h)
    else: end,np_,plen,nlen=struct.unpack('<IIIB',h)
    if end==0:return None
    name=f.read(nlen).decode('utf-8','replace')
    props=[read_prop(f) for _ in range(np_)]
    children=[]
    while f.tell()<end-hs:
        pos=f.tell(); c=read_node(f,ver)
        if c is None: break
        children.append(c)
        if f.tell()<=pos: raise RuntimeError('FBX parse stuck')
    f.seek(end)
    return Node(name,props,children)

def load_fbx(path):
    with open(path,'rb') as f:
        header=f.read(23); ver=struct.unpack('<I',f.read(4))[0]
        nodes=[]
        while True:
            pos=f.tell(); n=read_node(f,ver)
            if n is None:
                footer=f.read(); break
            nodes.append(n)
    return header,ver,nodes,footer

def prop_bytes(p):
    t,v=p
    if t=='Y': return b'Y'+struct.pack('<h',int(v))
    if t=='C': return b'C'+struct.pack('<?',bool(v))
    if t=='I': return b'I'+struct.pack('<i',int(v))
    if t=='F': return b'F'+struct.pack('<f',float(v))
    if t=='D': return b'D'+struct.pack('<d',float(v))
    if t=='L': return b'L'+struct.pack('<q',int(v))
    if t=='R':
        b=bytes(v); return b'R'+struct.pack('<I',len(b))+b
    if t=='S':
        b=str(v).encode('utf-8'); return b'S'+struct.pack('<I',len(b))+b
    if t in 'fdlibc':
        a=np.asarray(v,dtype={'f':'<f4','d':'<f8','l':'<i8','i':'<i4','b':'i1','c':'i1'}[t])
        raw=a.tobytes(order='C'); comp=zlib.compress(raw,6)
        return t.encode()+struct.pack('<III',a.size,1,len(comp))+comp
    raise ValueError(t)

def node_bytes(n,start,ver):
    name=n.name.encode('utf-8'); props=b''.join(prop_bytes(p) for p in n.props)
    hs=25 if ver>=7500 else 13
    cursor=start+hs+len(name)+len(props)
    cb=[]
    for c in n.children:
        b=node_bytes(c,cursor,ver); cb.append(b); cursor+=len(b)
    tail=(b'\0'*hs) if n.children else b''
    end=cursor+len(tail)
    if ver>=7500: hdr=struct.pack('<QQQB',end,len(n.props),len(props),len(name))
    else: hdr=struct.pack('<IIIB',end,len(n.props),len(props),len(name))
    return hdr+name+props+b''.join(cb)+tail

def save_fbx(path,header,ver,nodes,footer):
    out=bytearray(header+struct.pack('<I',ver)); cur=len(out)
    for n in nodes:
        b=node_bytes(n,cur,ver); out.extend(b); cur+=len(b)
    hs=25 if ver>=7500 else 13
    out.extend(b'\0'*hs)
    out.extend(footer)
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes(out)

def child(n,name): return next((c for c in n.children if c.name==name),None)
def clean_name(s): return str(s).split('\x00',1)[0]
def normalize(v,fallback=None):
    v=np.asarray(v,dtype=float); L=np.linalg.norm(v)
    if L>1e-12:return v/L
    return np.asarray(fallback if fallback is not None else [0,0,0],dtype=float)

def smooth(x,a,b):
    x=np.asarray(x,float); t=np.clip((x-a)/(b-a),0,1) if a!=b else (x>=b).astype(float)
    return t*t*(3-2*t)
def band(x,c,r):
    d=np.abs(np.asarray(x,float)-c)/max(r,1e-6); out=np.zeros_like(d); m=d<1; out[m]=(1-d[m]*d[m])**2; return out

def parse_scene(nodes):
    objs=next(n for n in nodes if n.name=='Objects')
    conns=next(n for n in nodes if n.name=='Connections')
    geom=next(c for c in objs.children if c.name=='Geometry' and len(c.props)>2 and c.props[2][1]=='Mesh')
    gid=int(geom.props[0][1])
    verts=np.asarray(child(geom,'Vertices').props[0][1],dtype=np.float64).reshape(-1,3)
    if len(verts)!=EXPECTED_VERTS: raise RuntimeError(f'verts {len(verts)} != {EXPECTED_VERTS}')
    # Skin cluster weights by deformer name.
    weights={}
    for c in objs.children:
        if c.name=='Deformer' and len(c.props)>2 and c.props[2][1]=='Cluster':
            nm=clean_name(c.props[1][1]); ix=child(c,'Indexes'); ww=child(c,'Weights')
            if ix is None or ww is None: continue
            a=np.zeros(len(verts),dtype=np.float64)
            idx=np.asarray(ix.props[0][1],dtype=np.int64); val=np.asarray(ww.props[0][1],dtype=np.float64)
            a[idx]=val; weights[nm]=a
    if len(weights)<50: raise RuntimeError('skin clusters missing')
    return objs,conns,geom,gid,verts,weights

def vg(weights,names):
    arr=[weights[n] for n in names if n in weights]
    return np.maximum.reduce(arr) if arr else np.zeros(EXPECTED_VERTS)

def base_morphs(verts,weights):
    mins=verts.min(0); maxs=verts.max(0); spans=maxs-mins; h=int(np.argmax(spans)); rem=[i for i in range(3) if i!=h]; w=rem[int(np.argmax(spans[rem]))]; d=[i for i in rem if i!=w][0]; ctr=(mins+maxs)/2
    H=(verts[:,h]-mins[h])/max(spans[h],1e-9); W=(verts[:,w]-ctr[w])/(max(spans[w],1e-9)*.5); D=(verts[:,d]-ctr[d])/(max(spans[d],1e-9)*.5)
    fs=1.0; sw=np.where(np.abs(W)>1e-5,np.sign(W),1.0); sd=np.where(np.abs(D)>1e-5,np.sign(D),fs)
    out={}
    def radial(mask,aw=0,ad=0):
        z=np.zeros_like(verts); z[:,w]=sw*spans[w]*aw*mask; z[:,d]=sd*spans[d]*ad*mask; return z
    for name in BODY:
        z=np.zeros_like(verts)
        if name=='Body_Fat': z=radial(band(H,.50,.38),.025,.035)
        elif name=='Hips_Fullness': z=radial(band(H,.47,.10),.04,.035)
        elif name=='Thigh_Fullness':
            m=np.maximum(vg(weights,['thigh_l','thigh_r','thigh_twist_01_l','thigh_twist_01_r']),band(H,.35,.13)*np.where(np.abs(W)>.18,1,.35)); z=radial(m,.03,.03)
        elif name=='UpperArm_Fullness': z=radial(vg(weights,['upperarm_l','upperarm_r','upperarm_twist_01_l','upperarm_twist_01_r']),.025,.025)
        elif name=='Calf_Fullness':
            m=np.maximum(vg(weights,['calf_l','calf_r']),band(H,.18,.12)*np.where(np.abs(W)>.12,1,.2)); z=radial(m,.025,.025)
        elif name=='Back_Width': z=radial(band(H,.66,.16),.035,0)
        elif name=='Ribcage_Width': z=radial(band(H,.62,.14),.03,0)
        elif name=='Ribcage_Depth': z=radial(band(H,.62,.14),0,.04)
        elif name=='Pelvis_Soft_Width': z=radial(band(H,.48,.09),.035,0)
        elif name=='Belly_Fullness': z[:,d]=fs*spans[d]*.06*band(H,.53,.09)*np.maximum(0,1-np.abs(W)*.7)
        elif name=='Abdomen_Depth': z[:,d]=fs*spans[d]*.045*band(H,.56,.14)*np.maximum(0,1-np.abs(W)*.8)
        elif name=='Lower_Abdomen_Fullness': z[:,d]=fs*spans[d]*.05*band(H,.49,.07)*np.maximum(0,1-np.abs(W)*.75)
        elif name=='Flank_Fullness': z=radial(band(H,.55,.10)*smooth(np.abs(W),.25,.7),.035,.018)
        elif name=='Lumbar_Curve': z[:,d]=-fs*spans[d]*.035*band(H,.57,.09)*np.maximum(0,1-np.abs(W))
        elif name=='Trapezius_Fullness': z=radial(band(H,.73,.07)*smooth(np.abs(W),.15,.55),.018,.018)
        elif name=='Neck_Base_Width': z=radial(band(H,.77,.045)*np.maximum(0,1-np.abs(W)*1.3),.02,0)
        elif name=='Shoulder_Roundness': z=radial(band(H,.72,.07)*smooth(np.abs(W),.35,.75),.022,.018)
        elif name=='Forearm_Fullness': z=radial(vg(weights,['lowerarm_l','lowerarm_r','lowerarm_twist_01_l','lowerarm_twist_01_r']),.02,.02)
        elif name=='Butt_Size': z=radial(band(H,.47,.09)*np.maximum(0,1-np.abs(W)*.35),.018,.05)
        elif name=='Butt_Projection': z[:,d]=-fs*spans[d]*.07*band(H,.48,.08)*np.maximum(0,1-np.abs(W)*.7)
        elif name=='Glute_Width': z=radial(band(H,.47,.085),.04,0)
        elif name=='Glute_Upper_Fullness': z=radial(band(H,.51,.055),.022,.03)
        elif name=='Glute_Lower_Fullness': z=radial(band(H,.43,.055),.022,.03)
        elif name=='OuterThigh_Fullness': z=radial(band(H,.38,.10)*smooth(np.abs(W),.18,.65),.035,.018)
        elif name=='Ankle_Width': z=radial(band(H,.08,.05),.018,0)
        elif name=='Foot_Instep_Height': z[:,h]=spans[h]*.012*band(H,.035,.035)
        elif name.startswith('Breast_') or name=='Underbust_Width':
            m=band(H,.66,.065)*np.maximum(0,1-np.abs(W)*.9)
            if name=='Breast_Size': z[:,d]=fs*spans[d]*.055*m; z[:,w]=sw*spans[w]*.018*m
            elif name=='Breast_Fullness': z[:,d]=fs*spans[d]*.04*m
            elif name=='Breast_Height': z[:,h]=spans[h]*.018*m
            elif name=='Breast_Spacing': z[:,w]=sw*spans[w]*.025*m
            elif name=='Breast_Projection': z[:,d]=fs*spans[d]*.06*m
            elif name=='Underbust_Width': z[:,w]=sw*spans[w]*.025*band(H,.625,.035)
            elif name=='Breast_Upper_Fullness': z[:,d]=fs*spans[d]*.035*band(H,.69,.04)*np.maximum(0,1-np.abs(W)*.9)
            elif name=='Breast_Lower_Fullness': z[:,d]=fs*spans[d]*.035*band(H,.635,.04)*np.maximum(0,1-np.abs(W)*.9)
            elif name=='Breast_Base_Width': z[:,w]=sw*spans[w]*.025*m
        elif name=='Palm_Thickness': z=radial(vg(weights,['hand_l','hand_r']),.012,.02)
        elif name=='Wrist_Width': z=radial(vg(weights,['hand_l','hand_r','lowerarm_l','lowerarm_r'])*.55,.018,0)
        elif name=='Finger_Thickness':
            names=[f'{f}_{s}_{lr}' for f in ('thumb','index','middle','ring','pinky') for s in ('01','02','03') for lr in ('l','r')]; z=radial(vg(weights,names),.012,.012)
        out[name]=z
    face=smooth(H,.79,.84); jaw=band(H,.835,.055)*face; chin=band(H,.805,.032)*face; cheeks=band(H,.885,.045)*face; eyes=band(H,.925,.030)*face; brows=band(H,.95,.022)*face; nose=band(H,.90,.060)*face*np.maximum(0,1-np.abs(W)*2.8); mouth=band(H,.855,.030)*face*np.maximum(0,1-np.abs(W)*2.6); sgnW=np.where(np.abs(W)>1e-6,np.sign(W),1)
    # Original v161 ear mask used whole-body width, so this source produced empty ear morphs.
    # v211 localizes ear selection to the head-weighted bbox while preserving topology.
    headw=weights.get('head',np.zeros(EXPECTED_VERTS)); hm=headw>.10
    if hm.any():
        hc=(verts[hm,w].min()+verts[hm,w].max())*.5; hh=max((verts[hm,w].max()-verts[hm,w].min())*.5,1e-9); HW=(verts[:,w]-hc)/hh
    else: HW=W
    ears=band(H,.91,.085)*smooth(np.abs(HW),.62,.90)*np.clip(headw*2.0,0,1)
    for name in FACE:
        z=np.zeros_like(verts)
        if name=='Face_Width': z[:,w]=sgnW*spans[w]*.03*face
        elif name=='Face_Height': z[:,h]=spans[h]*.018*face*smooth(H,.82,.98)
        elif name=='Jaw_Width': z[:,w]=sgnW*spans[w]*.035*jaw
        elif name=='Jaw_Height': z[:,h]=-spans[h]*.015*jaw
        elif name=='Jaw_Angle': z[:,w]=sgnW*spans[w]*.025*jaw*smooth(np.abs(W),.30,.75)
        elif name=='Chin_Width': z[:,w]=sgnW*spans[w]*.025*chin
        elif name=='Chin_Height': z[:,h]=-spans[h]*.018*chin
        elif name=='Chin_Depth': z[:,d]=fs*spans[d]*.035*chin*np.maximum(0,1-np.abs(W)*1.6)
        elif name=='Cheeks_Width': z[:,w]=sgnW*spans[w]*.03*cheeks
        elif name=='Cheeks_Height': z[:,h]=spans[h]*.012*cheeks
        elif name=='Temples_Width': z[:,w]=sgnW*spans[w]*.02*band(H,.95,.045)*face
        elif name=='Eyes_Size': z[:,w]=sgnW*spans[w]*.010*eyes; z[:,h]=np.where(H-.925<0,-1,1)*spans[h]*.006*eyes
        elif name=='Eyes_Spacing': z[:,w]=sgnW*spans[w]*.018*eyes
        elif name=='Eyes_Height': z[:,h]=spans[h]*.012*eyes
        elif name=='Eyes_Tilt': z[:,h]=spans[h]*.010*eyes*sgnW
        elif name=='Eyes_Depth': z[:,d]=fs*spans[d]*.018*eyes
        elif name=='Brows_Height': z[:,h]=spans[h]*.012*brows
        elif name=='Brows_Width': z[:,w]=sgnW*spans[w]*.018*brows
        elif name=='Nose_Overall': z[:,d]=fs*spans[d]*.03*nose; z[:,h]=spans[h]*.006*nose
        elif name=='Nose_Width': z[:,w]=sgnW*spans[w]*.014*nose
        elif name=='Nose_Length': z[:,h]=-spans[h]*.018*nose
        elif name=='Nose_Bridge': z[:,d]=fs*spans[d]*.018*band(H,.93,.04)*np.maximum(0,1-np.abs(W)*3.5)
        elif name=='Nose_Tip': z[:,d]=fs*spans[d]*.025*band(H,.875,.025)*np.maximum(0,1-np.abs(W)*3.5)
        elif name=='Mouth_Width': z[:,w]=sgnW*spans[w]*.02*mouth
        elif name=='Mouth_Height': z[:,h]=np.where(H-.855<0,-1,1)*spans[h]*.006*mouth
        elif name=='Lips_Fullness': z[:,d]=fs*spans[d]*.022*mouth
        elif name=='Upper_Lip_Fullness': z[:,d]=fs*spans[d]*.024*band(H,.865,.014)*np.maximum(0,1-np.abs(W)*2.6)
        elif name=='Lower_Lip_Fullness': z[:,d]=fs*spans[d]*.024*band(H,.845,.014)*np.maximum(0,1-np.abs(W)*2.6)
        elif name=='Ears_Size': z[:,w]=sgnW*spans[w]*.018*ears; z[:,h]=np.where(H-.91<0,-1,1)*spans[h]*.008*ears
        elif name=='Ears_Length': z[:,h]=np.where(H-.91<0,-1,1)*spans[h]*.014*ears
        elif name=='Ears_Angle': z[:,d]=-fs*spans[d]*.02*ears
        elif name=='Face_Asymmetry': z[:,w]=spans[w]*.006*face*np.where(W>0,1,-.35)
        elif name=='Upper_Lid': z[:,h]=-spans[h]*.005*band(H,.936,.012)*face
        elif name=='Lower_Lid': z[:,h]=spans[h]*.005*band(H,.914,.012)*face
        elif name=='Nose_Projection': z[:,d]=fs*spans[d]*.035*nose
        elif name=='Brows_Angle': z[:,h]=spans[h]*.008*brows*sgnW
        out[name]=z
    return out, {'mins':mins.tolist(),'maxs':maxs.tolist(),'spans':spans.tolist(),'heightAxis':h,'widthAxis':w,'depthAxis':d}

def weighted_centroid(verts,w):
    s=float(w.sum()); return ((verts*w[:,None]).sum(0)/s) if s>1e-12 else verts.mean(0)
def bone_point(verts,weights,name):
    if name not in weights: raise RuntimeError('missing weight group '+name)
    return weighted_centroid(verts,weights[name])
def blendw(weights,a,b):
    wa=weights.get(a,np.zeros(EXPECTED_VERTS)); wb=weights.get(b,np.zeros(EXPECTED_VERTS)); return np.minimum(1,2*np.sqrt(np.maximum(0,wa*wb))+.18*np.maximum(wa,wb))
def smooth_falloff(dist,r):
    t=np.clip(1-dist/max(r,1e-12),0,1); return t*t*(3-2*t)
def corrective_morphs(verts,weights,profiles):
    H=max(np.ptp(verts,axis=0)); pelvis=bone_point(verts,weights,'pelvis'); chest=bone_point(verts,weights,'spine_03'); up=normalize(chest-pelvis,[0,0,1])
    fp=[]
    for foot,ball in [('foot_l','ball_l'),('foot_r','ball_r')]:
        v=bone_point(verts,weights,ball)-bone_point(verts,weights,foot); v=v-up*np.dot(v,up)
        if np.linalg.norm(v)>1e-8: fp.append(normalize(v))
    fwd=normalize(np.sum(fp,axis=0) if fp else [0,1,0],[0,1,0]); side=normalize(np.cross(up,fwd),[1,0,0]); lr=bone_point(verts,weights,'upperarm_r')-bone_point(verts,weights,'upperarm_l')
    if np.dot(side,lr)<0: side=-side
    fwd=normalize(np.cross(side,up),fwd)
    out={}; stats=[]
    for p in profiles['targets']:
        name=p['name']; center=bone_point(verts,weights,p['centerBone']); radius=float(p['radiusRatio'])*H; dlt=verts-center; dist=np.linalg.norm(dlt,axis=1); fall=smooth_falloff(dist,radius)
        groups=[weights[n] for n in p.get('groups',[]) if n in weights]; w=np.maximum.reduce(groups) if groups else np.zeros(EXPECTED_VERTS); kind=p['kind']
        if kind in ('elbow','knee','hip') and p.get('parentBone') and p.get('centerBone'): w=np.maximum(w*.65,blendw(weights,p['parentBone'],p['centerBone']))
        if kind=='shoulder': w=np.maximum(w*.65,blendw(weights,p['parentBone'],p['centerBone']))
        w=np.minimum(1,w)*fall; w=np.where(w>0.015,w,0)
        limb=up.copy()
        if p.get('parentBone') in weights and p.get('childBone') in weights: limb=normalize(bone_point(verts,weights,p['childBone'])-bone_point(verts,weights,p['parentBone']),up)
        z=np.zeros_like(verts)
        def radial_perp_rows(D,axis):
            q=D-np.outer(D@axis,axis); L=np.linalg.norm(q,axis=1); res=np.zeros_like(q); m=L>1e-12; res[m]=q[m]/L[m,None]; return res
        sign=np.where((dlt@fwd)<0,-1.0,1.0); lat_sign=np.where((dlt@side)<0,-1.0,1.0)
        if kind=='shoulder':
            rad=radial_perp_rows(dlt,limb); z += rad*(p['amplitudeRatio']*H*w)[:,None]; z += up*(p.get('liftRatio',0)*H*w)[:,None]; depth=np.abs(dlt@fwd)/max(radius,1e-9); z += fwd*(sign*p.get('frontBiasRatio',0)*H*w*np.minimum(1,depth*2))[:,None]
        elif kind=='elbow':
            rad=radial_perp_rows(dlt,limb); z += rad*(p['amplitudeRatio']*H*w)[:,None]; z += fwd*(sign*p.get('forwardBiasRatio',0)*H*w*.65)[:,None]
        elif kind=='knee':
            rad=radial_perp_rows(dlt,limb); z += rad*(p['amplitudeRatio']*H*w)[:,None]; z += fwd*(sign*p.get('forwardBiasRatio',0)*H*w)[:,None]
        elif kind in ('squat_pelvis','seated_hip'):
            lat=lat_sign[:,None]*side; backness=np.maximum(0,((-fwd)@dlt.T)/max(radius,1e-9)); z += lat*(p['lateralRatio']*H*w)[:,None]; z += (-fwd)*(p['backRatio']*H*w*np.minimum(1,backness*2.5))[:,None]; z += up*(p.get('upRatio',0)*H*w)[:,None]; m=np.abs(dlt@side)<radius*.45; z[m]+=lat[m]*(0.0025*H*w[m])[:,None]
        elif kind=='hip':
            rad=radial_perp_rows(dlt,limb); z += rad*(p['amplitudeRatio']*H*w)[:,None]; backness=np.maximum(0,((-fwd)@dlt.T)/max(radius,1e-9)); z += (-fwd)*(p.get('backRatio',0)*H*w*np.minimum(1,backness*2))[:,None]
        elif kind=='torso_twist':
            horiz=dlt-np.outer(dlt@up,up); L=np.linalg.norm(horiz,axis=1); rr=np.zeros_like(horiz); m=L>1e-12; rr[m]=horiz[m]/L[m,None]; sidecoord=np.clip((dlt@side)/max(radius,1e-9),-1,1); z += rr*(p['radialRatio']*H*w)[:,None]; z += fwd*(float(p.get('sign',1))*sidecoord*p['shearRatio']*H*w)[:,None]
        elif kind=='torso_bend':
            z += fwd*(sign*p['depthRatio']*H*w)[:,None]; z += up*(p.get('upRatio',0)*H*w)[:,None]
        mag=np.linalg.norm(z,axis=1); changed=int((mag>1e-8).sum()); mx=float(mag.max()); mean=float(mag[mag>1e-8].mean()) if changed else 0
        out[name]=z; stats.append({'name':name,'changedVertices':changed,'maxDelta':mx,'meanChangedDelta':mean,'maxDeltaHeightRatio':mx/H})
    return out,stats,{'up':up.tolist(),'side':side.tolist(),'forward':fwd.tolist(),'height':H}

def update_definition_count(nodes,typ,delta):
    defs=next(n for n in nodes if n.name=='Definitions')
    ot=next(c for c in defs.children if c.name=='ObjectType' and c.props and c.props[0][1]==typ)
    cnt=child(ot,'Count'); cnt.props[0]=('I',int(cnt.props[0][1])+delta)

def inject_shapes(nodes,objs,conns,gid,morphs,stats):
    ids=[]
    for n in objs.children:
        if n.props and n.props[0][0]=='L': ids.append(int(n.props[0][1]))
    base=max(ids)+100000
    blend_id=base; base+=1
    objs.children.append(Node('Deformer',[('L',blend_id),('S','IronOath_Female_B_v211\x00\x01Deformer'),('S','BlendShape')],[Node('Version',[('I',100)])]))
    conns.children.append(Node('C',[('S','OO'),('L',blend_id),('L',gid)]))
    qa=[]
    for name in ALL:
        delta=np.asarray(morphs[name],dtype=np.float64); mag=np.linalg.norm(delta,axis=1); idx=np.where(mag>1e-10)[0].astype(np.int32); vals=delta[idx].reshape(-1).astype(np.float64); nr=np.zeros_like(vals)
        sid=base; cid=base+1; base+=2
        shape=Node('Geometry',[('L',sid),('S',name+'\x00\x01Geometry'),('S','Shape')],[Node('Properties70'),Node('Version',[('I',100)]),Node('Indexes',[('i',idx)]),Node('Vertices',[('d',vals)]),Node('Normals',[('d',nr)])])
        chan=Node('Deformer',[('L',cid),('S',name+'\x00\x01SubDeformer'),('S','BlendShapeChannel')],[Node('Version',[('I',100)]),Node('DeformPercent',[('D',0.0)]),Node('FullWeights',[('d',np.array([100.0],dtype=np.float64))])])
        objs.children.extend([shape,chan]); conns.children.append(Node('C',[('S','OO'),('L',cid),('L',blend_id)])); conns.children.append(Node('C',[('S','OO'),('L',sid),('L',cid)]))
        qa.append({'name':name,'changedVertices':int(len(idx)),'maxDelta':float(mag.max()),'meanChangedDelta':float(mag[idx].mean()) if len(idx) else 0.0})
    update_definition_count(nodes,'Geometry',len(ALL)); update_definition_count(nodes,'Deformer',1+len(ALL))
    return blend_id,qa

def sha(p):
    h=hashlib.sha256();
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()

def main():
    if OUT_ROOT.exists(): shutil.rmtree(OUT_ROOT)
    shutil.copytree(SRC_ROOT,OUT_ROOT)
    # archive old active v210 source; keep one active Female B FBX.
    old=OUT_ROOT/'01_Character/01_Models/Female_B/GameMesh_v210_UE5_SOURCE'
    arch=OUT_ROOT/'01_Character/99_SourceArchive/Female_B_v210_UE5_SOURCE_BACKUP'
    if arch.exists(): shutil.rmtree(arch)
    arch.parent.mkdir(parents=True,exist_ok=True); shutil.move(str(old),str(arch))
    newdir=OUT_ROOT/'01_Character/01_Models/Female_B/GameMesh_v211_REAL_MORPHS'; newdir.mkdir(parents=True,exist_ok=True)
    # copy textures from archived source alongside new FBX
    for x in arch.iterdir():
        if x.is_dir() and x.suffix.lower()=='.fbm': shutil.copytree(x,newdir/x.name)
    header,ver,nodes,footer=load_fbx(arch/'IronOath_Female_B_v210_UE5_SOURCE.fbx')
    objs,conns,geom,gid,verts,weights=parse_scene(nodes)
    bm,ctx=base_morphs(verts,weights); profiles=json.load(open(OUT_ROOT/'01_Character/04_Morphs/V176_Corrective_Sculpts/FEMALE_B_CORRECTIVE_SCULPT_PROFILES_V176.json',encoding='utf-8')); cm,cstats,axes=corrective_morphs(verts,weights,profiles); morphs={**bm,**cm}
    if set(morphs)!=set(ALL): raise RuntimeError('morph set mismatch')
    pre_counts={n:int((np.linalg.norm(morphs[n],axis=1)>1e-10).sum()) for n in ALL}
    empty=[n for n,c in pre_counts.items() if c<32]
    if empty: raise RuntimeError('Morphs below real-geometry gate (<32 changed vertices): '+', '.join(f'{n}={pre_counts[n]}' for n in empty))
    bid,qam=inject_shapes(nodes,objs,conns,gid,morphs,cstats)
    outfbx=newdir/'IronOath_Female_B_v211_REAL_MORPHS.fbx'; save_fbx(outfbx,header,ver,nodes,footer)
    # Reparse structural QA
    h2,v2,n2,f2=load_fbx(outfbx); o2=next(n for n in n2 if n.name=='Objects'); c2=next(n for n in n2 if n.name=='Connections')
    shapes=[n for n in o2.children if n.name=='Geometry' and len(n.props)>2 and n.props[2][1]=='Shape']; chans=[n for n in o2.children if n.name=='Deformer' and len(n.props)>2 and n.props[2][1]=='BlendShapeChannel']; blends=[n for n in o2.children if n.name=='Deformer' and len(n.props)>2 and n.props[2][1]=='BlendShape']
    names=[clean_name(n.props[1][1]) for n in shapes]
    if len(shapes)!=87 or len(chans)!=87 or len(blends)!=1 or set(names)!=set(ALL): raise RuntimeError(f'struct QA fail shapes={len(shapes)} chans={len(chans)} blends={len(blends)}')
    # Corrective gates
    limits=profiles['limits']; corr_fail=[]
    for r in cstats:
        if r['changedVertices']<limits['minimumChangedVerticesPerMorph'] or r['maxDeltaHeightRatio']<limits['minimumMaxDeltaHeightRatio'] or r['maxDeltaHeightRatio']>limits['maximumMaxDeltaHeightRatio']: corr_fail.append(r['name'])
    # update active schema
    schema=OUT_ROOT/'01_Character/00_Schema/FEMALE_B_ACTIVE_ASSET_V211.json'
    schema.write_text(json.dumps({'version':'v211','status':'ACTIVE_UE5_FEMALE_B_REAL_MORPHS','activeFbx':'01_Character/01_Models/Female_B/GameMesh_v211_REAL_MORPHS/IronOath_Female_B_v211_REAL_MORPHS.fbx','vertices':38012,'morphTargets':87,'shapeKeysIncludingBasis':88,'baseMorphs':74,'correctiveMorphs':13,'skeletonPolicy':'preserved_from_v210_no_new_skeleton','oldV210Source':'01_Character/99_SourceArchive/Female_B_v210_UE5_SOURCE_BACKUP/','unrealImport':{'skeletalMesh':True,'importMorphTargets':True,'importAnimations':False,'skeleton':'reuse_existing_Female_B_skeleton'},'qaStatus':'STRUCTURAL_PASS_REQUIRES_UE5_IMPORT_VISUAL_QA'},ensure_ascii=False,indent=2),encoding='utf-8')
    oldschema=OUT_ROOT/'01_Character/00_Schema/FEMALE_B_ACTIVE_ASSET_V210.json'
    if oldschema.exists(): oldschema.rename(oldschema.with_name('FEMALE_B_ACTIVE_ASSET_V210_ARCHIVED.json'))
    qa_dir=OUT_ROOT/'07_QA/CURRENT_FEMALE_B'; qa_dir.mkdir(parents=True,exist_ok=True)
    report={'version':'v211','system':'IronOath.FemaleB.PureFBXRealMorphExport','method':'direct FBX 7.4 BlendShape injection matching project FBX structure; geometry deltas generated from v161/v176 formulas','source':str(SRC_FBX.name),'output':str(outfbx.relative_to(OUT_ROOT)),'fbxVersion':ver,'vertices':len(verts),'skinWeightGroups':len(weights),'baseMorphTargets':74,'correctiveMorphTargets':13,'morphTargets':87,'shapeKeysIncludingBasis':88,'blendShapeDeformers':len(blends),'blendShapeChannels':len(chans),'shapeGeometries':len(shapes),'bboxContext':ctx,'correctiveAxes':axes,'correctiveGateFailures':corr_fail,'morphQA':qam,'correctiveQA':cstats,'sourceSHA256':sha(arch/'IronOath_Female_B_v210_UE5_SOURCE.fbx'),'outputSHA256':sha(outfbx),'status':'PASS_STRUCTURAL_FBX_REAL_MORPH_TARGETS' if not corr_fail else 'PASS_STRUCTURAL_WITH_CORRECTIVE_GATE_WARNINGS','limitations':['No Blender/Unreal executable is available in this container, so final UE5 importer recognition and visual deformation must be confirmed in UE5.8.','Skeleton hierarchy/weights are preserved from v210; v211 changes only FBX BlendShape content and active asset packaging.']}
    (qa_dir/'FEMALE_B_V211_REAL_MORPH_EXPORT_QA.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    # UE import instructions
    doc=OUT_ROOT/'09_Documentation/Female_B_V211_UNREAL_IMPORT_RU.txt'
    doc.write_text('''IRONOATH v211 — FEMALE B REAL MORPH EXPORT\n\nАКТИВНЫЙ FBX:\n01_Character/01_Models/Female_B/GameMesh_v211_REAL_MORPHS/IronOath_Female_B_v211_REAL_MORPHS.fbx\n\nОЖИДАЕМЫЙ РЕЗУЛЬТАТ В UE5.8:\n- Skeletal Mesh: Female B\n- Vertices source topology: 38 012\n- Morph Targets: 87\n- Shape Keys с Basis: 88\n- 74 base body/face + 13 corrective\n\nIMPORT:\n1. Skeletal Mesh = ON\n2. Import Morph Targets = ON\n3. Import Animations = OFF\n4. Skeleton = выбрать существующий Female B skeleton; НЕ создавать второй skeleton.\n5. После импорта открыть Skeletal Mesh > Morph Target Preview и проверить количество = 87.\n6. Проверить Body_Fat, Hips_Fullness, Breast_Size, Face_Width, Nose_Projection и все 13 Corrective_* вручную.\n\nВАЖНО:\nv210 FBX перенесён в 99_SourceArchive и не является активным runtime character.\n''',encoding='utf-8')
    # Update README/current build and textual active refs (skip history/archive reports intentionally)
    cur=OUT_ROOT/'00_Project/CURRENT_BUILD_V211.json'; cur.write_text(json.dumps({'build':'v211','base':'v210','title':'FEMALE_B_REAL_MORPH_EXPORT','activeFemaleB':str(outfbx.relative_to(OUT_ROOT)),'vertices':38012,'realMorphTargets':87,'shapeKeysIncludingBasis':88,'status':report['status']},ensure_ascii=False,indent=2),encoding='utf-8')
    oldcur=OUT_ROOT/'00_Project/CURRENT_BUILD_V210.json'
    if oldcur.exists(): oldcur.rename(OUT_ROOT/'00_Project/History_PreV211_CURRENT_BUILD_V210.json')
    (OUT_ROOT/'README_FIRST_V211_RU.txt').write_text('''IRONOATH v211 — FEMALE B REAL MORPH EXPORT\n\nОснова: v210 Final Production Merge.\nАктивный Female B FBX теперь содержит 87 FBX BlendShape Morph Targets (74 базовых + 13 corrective).\nBasis не является отдельным FBX Morph Target, поэтому в Blender-терминах это 88 Shape Keys с Basis.\nСтарый v210 source перенесён в 01_Character/99_SourceArchive.\nДля Unreal обязательно включить Import Morph Targets и использовать существующий Female B skeleton.\nСм. 09_Documentation/Female_B_V211_UNREAL_IMPORT_RU.txt и 07_QA/CURRENT_FEMALE_B/FEMALE_B_V211_REAL_MORPH_EXPORT_QA.json.\n''',encoding='utf-8')
    # remove obsolete top-level v210 readme to avoid confusion
    oldread=OUT_ROOT/'README_FIRST_V210_RU.txt'
    if oldread.exists(): oldread.rename(OUT_ROOT/'00_Project/History_PreV210/README_FIRST_V210_RU.txt')
    # Generate file index/tree
    rows=[]
    for p in sorted(OUT_ROOT.rglob('*')):
        if p.is_file(): rows.append([str(p.relative_to(OUT_ROOT)).replace('\\','/'),p.stat().st_size])
    with open(OUT_ROOT/'00_Project/FILE_INDEX_V211.csv','w',newline='',encoding='utf-8') as f:
        wri=csv.writer(f); wri.writerow(['path','size_bytes']); wri.writerows(rows)
    tree='\n'.join(r[0] for r in rows); (OUT_ROOT/'00_Project/FOLDER_TREE_V211.txt').write_text(tree,encoding='utf-8')
    print(json.dumps({'out':str(OUT_ROOT),'fbx':str(outfbx),'size':outfbx.stat().st_size,'shapes':len(shapes),'channels':len(chans),'corr_fail':corr_fail,'sha':sha(outfbx)},indent=2))

if __name__=='__main__': main()
