# IronOath V194 - hard landing + forward roll technical scaffold
# Replace with polished Blender/mocap later; runtime thresholds do not depend on these exact clips.
import unreal, math
MESH='/Game/IronOath/Characters/Female/SKM_IronOath_Female_B'
OUT='/Game/IronOath/Characters/Female/Animations/FallImpactV194'
FPS=30
PROFILES=[('A_FemaleB_LandingHard_V194',22,'hard'),('A_FemaleB_LandingRoll_Fwd_V194',34,'roll')]
BONES=['root','pelvis','spine_01','spine_02','spine_03','neck_01','head','clavicle_l','clavicle_r','upperarm_l','upperarm_r','lowerarm_l','lowerarm_r','thigh_l','thigh_r','calf_l','calf_r','foot_l','foot_r']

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
  tr=comp.get_ref_pose_transform(i); p=tr.translation; r=tr.rotation; s=tr.scale3d
  out[b]=((p.x,p.y,p.z),(r.x,r.y,r.z,r.w),(s.x,s.y,s.z))
 return out

def delta(kind,b,u):
 dp=(0,0,0); dr=(0,0,0)
 if kind=='hard':
  impact=math.sin(min(1.,u*1.7)*math.pi)
  recover=smooth(u)
  crouch=max(0.,impact)*(1.-0.35*recover)
  if b=='pelvis': dp=(-3*crouch,0,-18*crouch); dr=(0,0,8*crouch)
  elif b.startswith('spine_'): dr=(0,0,-7*crouch)
  elif b=='thigh_l': dr=(0,0,-24*crouch)
  elif b=='thigh_r': dr=(0,0,24*crouch)
  elif b=='calf_l': dr=(0,0,34*crouch)
  elif b=='calf_r': dr=(0,0,-34*crouch)
  elif b=='upperarm_l': dr=(-18*crouch,0,-18*crouch)
  elif b=='upperarm_r': dr=(18*crouch,0,18*crouch)
 else:
  # In-place technical forward roll: body rotates through a tuck and returns to reference.
  phase=math.sin(math.pi*u)
  spin=360.0*smooth(u)
  if b=='pelvis': dp=(10*phase,0,-26*phase); dr=(0,0,spin)
  elif b=='spine_01': dr=(0,0,-34*phase)
  elif b=='spine_02': dr=(0,0,-26*phase)
  elif b=='spine_03': dr=(0,0,-20*phase)
  elif b=='head': dr=(0,0,26*phase)
  elif b=='thigh_l': dr=(0,0,-55*phase)
  elif b=='thigh_r': dr=(0,0,55*phase)
  elif b=='calf_l': dr=(0,0,80*phase)
  elif b=='calf_r': dr=(0,0,-80*phase)
  elif b=='upperarm_l': dr=(-30*phase,0,-35*phase)
  elif b=='upperarm_r': dr=(30*phase,0,35*phase)
 return dp,dr

def build(mesh,name,frames,kind):
 path=OUT+'/'+name
 if unreal.EditorAssetLibrary.does_asset_exist(path): unreal.EditorAssetLibrary.delete_asset(path)
 fac=unreal.AnimSequenceFactory(); fac.set_editor_property('target_skeleton',mesh.get_editor_property('skeleton')); fac.set_editor_property('preview_skeletal_mesh',mesh)
 seq=unreal.AssetToolsHelpers.get_asset_tools().create_asset(name,OUT,unreal.AnimSequence,fac)
 if not seq: raise RuntimeError('Cannot create '+path)
 seq.set_editor_property('loop',False); seq.set_editor_property('enable_root_motion',False)
 ref=ref_pose(mesh); ctrl=seq.controller; ctrl.open_bracket('IronOath V194 fall scaffold')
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
 unreal.EditorAssetLibrary.save_loaded_asset(seq); unreal.log('[IronOath V194 BUILD] '+path)

def main():
 mesh=unreal.load_asset(MESH)
 if not mesh: raise RuntimeError('Female B missing')
 unreal.EditorAssetLibrary.make_directory(OUT)
 for p in PROFILES: build(mesh,*p)
 unreal.EditorAssetLibrary.save_directory(OUT,only_if_is_dirty=False,recursive=True)
 unreal.log('[IronOath V194 BUILD] DONE: 2 technical landing sequences. Next: 02_CREATE_FALL_MONTAGES_V194_UE58.py')
main()
