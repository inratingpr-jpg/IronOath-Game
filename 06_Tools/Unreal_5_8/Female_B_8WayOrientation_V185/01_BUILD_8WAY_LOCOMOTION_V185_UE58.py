# IronOath V185 - generate real 8-way directional locomotion loops for Female B in UE5.8
import unreal, math
MESH_PATH="/Game/IronOath/Characters/Female/SKM_IronOath_Female_B"
OUT="/Game/IronOath/Characters/Female/Animations/DirectionalV185"
FPS=30
# Existing V180 covers F/B/L/R at walk and F at run. V185 fills diagonal walk + all missing high-speed directions.
CLIPS={
 "A_FemaleB_Walk_FR_V185":(30,45,"walk"),"A_FemaleB_Walk_BR_V185":(30,135,"walk"),"A_FemaleB_Walk_BL_V185":(30,-135,"walk"),"A_FemaleB_Walk_FL_V185":(30,-45,"walk"),
 "A_FemaleB_Run_FR_V185":(24,45,"run"),"A_FemaleB_Run_R_V185":(24,90,"run"),"A_FemaleB_Run_BR_V185":(24,135,"run"),"A_FemaleB_Run_B_V185":(24,180,"run"),"A_FemaleB_Run_BL_V185":(24,-135,"run"),"A_FemaleB_Run_L_V185":(24,-90,"run"),"A_FemaleB_Run_FL_V185":(24,-45,"run")
}
BONES=["root","pelvis","spine_01","spine_02","spine_03","neck_01","head","clavicle_l","clavicle_r","upperarm_l","upperarm_r","lowerarm_l","lowerarm_r","hand_l","hand_r","thigh_l","thigh_r","calf_l","calf_r","foot_l","foot_r","ball_l","ball_r"]
GAIT_L=[(0.00,0.0),(0.43,0.0),(0.52,1.0),(0.92,1.0),(1.00,0.0)]
GAIT_R=[(0.00,1.0),(0.42,1.0),(0.50,0.0),(0.92,0.0),(1.00,1.0)]
def log(x): unreal.log("[IronOath V185 BUILD] "+str(x))
def qmul(a,b):
 ax,ay,az,aw=a; bx,by,bz,bw=b
 return (aw*bx+ax*bw+ay*bz-az*by,aw*by-ax*bz+ay*bw+az*bx,aw*bz+ax*by-ay*bx+az*bw,aw*bw-ax*bx-ay*by-az*bz)
def axisq(x=0,y=0,z=0):
 rx,ry,rz=[math.radians(v)*0.5 for v in (x,y,z)]
 return qmul(qmul((0,0,math.sin(rz),math.cos(rz)),(0,math.sin(ry),0,math.cos(ry))),(math.sin(rx),0,0,math.cos(rx)))
def uq(q):
 l=math.sqrt(sum(v*v for v in q)); q=tuple(v/max(l,1e-8) for v in q); return unreal.Quat(*q)
def uv(v): return unreal.Vector(*v)
def ref_pose(mesh):
 comp=unreal.SkeletalMeshComponent()
 try: comp.set_skinned_asset_and_update(mesh,True)
 except Exception:
  try: comp.set_skeletal_mesh(mesh)
  except Exception: comp.set_editor_property("skeletal_mesh",mesh)
 out={}
 for b in BONES:
  i=comp.get_bone_index(b)
  if i<0: continue
  t=comp.get_ref_pose_transform(i); p=t.translation; r=t.rotation; s=t.scale3d
  out[b]=((p.x,p.y,p.z),(r.x,r.y,r.z,r.w),(s.x,s.y,s.z))
 return out
