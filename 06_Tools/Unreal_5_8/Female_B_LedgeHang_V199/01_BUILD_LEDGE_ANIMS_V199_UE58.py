# IronOath V199 ledge scaffold sequences for UE5.8
import unreal, math
MESH='/Game/IronOath/Characters/Female/SKM_IronOath_Female_B'; OUT='/Game/IronOath/Characters/Female/Animations/LedgeV199'; FPS=30
PROFILES=[('A_FemaleB_Ledge_Grab_V199',10,'grab',False),('A_FemaleB_Ledge_HangIdle_V199',30,'hang',True),('A_FemaleB_Ledge_ShimmyL_V199',24,'left',True),('A_FemaleB_Ledge_ShimmyR_V199',24,'right',True),('A_FemaleB_Ledge_ClimbUp_V199',28,'climb',False),('A_FemaleB_Ledge_Drop_V199',12,'drop',False)]
BONES=['root','pelvis','spine_01','spine_02','spine_03','neck_01','head','clavicle_l','clavicle_r','upperarm_l','upperarm_r','lowerarm_l','lowerarm_r','hand_l','hand_r','thigh_l','thigh_r','calf_l','calf_r','foot_l','foot_r']
def qmul(a,b):
 ax,ay,az,aw=a; bx,by,bz,bw=b; return (aw*bx+ax*bw+ay*bz-az*by,aw*by-ax*bz+ay*bw+az*bx,aw*bz+ax*by-ay*bx+az*bw,aw*bw-ax*bx-ay*by-az*bz)
def axisq(x=0,y=0,z=0):
 rx,ry,rz=[math.radians(v)*.5 for v in (x,y,z)]; return qmul(qmul((0,0,math.sin(rz),math.cos(rz)),(0,math.sin(ry),0,math.cos(ry))),(math.sin(rx),0,0,math.cos(rx)))
def uq(q):
 l=math.sqrt(sum(v*v for v in q)); q=tuple(v/max(l,1e-8) for v in q); return unreal.Quat(*q)
def uv(v): return unreal.Vector(*v)
def ref_pose(mesh):
 c=unreal.SkeletalMeshComponent()
 try:c.set_skinned_asset_and_update(mesh,True)
 except Exception:c.set_editor_property('skeletal_mesh',mesh)
 o={}
 for b in BONES:
  i=c.get_bone_index(b)
  if i<0:continue
  t=c.get_ref_pose_transform(i); p=t.translation;r=t.rotation;s=t.scale3d;o[b]=((p.x,p.y,p.z),(r.x,r.y,r.z,r.w),(s.x,s.y,s.z))
 return o
def delta(kind,b,u):
 cyc=math.sin(2*math.pi*u); s=math.sin(math.pi*u); dp=(0,0,0);dr=(0,0,0)
 # Raised arms / bent legs are deliberate scaffold only. Ledge IK owns final contacts.
 if b=='pelvis': dp=(0,0,-7*s)
 if b.startswith('spine_'): dr=(0,-8*s,0)
 if b=='upperarm_l': dr=(28,-70,-36 + (10*cyc if kind in ('left','right') else 0))
 if b=='upperarm_r': dr=(-28,-70,36 + (10*cyc if kind in ('left','right') else 0))
 if b=='lowerarm_l': dr=(14,0,-64)
 if b=='lowerarm_r': dr=(-14,0,64)
 if b=='thigh_l': dr=(0,26,-12 + (18*cyc if kind=='left' else -18*cyc if kind=='right' else 0))
 if b=='thigh_r': dr=(0,26,12 + (-18*cyc if kind=='left' else 18*cyc if kind=='right' else 0))
 if b=='calf_l': dr=(0,0,36)
 if b=='calf_r': dr=(0,0,-36)
 if kind=='grab' and b=='pelvis': dp=(4*s,0,-8*s)
 if kind=='climb':
  if b=='pelvis': dp=(10*s,0,22*s);dr=(0,-18*s,0)
  elif b.startswith('spine_'):dr=(0,-18*s,0)
  elif b=='thigh_l':dr=(0,52*s,-18*s)
  elif b=='thigh_r':dr=(0,45*s,18*s)
 if kind=='drop' and b=='pelvis': dp=(-2*s,0,-18*s)
 return dp,dr
def build(mesh,name,frames,kind,loop):
 path=OUT+'/'+name
 if unreal.EditorAssetLibrary.does_asset_exist(path):unreal.EditorAssetLibrary.delete_asset(path)
 f=unreal.AnimSequenceFactory();f.set_editor_property('target_skeleton',mesh.get_editor_property('skeleton'));f.set_editor_property('preview_skeletal_mesh',mesh)
 seq=unreal.AssetToolsHelpers.get_asset_tools().create_asset(name,OUT,unreal.AnimSequence,f)
 if not seq:raise RuntimeError('Cannot create '+path)
 seq.set_editor_property('loop',loop);seq.set_editor_property('enable_root_motion',False);ref=ref_pose(mesh);c=seq.controller;c.open_bracket('IronOath V199 ledge scaffold')
 try:
  try:c.set_frame_rate(unreal.FrameRate(FPS,1),False)
  except Exception:c.set_frame_rate(unreal.FrameRate(numerator=FPS,denominator=1),False)
  try:c.set_number_of_frames(unreal.FrameNumber(frames),False)
  except Exception:c.set_number_of_frames(frames,False)
  for b in BONES:
   if b not in ref:continue
   bp,br,bs=ref[b];ps=[];rs=[];ss=[]
   for i in range(frames+1):
    u=i/float(frames);dp,dr=delta(kind,b,u);ps.append(uv((bp[0]+dp[0],bp[1]+dp[1],bp[2]+dp[2])));rs.append(uq(qmul(br,axisq(*dr))));ss.append(uv(bs))
   try:c.add_bone_track(b,False)
   except Exception:pass
   c.set_bone_track_keys(b,ps,rs,ss,False)
 finally:c.close_bracket()
 unreal.EditorAssetLibrary.save_loaded_asset(seq);unreal.log('[IronOath V199 BUILD] '+path)
def main():
 m=unreal.load_asset(MESH)
 if not m:raise RuntimeError('Female B missing')
 unreal.EditorAssetLibrary.make_directory(OUT)
 for p in PROFILES:build(m,*p)
 unreal.EditorAssetLibrary.save_directory(OUT,only_if_is_dirty=False,recursive=True);unreal.log('[IronOath V199 BUILD] DONE: 6 technical ledge sequences. Replace with production root-motion later.')
main()
