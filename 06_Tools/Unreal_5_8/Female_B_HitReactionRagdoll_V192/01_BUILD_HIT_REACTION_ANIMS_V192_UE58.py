# IronOath V192 - procedural reaction/death scaffold UAnimSequence builder (UE5.8)
import unreal, math
MESH_PATH='/Game/IronOath/Characters/Female/SKM_IronOath_Female_B'
OUT='/Game/IronOath/Characters/Female/Animations/HitReactionsV192'
FPS=30
PROFILES=[
 ('A_FemaleB_HitReact_Front_Light_V192',20,'front',0.45,'hit'),('A_FemaleB_HitReact_Back_Light_V192',20,'back',0.45,'hit'),('A_FemaleB_HitReact_Left_Light_V192',20,'left',0.45,'hit'),('A_FemaleB_HitReact_Right_Light_V192',20,'right',0.45,'hit'),
 ('A_FemaleB_HitReact_Front_Heavy_V192',28,'front',0.85,'hit'),('A_FemaleB_HitReact_Back_Heavy_V192',28,'back',0.85,'hit'),('A_FemaleB_HitReact_Left_Heavy_V192',28,'left',0.85,'hit'),('A_FemaleB_HitReact_Right_Heavy_V192',28,'right',0.85,'hit'),
 ('A_FemaleB_GuardBreak_V192',34,'front',1.0,'guard'),('A_FemaleB_PoiseBreak_V192',36,'back',1.0,'poise'),('A_FemaleB_ParriedStagger_V192',28,'front',0.8,'parry'),
 ('A_FemaleB_Death_Front_V192',42,'front',1.25,'death'),('A_FemaleB_Death_Back_V192',42,'back',1.25,'death'),('A_FemaleB_Death_Left_V192',42,'left',1.25,'death'),('A_FemaleB_Death_Right_V192',42,'right',1.25,'death')]
BONES=['root','pelvis','spine_01','spine_02','spine_03','neck_01','head','clavicle_l','clavicle_r','upperarm_l','upperarm_r','lowerarm_l','lowerarm_r']
def qmul(a,b):
 ax,ay,az,aw=a; bx,by,bz,bw=b
 return (aw*bx+ax*bw+ay*bz-az*by,aw*by-ax*bz+ay*bw+az*bx,aw*bz+ax*by-ay*bx+az*bw,aw*bw-ax*bx-ay*by-az*bz)
def axisq(x=0,y=0,z=0):
 rx,ry,rz=[math.radians(v)*.5 for v in (x,y,z)]
 return qmul(qmul((0,0,math.sin(rz),math.cos(rz)),(0,math.sin(ry),0,math.cos(ry))),(math.sin(rx),0,0,math.cos(rx)))
def uq(q):
 l=math.sqrt(sum(v*v for v in q)); q=tuple(v/max(l,1e-8) for v in q); return unreal.Quat(*q)
def uv(v): return unreal.Vector(*v)
def smooth(t): t=max(0.,min(1.,t)); return t*t*(3.-2.*t)
def ref_pose(mesh):
 comp=unreal.SkeletalMeshComponent()
 try: comp.set_skinned_asset_and_update(mesh,True)
 except Exception:
  try: comp.set_skeletal_mesh(mesh)
  except Exception: comp.set_editor_property('skeletal_mesh',mesh)
 out={}
 for b in BONES:
  i=comp.get_bone_index(b)
  if i<0: continue
  t=comp.get_ref_pose_transform(i); p=t.translation;r=t.rotation;s=t.scale3d
  out[b]=((p.x,p.y,p.z),(r.x,r.y,r.z,r.w),(s.x,s.y,s.z))
 return out
