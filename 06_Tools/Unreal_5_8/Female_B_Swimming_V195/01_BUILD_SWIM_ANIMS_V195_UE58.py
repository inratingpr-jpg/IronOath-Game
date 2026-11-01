# IronOath V195 - technical swimming scaffold for UE5.8
import unreal, math
MESH='/Game/IronOath/Characters/Female/SKM_IronOath_Female_B'
OUT='/Game/IronOath/Characters/Female/Animations/SwimmingV195'
FPS=30
PROFILES=[
 ('A_FemaleB_Swim_SurfaceIdle_V195',45,'surface_idle',True),
 ('A_FemaleB_Swim_SurfaceFwd_V195',36,'surface_fwd',True),('A_FemaleB_Swim_SurfaceBack_V195',36,'surface_back',True),
 ('A_FemaleB_Swim_SurfaceLeft_V195',36,'surface_left',True),('A_FemaleB_Swim_SurfaceRight_V195',36,'surface_right',True),
 ('A_FemaleB_Swim_UnderwaterIdle_V195',45,'under_idle',True),
 ('A_FemaleB_Swim_UnderwaterFwd_V195',36,'under_fwd',True),('A_FemaleB_Swim_UnderwaterBack_V195',36,'under_back',True),
 ('A_FemaleB_Swim_UnderwaterLeft_V195',36,'under_left',True),('A_FemaleB_Swim_UnderwaterRight_V195',36,'under_right',True),
 ('A_FemaleB_Swim_Ascend_V195',32,'ascend',True),('A_FemaleB_Swim_Descend_V195',32,'descend',True),
 ('A_FemaleB_Swim_DiveEnter_V195',28,'dive',False),('A_FemaleB_Swim_SurfaceExit_V195',24,'exit',False)]
BONES=['root','pelvis','spine_01','spine_02','spine_03','neck_01','head','clavicle_l','clavicle_r','upperarm_l','upperarm_r','lowerarm_l','lowerarm_r','hand_l','hand_r','thigh_l','thigh_r','calf_l','calf_r','foot_l','foot_r']
def qmul(a,b):
 ax,ay,az,aw=a; bx,by,bz,bw=b
 return (aw*bx+ax*bw+ay*bz-az*by,aw*by-ax*bz+ay*bw+az*bx,aw*bz+ax*by-ay*bx+az*bw,aw*bw-ax*bx-ay*by-az*bz)
def axisq(x=0,y=0,z=0):
 rx,ry,rz=[math.radians(v)*.5 for v in (x,y,z)]
 return qmul(qmul((0,0,math.sin(rz),math.cos(rz)),(0,math.sin(ry),0,math.cos(ry))),(math.sin(rx),0,0,math.cos(rx)))
def uq(q):
 l=math.sqrt(sum(v*v for v in q)); q=tuple(v/max(l,1e-8) for v in q); return unreal.Quat(*q)
def uv(v): return unreal.Vector(*v)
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
  tr=comp.get_ref_pose_transform(i); p=tr.translation; r=tr.rotation; s=tr.scale3d
  out[b]=((p.x,p.y,p.z),(r.x,r.y,r.z,r.w),(s.x,s.y,s.z))
 return out
