# IronOath V193 - procedural get-up scaffold animation builder for UE5.8
# Technical scaffold only: final production motion should be polished/replaced in Blender/mocap.
import unreal, math

MESH_PATH='/Game/IronOath/Characters/Female/SKM_IronOath_Female_B'
OUT='/Game/IronOath/Characters/Female/Animations/RagdollRecoveryV193'
FPS=30
PROFILES=[
 ('A_FemaleB_GetUp_Back_V193',54,'back'),
 ('A_FemaleB_GetUp_Front_V193',60,'front'),
 ('A_FemaleB_GetUp_Left_V193',48,'left'),
 ('A_FemaleB_GetUp_Right_V193',48,'right'),
]
BONES=['root','pelvis','spine_01','spine_02','spine_03','neck_01','head',
       'clavicle_l','clavicle_r','upperarm_l','upperarm_r','lowerarm_l','lowerarm_r',
       'thigh_l','thigh_r','calf_l','calf_r','foot_l','foot_r']

def qmul(a,b):
 ax,ay,az,aw=a; bx,by,bz,bw=b
 return (aw*bx+ax*bw+ay*bz-az*by,
         aw*by-ax*bz+ay*bw+az*bx,
         aw*bz+ax*by-ay*bx+az*bw,
         aw*bw-ax*bx-ay*by-az*bz)

def axisq(x=0,y=0,z=0):
 rx,ry,rz=[math.radians(v)*.5 for v in (x,y,z)]
 return qmul(qmul((0,0,math.sin(rz),math.cos(rz)),(0,math.sin(ry),0,math.cos(ry))),(math.sin(rx),0,0,math.cos(rx)))

def uq(q):
 l=math.sqrt(sum(v*v for v in q)); q=tuple(v/max(l,1e-8) for v in q)
 return unreal.Quat(*q)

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
  tr=comp.get_ref_pose_transform(i)
  p=tr.translation; r=tr.rotation; s=tr.scale3d
  out[b]=((p.x,p.y,p.z),(r.x,r.y,r.z,r.w),(s.x,s.y,s.z))
 return out

def recovery_delta(side,bone,u):
 # Snapshot provides the exact physical starting pose.
 # Scaffold montage starts low and converges to reference standing pose.
 rise=smooth(u)
 low=(1.0-rise)
 front_sign = -1.0 if side=='front' else (1.0 if side=='back' else 0.0)
 side_sign = -1.0 if side=='left' else (1.0 if side=='right' else 0.0)
 dp=(0,0,0); dr=(0,0,0)
 if bone=='pelvis':
  dp=(front_sign*7.0*low, side_sign*5.0*low, -34.0*low)
  dr=(side_sign*24.0*low, front_sign*8.0*low, front_sign*34.0*low)
 elif bone=='spine_01': dr=(side_sign*10.0*low,0,front_sign*18.0*low)
 elif bone=='spine_02': dr=(side_sign*12.0*low,0,front_sign*22.0*low)
 elif bone=='spine_03': dr=(side_sign*14.0*low,0,front_sign*26.0*low)
 elif bone=='neck_01': dr=(-side_sign*6.0*low,0,-front_sign*8.0*low)
 elif bone=='head': dr=(-side_sign*8.0*low,0,-front_sign*10.0*low)
 elif bone=='thigh_l': dr=(0,0,-28.0*low)
 elif bone=='thigh_r': dr=(0,0,28.0*low)
 elif bone=='calf_l': dr=(0,0,32.0*low)
 elif bone=='calf_r': dr=(0,0,-32.0*low)
 elif bone=='upperarm_l': dr=(-18.0*low,0,-14.0*low)
 elif bone=='upperarm_r': dr=(18.0*low,0,14.0*low)
 return dp,dr

def build(mesh,name,frames,side):
 path=OUT+'/'+name
 if unreal.EditorAssetLibrary.does_asset_exist(path):
  unreal.EditorAssetLibrary.delete_asset(path)
 fac=unreal.AnimSequenceFactory()
 fac.set_editor_property('target_skeleton',mesh.get_editor_property('skeleton'))
 fac.set_editor_property('preview_skeletal_mesh',mesh)
 seq=unreal.AssetToolsHelpers.get_asset_tools().create_asset(name,OUT,unreal.AnimSequence,fac)
 if not seq: raise RuntimeError('Cannot create '+path)
 seq.set_editor_property('loop',False)
 seq.set_editor_property('enable_root_motion',False)
 ref=ref_pose(mesh)
 ctrl=seq.controller
 ctrl.open_bracket('IronOath V193 get-up scaffold')
 try:
  try: ctrl.set_frame_rate(unreal.FrameRate(FPS,1),False)
  except Exception: ctrl.set_frame_rate(unreal.FrameRate(numerator=FPS,denominator=1),False)
  try: ctrl.set_number_of_frames(unreal.FrameNumber(frames),False)
  except Exception: ctrl.set_number_of_frames(frames,False)
  for bone in BONES:
   if bone not in ref: continue
   bp,br,bs=ref[bone]; poss=[]; rots=[]; scls=[]
   for i in range(frames+1):
    u=i/float(frames)
    dp,dr=recovery_delta(side,bone,u)
    poss.append(uv((bp[0]+dp[0],bp[1]+dp[1],bp[2]+dp[2])))
    rots.append(uq(qmul(br,axisq(*dr))))
    scls.append(uv(bs))
   try: ctrl.add_bone_track(bone,False)
   except Exception: pass
   ctrl.set_bone_track_keys(bone,poss,rots,scls,False)
 finally:
  ctrl.close_bracket()
 unreal.EditorAssetLibrary.save_loaded_asset(seq)
 unreal.log('[IronOath V193 BUILD] '+path)

def main():
 mesh=unreal.load_asset(MESH_PATH)
 if not mesh: raise RuntimeError('Female B missing')
 unreal.EditorAssetLibrary.make_directory(OUT)
 for p in PROFILES: build(mesh,*p)
 unreal.EditorAssetLibrary.save_directory(OUT,only_if_is_dirty=False,recursive=True)
 unreal.log('[IronOath V193 BUILD] DONE: 4 get-up scaffold sequences. Next: 02_CREATE_GETUP_MONTAGES_V193_UE58.py')
main()
