# IronOath V197 traversal scaffold sequences for UE5.8
import unreal, math
MESH='/Game/IronOath/Characters/Female/SKM_IronOath_Female_B'
OUT='/Game/IronOath/Characters/Female/Animations/TraversalV197'
FPS=30
PROFILES=[
 ('A_FemaleB_Traversal_LowVault_V197',18,'low_vault'),
 ('A_FemaleB_Traversal_HighVault_V197',24,'high_vault'),
 ('A_FemaleB_Traversal_MantleLow_V197',28,'mantle_low'),
 ('A_FemaleB_Traversal_MantleHigh_V197',34,'mantle_high'),
 ('A_FemaleB_Traversal_ClimbOver_V197',38,'climb_over')]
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
 s=math.sin(math.pi*u); cyc=math.sin(u*math.pi*2); dp=(0,0,0); dr=(0,0,0)
 height={'low_vault':10,'high_vault':18,'mantle_low':24,'mantle_high':36,'climb_over':42}[kind]
 if b=='pelvis': dp=(4*s,0,height*s); dr=(0,-(10 if 'vault' in kind else 18)*s,0)
 elif b=='spine_01': dr=(0,-10*s,0)
 elif b=='spine_02': dr=(0,-8*s,0)
 elif b=='spine_03': dr=(0,-6*s,0)
 elif b=='upperarm_l': dr=(20*s,-36*s,-26*s + 8*cyc)
 elif b=='upperarm_r': dr=(-20*s,-36*s,26*s - 8*cyc)
 elif b=='lowerarm_l': dr=(15*s,0,-42*s)
 elif b=='lowerarm_r': dr=(-15*s,0,42*s)
 elif b=='thigh_l': dr=(0,16*s,-32*s + 10*cyc)
 elif b=='thigh_r': dr=(0,16*s,32*s - 10*cyc)
 elif b=='calf_l': dr=(0,0,42*s)
 elif b=='calf_r': dr=(0,0,-42*s)
 elif b=='foot_l': dr=(0,8*s,-10*s)
 elif b=='foot_r': dr=(0,8*s,10*s)
 return dp,dr
def build(mesh,name,frames,kind):
 path=OUT+'/'+name
 if unreal.EditorAssetLibrary.does_asset_exist(path): unreal.EditorAssetLibrary.delete_asset(path)
 fac=unreal.AnimSequenceFactory(); fac.set_editor_property('target_skeleton',mesh.get_editor_property('skeleton')); fac.set_editor_property('preview_skeletal_mesh',mesh)
 seq=unreal.AssetToolsHelpers.get_asset_tools().create_asset(name,OUT,unreal.AnimSequence,fac)
 if not seq: raise RuntimeError('Cannot create '+path)
 seq.set_editor_property('loop',False); seq.set_editor_property('enable_root_motion',False)
 ref=ref_pose(mesh); ctrl=seq.controller; ctrl.open_bracket('IronOath V197 traversal scaffold')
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
 unreal.EditorAssetLibrary.save_loaded_asset(seq); unreal.log('[IronOath V197 BUILD] '+path)
def main():
 mesh=unreal.load_asset(MESH)
 if not mesh: raise RuntimeError('Female B missing')
 unreal.EditorAssetLibrary.make_directory(OUT)
 for p in PROFILES: build(mesh,*p)
 unreal.EditorAssetLibrary.save_directory(OUT,only_if_is_dirty=False,recursive=True)
 unreal.log('[IronOath V197 BUILD] DONE: 5 technical traversal sequences. Replace with production root-motion later.')
main()