def delta(kind,b,u):
 cyc=math.sin(u*math.tau); cyc2=math.sin(u*math.tau+math.pi); dp=(0,0,0); dr=(0,0,0)
 amp=1.0
 if 'idle' in kind: amp=.35
 if 'back' in kind: amp=.75
 if kind in ('ascend','descend'): amp=.8
 # torso stays nearly horizontal underwater; surface is more upright.
 underwater=kind.startswith('under') or kind in ('ascend','descend','dive')
 if b=='pelvis':
  dr=(0,-18 if underwater else -7,2*cyc*amp); dp=(0,0,2.5*cyc*amp)
 elif b.startswith('spine_'): dr=(2*cyc*amp,(-7 if underwater else -3),0)
 elif b=='neck_01': dr=(-2*cyc*amp,5 if underwater else 1,0)
 elif b=='head': dr=(-3*cyc*amp,7 if underwater else 2,0)
 elif b=='upperarm_l': dr=(34*cyc*amp,-18*amp,-48*cyc2*amp)
 elif b=='upperarm_r': dr=(-34*cyc*amp,-18*amp,48*cyc2*amp)
 elif b=='lowerarm_l': dr=(16*cyc2*amp,0,-28*cyc*amp)
 elif b=='lowerarm_r': dr=(-16*cyc2*amp,0,28*cyc*amp)
 elif b=='thigh_l': dr=(8*cyc2*amp,10*amp,-16*cyc*amp)
 elif b=='thigh_r': dr=(-8*cyc2*amp,10*amp,16*cyc*amp)
 elif b=='calf_l': dr=(0,0,22*cyc2*amp)
 elif b=='calf_r': dr=(0,0,-22*cyc2*amp)
 elif b=='foot_l': dr=(4*cyc*amp,0,0)
 elif b=='foot_r': dr=(-4*cyc*amp,0,0)
 if 'left' in kind:
  if b=='pelvis': dr=(dr[0],dr[1],dr[2]-8)
  if b.startswith('spine_'): dr=(dr[0],dr[1],dr[2]+5)
 if 'right' in kind:
  if b=='pelvis': dr=(dr[0],dr[1],dr[2]+8)
  if b.startswith('spine_'): dr=(dr[0],dr[1],dr[2]-5)
 if kind=='ascend' and b=='pelvis': dr=(dr[0],-30,dr[2])
 if kind=='descend' and b=='pelvis': dr=(dr[0],8,dr[2])
 if kind=='dive':
  t=max(0,min(1,u)); dive=math.sin(math.pi*t)
  if b=='pelvis': dr=(0,-42*dive,0); dp=(0,0,-8*dive)
  elif b.startswith('spine_'): dr=(0,-12*dive,0)
  elif b=='upperarm_l': dr=(10*dive,-5,-55*dive)
  elif b=='upperarm_r': dr=(-10*dive,-5,55*dive)
 if kind=='exit':
  t=max(0,min(1,u)); rise=math.sin(math.pi*t)
  if b=='pelvis': dp=(0,0,8*rise); dr=(0,12*rise,0)
 return dp,dr
def build(mesh,name,frames,kind,loop):
 path=OUT+'/'+name
 if unreal.EditorAssetLibrary.does_asset_exist(path): unreal.EditorAssetLibrary.delete_asset(path)
 fac=unreal.AnimSequenceFactory(); fac.set_editor_property('target_skeleton',mesh.get_editor_property('skeleton')); fac.set_editor_property('preview_skeletal_mesh',mesh)
 seq=unreal.AssetToolsHelpers.get_asset_tools().create_asset(name,OUT,unreal.AnimSequence,fac)
 if not seq: raise RuntimeError('Cannot create '+path)
 seq.set_editor_property('loop',bool(loop)); seq.set_editor_property('enable_root_motion',False)
 ref=ref_pose(mesh); ctrl=seq.controller; ctrl.open_bracket('IronOath V195 swimming scaffold')
 try:
  try: ctrl.set_frame_rate(unreal.FrameRate(FPS,1),False)
  except Exception: ctrl.set_frame_rate(unreal.FrameRate(numerator=FPS,denominator=1),False)
  try: ctrl.set_number_of_frames(unreal.FrameNumber(frames),False)
  except Exception: ctrl.set_number_of_frames(frames,False)
  for b in BONES:
   if b not in ref: continue
   bp,br,bs=ref[b]; poss=[]; rots=[]; scls=[]
   for i in range(frames+1):
    u=i/float(frames); dp,dr=delta(kind,b,u)
    poss.append(uv((bp[0]+dp[0],bp[1]+dp[1],bp[2]+dp[2]))); rots.append(uq(qmul(br,axisq(*dr)))); scls.append(uv(bs))
   try: ctrl.add_bone_track(b,False)
   except Exception: pass
   ctrl.set_bone_track_keys(b,poss,rots,scls,False)
 finally: ctrl.close_bracket()
 unreal.EditorAssetLibrary.save_loaded_asset(seq); unreal.log('[IronOath V195 BUILD] '+path)
def main():
 mesh=unreal.load_asset(MESH)
 if not mesh: raise RuntimeError('Female B missing')
 unreal.EditorAssetLibrary.make_directory(OUT)
 for p in PROFILES: build(mesh,*p)
 unreal.EditorAssetLibrary.save_directory(OUT,only_if_is_dirty=False,recursive=True)
 unreal.log('[IronOath V195 BUILD] DONE: 14 technical swimming sequences. Next: 02_CREATE_SWIM_BLENDSPACES_V195_UE58.py')
main()
