# IronOath V196 ladder animation scaffold for UE5.8
import unreal, math
MESH='/Game/IronOath/Characters/Female/SKM_IronOath_Female_B'
OUT='/Game/IronOath/Characters/Female/Animations/ClimbingV196'
FPS=30
PROFILES=[
 ('A_FemaleB_Ladder_Idle_V196',30,'idle',True),('A_FemaleB_Ladder_ClimbUp_V196',30,'up',True),('A_FemaleB_Ladder_ClimbDown_V196',30,'down',True),
 ('A_FemaleB_Ladder_EnterBottom_V196',24,'enter_bottom',False),('A_FemaleB_Ladder_ExitBottom_V196',24,'exit_bottom',False),
 ('A_FemaleB_Ladder_EnterTop_V196',32,'enter_top',False),('A_FemaleB_Ladder_ExitTop_V196',32,'exit_top',False)]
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
 if kind in ('up','down'):
  sign=1 if kind=='up' else -1
  if b=='pelvis': dp=(0,0,2*cyc); dr=(0,-4,2*cyc)
  elif b=='spine_01': dr=(0,-6,0)
  elif b=='spine_02': dr=(0,-5,0)
  elif b=='spine_03': dr=(0,-4,0)
  elif b=='upperarm_l': dr=(28*cyc*sign,-30,-18*cyc2)
  elif b=='upperarm_r': dr=(-28*cyc*sign,-30,18*cyc2)
  elif b=='lowerarm_l': dr=(16*cyc2*sign,0,-42*cyc)
  elif b=='lowerarm_r': dr=(-16*cyc2*sign,0,42*cyc)
  elif b=='thigh_l': dr=(4*cyc2,12,-25*cyc*sign)
  elif b=='thigh_r': dr=(-4*cyc2,12,25*cyc*sign)
  elif b=='calf_l': dr=(0,0,28*cyc2)
  elif b=='calf_r': dr=(0,0,-28*cyc2)
 elif kind=='idle':
  if b=='pelvis': dr=(0,-4,1.5*cyc); dp=(0,0,1.0*cyc)
  elif b.startswith('spine_'): dr=(1.2*cyc,-3,0)
  elif b=='upperarm_l': dr=(8,-24,-16)
  elif b=='upperarm_r': dr=(-8,-24,16)
  elif b=='lowerarm_l': dr=(6,0,-26)
  elif b=='lowerarm_r': dr=(-6,0,26)
 else:
  t=max(0,min(1,u)); s=math.sin(math.pi*t)
  top='top' in kind; entering=kind.startswith('enter')
  if b=='pelvis':
   dr=(0,(-18 if top else -8)*s,0); dp=(((-8 if entering else 10)*s),0,(16 if top else 4)*s)
  elif b.startswith('spine_'): dr=(0,(-8 if top else -4)*s,0)
  elif b=='upperarm_l': dr=(22*s,-25*s,-30*s)
  elif b=='upperarm_r': dr=(-22*s,-25*s,30*s)
  elif b=='thigh_l': dr=(0,12*s,-20*s)
  elif b=='thigh_r': dr=(0,12*s,20*s)
 return dp,dr
def build(mesh,name,frames,kind,loop):
 path=OUT+'/'+name
 if unreal.EditorAssetLibrary.does_asset_exist(path): unreal.EditorAssetLibrary.delete_asset(path)
 fac=unreal.AnimSequenceFactory(); fac.set_editor_property('target_skeleton',mesh.get_editor_property('skeleton')); fac.set_editor_property('preview_skeletal_mesh',mesh)
 seq=unreal.AssetToolsHelpers.get_asset_tools().create_asset(name,OUT,unreal.AnimSequence,fac)
 if not seq: raise RuntimeError('Cannot create '+path)
 seq.set_editor_property('loop',bool(loop)); seq.set_editor_property('enable_root_motion',False)
 ref=ref_pose(mesh); ctrl=seq.controller; ctrl.open_bracket('IronOath V196 ladder scaffold')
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
 unreal.EditorAssetLibrary.save_loaded_asset(seq); unreal.log('[IronOath V196 BUILD] '+path)
def main():
 mesh=unreal.load_asset(MESH)
 if not mesh: raise RuntimeError('Female B missing')
 unreal.EditorAssetLibrary.make_directory(OUT)
 for p in PROFILES: build(mesh,*p)
 unreal.EditorAssetLibrary.save_directory(OUT,only_if_is_dirty=False,recursive=True)
 unreal.log('[IronOath V196 BUILD] DONE: 7 technical ladder sequences.')
main()
