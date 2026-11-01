# IronOath V200 corner/ledge-transfer scaffold sequences for UE5.8
import unreal, math
MESH='/Game/IronOath/Characters/Female/SKM_IronOath_Female_B'; OUT='/Game/IronOath/Characters/Female/Animations/LedgeTransferV200'; FPS=30
PROFILES=[
 ('A_FemaleB_Ledge_CornerInnerL_V200',18,'corner_il'),('A_FemaleB_Ledge_CornerInnerR_V200',18,'corner_ir'),
 ('A_FemaleB_Ledge_CornerOuterL_V200',18,'corner_ol'),('A_FemaleB_Ledge_CornerOuterR_V200',18,'corner_or'),
 ('A_FemaleB_Ledge_TransferL_V200',24,'transfer_l'),('A_FemaleB_Ledge_TransferR_V200',24,'transfer_r'),
 ('A_FemaleB_Ledge_TransferUp_V200',26,'transfer_u'),('A_FemaleB_Ledge_TransferDown_V200',22,'transfer_d'),
 ('A_FemaleB_Ledge_TransferCatch_V200',12,'catch')]
BONES=['root','pelvis','spine_01','spine_02','spine_03','neck_01','head','clavicle_l','clavicle_r','upperarm_l','upperarm_r','lowerarm_l','lowerarm_r','hand_l','hand_r','thigh_l','thigh_r','calf_l','calf_r','foot_l','foot_r']
def qmul(a,b):
 ax,ay,az,aw=a;bx,by,bz,bw=b;return (aw*bx+ax*bw+ay*bz-az*by,aw*by-ax*bz+ay*bw+az*bx,aw*bz+ax*by-ay*bx+az*bw,aw*bw-ax*bx-ay*by-az*bz)
def axisq(x=0,y=0,z=0):
 rx,ry,rz=[math.radians(v)*.5 for v in (x,y,z)];return qmul(qmul((0,0,math.sin(rz),math.cos(rz)),(0,math.sin(ry),0,math.cos(ry))),(math.sin(rx),0,0,math.cos(rx)))
def uq(q):
 l=math.sqrt(sum(v*v for v in q));q=tuple(v/max(l,1e-8) for v in q);return unreal.Quat(*q)
def uv(v):return unreal.Vector(*v)
def ref_pose(mesh):
 c=unreal.SkeletalMeshComponent()
 try:c.set_skinned_asset_and_update(mesh,True)
 except Exception:c.set_editor_property('skeletal_mesh',mesh)
 o={}
 for b in BONES:
  i=c.get_bone_index(b)
  if i<0:continue
  t=c.get_ref_pose_transform(i);p=t.translation;r=t.rotation;s=t.scale3d;o[b]=((p.x,p.y,p.z),(r.x,r.y,r.z,r.w),(s.x,s.y,s.z))
 return o
def delta(kind,b,u):
 s=math.sin(math.pi*u);cyc=math.sin(2*math.pi*u);dp=(0,0,0);dr=(0,0,0)
 # technical scaffold only; runtime/Motion Warping owns displacement.
 side=-1 if kind.endswith('l') else 1 if kind.endswith('r') else 0
 if b=='pelvis':
  if kind.startswith('corner_'):dr=(0,0,side*38*s);dp=(0,side*5*s,0)
  elif kind.startswith('transfer_'):dp=(0,side*10*s,(14*s if kind=='transfer_u' else -8*s if kind=='transfer_d' else 6*s));dr=(0,-10*s,side*8*s)
  elif kind=='catch':dp=(0,0,-5*s)
 if b.startswith('spine_'):dr=(0,-8*s,side*10*s)
 if b=='upperarm_l':dr=(25,-68,-38+side*8*cyc)
 if b=='upperarm_r':dr=(-25,-68,38+side*8*cyc)
 if b=='lowerarm_l':dr=(14,0,-62)
 if b=='lowerarm_r':dr=(-14,0,62)
 if b=='thigh_l':dr=(0,28,-14+side*16*cyc)
 if b=='thigh_r':dr=(0,28,14-side*16*cyc)
 if b=='calf_l':dr=(0,0,34)
 if b=='calf_r':dr=(0,0,-34)
 return dp,dr
def build(mesh,name,frames,kind):
 path=OUT+'/'+name
 if unreal.EditorAssetLibrary.does_asset_exist(path):unreal.EditorAssetLibrary.delete_asset(path)
 f=unreal.AnimSequenceFactory();f.set_editor_property('target_skeleton',mesh.get_editor_property('skeleton'));f.set_editor_property('preview_skeletal_mesh',mesh)
 seq=unreal.AssetToolsHelpers.get_asset_tools().create_asset(name,OUT,unreal.AnimSequence,f)
 if not seq:raise RuntimeError('Cannot create '+path)
 seq.set_editor_property('loop',False);seq.set_editor_property('enable_root_motion',False);ref=ref_pose(mesh);c=seq.controller;c.open_bracket('IronOath V200 ledge-transfer scaffold')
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
 unreal.EditorAssetLibrary.save_loaded_asset(seq);unreal.log('[IronOath V200 BUILD] '+path)
def main():
 m=unreal.load_asset(MESH)
 if not m:raise RuntimeError('Female B missing')
 unreal.EditorAssetLibrary.make_directory(OUT)
 for p in PROFILES:build(m,*p)
 unreal.EditorAssetLibrary.save_directory(OUT,only_if_is_dirty=False,recursive=True);unreal.log('[IronOath V200 BUILD] DONE: 9 scaffold sequences. Replace with production root-motion later.')
main()