def delta(direction,strength,kind,bone,u):
 # impact peaks around 0.34, recovery follows. Death intentionally does not fully recover before ragdoll.
 peak=smooth(min(1.,u/.34)); rec=0.0 if kind=='death' else smooth(max(0.,(u-.42)/.58)); a=peak*(1.-rec)*strength
 sign={'left':-1.,'right':1.}.get(direction,0.)
 fb={'front':-1.,'back':1.}.get(direction,0.)
 if direction in ('left','right'): yaw=sign*22*a; roll=sign*18*a; pitch=0
 else: yaw=0; roll=0; pitch=fb*24*a
 if kind=='guard': pitch=-28*a; roll=8*a
 if kind=='poise': pitch=30*a; roll=-10*a
 if kind=='parry': yaw=28*a; pitch=10*a
 if kind=='death': pitch*=1.35; yaw*=1.35; roll*=1.35
 pos=(0,0,0); rot=(0,0,0)
 if bone=='pelvis': rot=(roll*.25,yaw*.35,pitch*.18); pos=(fb*2*a,sign*2*a,-(4 if kind=='death' else 1.5)*a)
 elif bone=='spine_01': rot=(roll*.30,yaw*.35,pitch*.35)
 elif bone=='spine_02': rot=(roll*.45,yaw*.50,pitch*.55)
 elif bone=='spine_03': rot=(roll*.55,yaw*.65,pitch*.75)
 elif bone=='neck_01': rot=(roll*.18,-yaw*.18,-pitch*.15)
 elif bone=='head': rot=(roll*.25,-yaw*.22,-pitch*.18)
 elif bone=='upperarm_l': rot=(-8*a,6*a,-10*a)
 elif bone=='upperarm_r': rot=(8*a,-6*a,10*a)
 return pos,rot
def build(mesh,name,frames,direction,strength,kind):
 path=OUT+'/'+name
 if unreal.EditorAssetLibrary.does_asset_exist(path): unreal.EditorAssetLibrary.delete_asset(path)
 fac=unreal.AnimSequenceFactory(); fac.set_editor_property('target_skeleton',mesh.get_editor_property('skeleton')); fac.set_editor_property('preview_skeletal_mesh',mesh)
 seq=unreal.AssetToolsHelpers.get_asset_tools().create_asset(name,OUT,unreal.AnimSequence,fac)
 if not seq: raise RuntimeError('Cannot create '+path)
 seq.set_editor_property('loop',False); seq.set_editor_property('enable_root_motion',False)
 ref=ref_pose(mesh); ctrl=seq.controller; ctrl.open_bracket('IronOath V192 reaction scaffold')
 try:
  try: ctrl.set_frame_rate(unreal.FrameRate(FPS,1),False)
  except Exception: ctrl.set_frame_rate(unreal.FrameRate(numerator=FPS,denominator=1),False)
  try: ctrl.set_number_of_frames(unreal.FrameNumber(frames),False)
  except Exception: ctrl.set_number_of_frames(frames,False)
  for bone in BONES:
   if bone not in ref: continue
   bp,br,bs=ref[bone]; poss=[]; rots=[]; scls=[]
   for i in range(frames+1):
    u=i/float(frames); dp,dr=delta(direction,strength,kind,bone,u)
    poss.append(uv((bp[0]+dp[0],bp[1]+dp[1],bp[2]+dp[2]))); rots.append(uq(qmul(br,axisq(*dr)))); scls.append(uv(bs))
   try: ctrl.add_bone_track(bone,False)
   except Exception: pass
   ctrl.set_bone_track_keys(bone,poss,rots,scls,False)
 finally: ctrl.close_bracket()
 unreal.EditorAssetLibrary.save_loaded_asset(seq); unreal.log('[IronOath V192 BUILD] '+path)
def main():
 mesh=unreal.load_asset(MESH_PATH)
 if not mesh: raise RuntimeError('Female B missing')
 unreal.EditorAssetLibrary.make_directory(OUT)
 for p in PROFILES: build(mesh,*p)
 unreal.EditorAssetLibrary.save_directory(OUT,only_if_is_dirty=False,recursive=True)
 unreal.log('[IronOath V192 BUILD] DONE: 15 scaffold sequences. Next: 02_CREATE_HIT_REACTION_MONTAGES...')
main()
