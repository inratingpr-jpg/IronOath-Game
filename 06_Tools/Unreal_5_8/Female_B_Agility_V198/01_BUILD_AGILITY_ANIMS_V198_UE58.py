# IronOath V198 agility scaffold sequences for UE5.8
import unreal, math
MESH='/Game/IronOath/Characters/Female/SKM_IronOath_Female_B'
OUT='/Game/IronOath/Characters/Female/Animations/AgilityV198'
FPS=30
PROFILES=[
 ('A_FemaleB_Agility_SprintVault_V198',16,'sprint_vault'),
 ('A_FemaleB_Agility_Slide_V198',27,'slide'),
 ('A_FemaleB_Agility_DiveRoll_V198',24,'dive_roll')]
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
 s=math.sin(math.pi*u); cyc=math.sin(2*math.pi*u); dp=(0,0,0); dr=(0,0,0)
 if kind=='sprint_vault':
  if b=='pelvis': dp=(8*s,0,18*s); dr=(0,-18*s,0)
  elif b.startswith('spine_'): dr=(0,-12*s,0)
  elif b=='upperarm_l': dr=(26*s,-42*s,-38*s+10*cyc)
  elif b=='upperarm_r': dr=(-26*s,-42*s,38*s-10*cyc)
  elif b=='lowerarm_l': dr=(18*s,0,-48*s)
  elif b=='lowerarm_r': dr=(-18*s,0,48*s)
  elif b=='thigh_l': dr=(0,28*s,-46*s+16*cyc)
  elif b=='thigh_r': dr=(0,28*s,46*s-16*cyc)
  elif b=='calf_l': dr=(0,0,58*s)
  elif b=='calf_r': dr=(0,0,-58*s)
 elif kind=='slide':
  crouch=math.sin(math.pi*min(1,u*1.5)) if u<0.66 else math.sin(math.pi*min(1,(1-u)*2.9))
  if b=='pelvis': dp=(0,0,-34*s); dr=(0,-12*s,0)
  elif b=='spine_01': dr=(0,-18*s,0)
  elif b=='spine_02': dr=(0,-14*s,0)
  elif b=='upperarm_l': dr=(8*s,-18*s,-22*s)
  elif b=='upperarm_r': dr=(-8*s,-18*s,22*s)
  elif b=='thigh_l': dr=(0,42*s,-18*s)
  elif b=='thigh_r': dr=(0,24*s,24*s)
  elif b=='calf_l': dr=(0,0,64*s)
  elif b=='calf_r': dr=(0,0,-48*s)
 elif kind=='dive_roll':
  roll=360.0*u
  if b=='pelvis': dp=(4*s,0,-12*s); dr=(0,-roll,0)
  elif b=='spine_01': dr=(0,-35*s,0)
  elif b=='spine_02': dr=(0,-24*s,0)
  elif b=='upperarm_l': dr=(30*s,-28*s,-35*s)
  elif b=='upperarm_r': dr=(-30*s,-28*s,35*s)
  elif b=='lowerarm_l': dr=(12*s,0,-55*s)
  elif b=='lowerarm_r': dr=(-12*s,0,55*s)
  elif b=='thigh_l': dr=(0,55*s,-26*s)
  elif b=='thigh_r': dr=(0,55*s,26*s)
  elif b=='calf_l': dr=(0,0,72*s)
  elif b=='calf_r': dr=(0,0,-72*s)
 return dp,dr
def build(mesh,name,frames,kind):
 path=OUT+'/'+name
 if unreal.EditorAssetLibrary.does_asset_exist(path): unreal.EditorAssetLibrary.delete_asset(path)
 fac=unreal.AnimSequenceFactory(); fac.set_editor_property('target_skeleton',mesh.get_editor_property('skeleton')); fac.set_editor_property('preview_skeletal_mesh',mesh)
 seq=unreal.AssetToolsHelpers.get_asset_tools().create_asset(name,OUT,unreal.AnimSequence,fac)
 if not seq: raise RuntimeError('Cannot create '+path)
 seq.set_editor_property('loop',False); seq.set_editor_property('enable_root_motion',False)
 ref=ref_pose(mesh); ctrl=seq.controller; ctrl.open_bracket('IronOath V198 agility scaffold')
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
 unreal.EditorAssetLibrary.save_loaded_asset(seq); unreal.log('[IronOath V198 BUILD] '+path)
def main():
 mesh=unreal.load_asset(MESH)
 if not mesh: raise RuntimeError('Female B missing')
 unreal.EditorAssetLibrary.make_directory(OUT)
 for p in PROFILES: build(mesh,*p)
 unreal.EditorAssetLibrary.save_directory(OUT,only_if_is_dirty=False,recursive=True)
 unreal.log('[IronOath V198 BUILD] DONE: 3 technical agility sequences. Replace with production root-motion later.')
main()