def profile(bone,u,angle,mode):
 ph=2.0*math.pi*u; s=math.sin(ph); s2=math.sin(ph*2.0)
 a=math.radians(angle); f=math.cos(a); side=math.sin(a)
 amp=25.0 if mode=="walk" else 42.0; arm=20.0 if mode=="walk" else 34.0; bob=1.4 if mode=="walk" else 2.5
 # Lower body follows travel direction through mixed sagittal/lateral swing; torso only takes a small fraction to avoid corkscrew poses.
 pos=(0,0,0); rot=(0,0,0)
 if bone=="pelvis": pos=(0,0,bob*abs(s2)); rot=(side*2.0*s, f*1.2*s, -side*3.0)
 elif bone=="spine_01": rot=(-side*2.0,0,2.0*f)
 elif bone=="spine_02": rot=(-side*1.0,0,-1.0*f)
 elif bone=="spine_03": rot=(side*1.5,2.0*s,0)
 elif bone=="head": rot=(0,-0.8*s,side*1.0)
 elif bone=="thigh_l": rot=(side*amp*0.72*s, f*amp*s,0)
 elif bone=="thigh_r": rot=(-side*amp*0.72*s,-f*amp*s,0)
 elif bone=="calf_l": rot=(side*3.0*s,max(0,-s)*amp*0.82,0)
 elif bone=="calf_r": rot=(-side*3.0*s,max(0,s)*amp*0.82,0)
 elif bone=="foot_l": rot=(side*4.0*s,-7.0*s,0)
 elif bone=="foot_r": rot=(-side*4.0*s,7.0*s,0)
 elif bone=="ball_l": rot=(0,max(0,s)*10.0,0)
 elif bone=="ball_r": rot=(0,max(0,-s)*10.0,0)
 elif bone=="upperarm_l": rot=(-side*arm*0.35*s,-f*arm*s,0)
 elif bone=="upperarm_r": rot=(side*arm*0.35*s,f*arm*s,0)
 elif bone=="lowerarm_l": rot=(0,max(0,s)*13.0,0)
 elif bone=="lowerarm_r": rot=(0,max(0,-s)*13.0,0)
 return pos,rot
def curve(seq,name,profile):
 try: unreal.AnimationLibrary.remove_curve(seq,name,False)
 except Exception: pass
 try: unreal.AnimationLibrary.add_curve(seq,name,unreal.RawCurveTrackTypes.RCT_FLOAT,False)
 except Exception: unreal.AnimationLibrary.add_curve(seq,name)
 dur=float(unreal.AnimationLibrary.get_sequence_length(seq)); unreal.AnimationLibrary.add_float_curve_keys(seq,name,[u*dur for u,v in profile],[v for u,v in profile])
def build(mesh,name,frames,angle,mode):
 path=OUT+"/"+name
 if unreal.EditorAssetLibrary.does_asset_exist(path): unreal.EditorAssetLibrary.delete_asset(path)
 fac=unreal.AnimSequenceFactory(); fac.set_editor_property("target_skeleton",mesh.get_editor_property("skeleton")); fac.set_editor_property("preview_skeletal_mesh",mesh)
 seq=unreal.AssetToolsHelpers.get_asset_tools().create_asset(name,OUT,unreal.AnimSequence,fac)
 if not seq: raise RuntimeError("Cannot create "+path)
 try: seq.create_animation(mesh)
 except Exception: pass
 seq.set_editor_property("loop",True); seq.set_editor_property("enable_root_motion",False)
 ref=ref_pose(mesh); ctrl=seq.controller; ctrl.open_bracket("IronOath V185 8-way loop")
 try:
  try: ctrl.set_frame_rate(unreal.FrameRate(FPS,1),False)
  except Exception: ctrl.set_frame_rate(unreal.FrameRate(numerator=FPS,denominator=1),False)
  try: ctrl.set_number_of_frames(unreal.FrameNumber(frames),False)
  except Exception: ctrl.set_number_of_frames(frames,False)
  existing=set(str(x) for x in seq.get_editor_property("animation_track_names"))
  for bone in BONES:
   if bone not in ref: continue
   bp,br,bs=ref[bone]; poss=[]; rots=[]; scls=[]
   for i in range(frames+1):
    u=i/frames; dp,de=profile(bone,u,angle,mode); poss.append(uv((bp[0]+dp[0],bp[1]+dp[1],bp[2]+dp[2]))); rots.append(uq(qmul(br,axisq(*de)))); scls.append(uv(bs))
   if bone not in existing:
    try: ctrl.add_bone_track(bone,False)
    except Exception: pass
   ctrl.set_bone_track_keys(bone,poss,rots,scls,False)
 finally: ctrl.close_bracket()
 curve(seq,"FootPlant_L",GAIT_L); curve(seq,"FootPlant_R",GAIT_R)
 unreal.EditorAssetLibrary.save_loaded_asset(seq); log("built "+path+" angle="+str(angle)+" mode="+mode)
def main():
 mesh=unreal.load_asset(MESH_PATH)
 if not mesh: raise RuntimeError("Female B mesh missing: "+MESH_PATH)
 unreal.EditorAssetLibrary.make_directory(OUT)
 for name,(frames,angle,mode) in CLIPS.items(): build(mesh,name,frames,angle,mode)
 unreal.EditorAssetLibrary.save_directory(OUT,only_if_is_dirty=False,recursive=True)
 log("DONE: %d new 8-way support loops"%len(CLIPS)); log("Next: 02_CREATE_8WAY_BLENDSPACE_V185_UE58.py")
main()
