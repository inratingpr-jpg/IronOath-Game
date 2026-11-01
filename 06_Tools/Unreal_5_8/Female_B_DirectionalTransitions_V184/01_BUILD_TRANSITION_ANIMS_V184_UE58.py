# IronOath v184 - build real in-place Start/Stop/Pivot AnimationSequence assets in Unreal Engine 5.8
import unreal, math
MESH_PATH="/Game/IronOath/Characters/Female/SKM_IronOath_Female_B"
OUT="/Game/IronOath/Characters/Female/Animations/Transitions"
FPS=30
CLIPS={
 "startFwd":("A_FemaleB_Start_Fwd",18,0),"startBack":("A_FemaleB_Start_Back",18,180),"startLeft":("A_FemaleB_Start_L",18,-90),"startRight":("A_FemaleB_Start_R",18,90),
 "stopFwd":("A_FemaleB_Stop_Fwd",21,0),"stopBack":("A_FemaleB_Stop_Back",21,180),"stopLeft":("A_FemaleB_Stop_L",21,-90),"stopRight":("A_FemaleB_Stop_R",21,90),
 "pivotLeft135":("A_FemaleB_Pivot_L_135",21,-135),"pivotRight135":("A_FemaleB_Pivot_R_135",21,135),"pivotLeft180":("A_FemaleB_Pivot_L_180",24,-180),"pivotRight180":("A_FemaleB_Pivot_R_180",24,180),
}
BONES=["root","pelvis","spine_01","spine_02","spine_03","neck_01","head","clavicle_l","clavicle_r","upperarm_l","upperarm_r","lowerarm_l","lowerarm_r","hand_l","hand_r","thigh_l","thigh_r","calf_l","calf_r","foot_l","foot_r","ball_l","ball_r"]
def log(x): unreal.log("[IronOath v184 BUILD] "+str(x))
def warn(x): unreal.log_warning("[IronOath v184 BUILD] "+str(x))
def clamp(v,a,b): return max(a,min(b,v))
def smooth(t): t=clamp(t,0.0,1.0); return t*t*(3.0-2.0*t)
def qmul(a,b):
 ax,ay,az,aw=a; bx,by,bz,bw=b
 return (aw*bx+ax*bw+ay*bz-az*by, aw*by-ax*bz+ay*bw+az*bx, aw*bz+ax*by-ay*bx+az*bw, aw*bw-ax*bx-ay*by-az*bz)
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
def lateral(angle):
 a=math.radians(angle); return math.cos(a),math.sin(a)
def profile(state,bone,u,angle):
 a=smooth(u); pulse=math.sin(math.pi*u); dirx,diry=lateral(angle); pos=(0,0,0); rot=(0,0,0)
 is_start=state.startswith("start"); is_stop=state.startswith("stop"); is_pivot=state.startswith("pivot")
 if is_start:
  lean=5.0*a; side=diry; back=-1.0 if abs(angle)>135 else 1.0
  if bone=="pelvis": pos=(0.8*dirx*pulse,0.8*diry*pulse,-3.0*pulse); rot=(side*2.5*a,0,back*lean)
  elif bone=="spine_01": rot=(-side*2.0*a,0,back*4.0*a)
  elif bone=="spine_03": rot=(side*2.0*a,0,-back*2.0*a)
  elif bone=="thigh_l": rot=(side*8*pulse,18*pulse,0)
  elif bone=="thigh_r": rot=(-side*8*pulse,-12*pulse,0)
  elif bone=="calf_l": rot=(0,-24*pulse,0)
  elif bone=="calf_r": rot=(0,15*pulse,0)
  elif bone=="upperarm_l": rot=(-side*6*pulse,-14*pulse,0)
  elif bone=="upperarm_r": rot=(side*6*pulse,14*pulse,0)
 elif is_stop:
  counter=-6.0*pulse; side=diry
  if bone=="pelvis": pos=(-1.0*dirx*pulse,-1.0*diry*pulse,-7.0*pulse); rot=(-side*3.0*pulse,0,counter)
  elif bone=="spine_01": rot=(side*2.0*pulse,0,-counter*0.75)
  elif bone=="thigh_l": rot=(-side*8*pulse,24*pulse,0)
  elif bone=="thigh_r": rot=(side*8*pulse,12*pulse,0)
  elif bone=="calf_l": rot=(0,-34*pulse,0)
  elif bone=="calf_r": rot=(0,-18*pulse,0)
  elif bone in ("foot_l","foot_r"): rot=(0,9*pulse,0)
  elif bone=="upperarm_l": rot=(side*8*pulse,12*pulse,0)
  elif bone=="upperarm_r": rot=(-side*8*pulse,-12*pulse,0)
 elif is_pivot:
  signed=angle; body=signed*a; step=math.sin(math.pi*u); sign=-1 if signed<0 else 1
  if bone=="pelvis": rot=(0,body*0.48,0); pos=(0,sign*1.2*step,-3.0*step)
  elif bone=="spine_01": rot=(0,body*0.28,0)
  elif bone=="spine_03": rot=(0,body*0.20,0)
  elif bone=="head": rot=(0,-body*0.12,0)
  elif bone=="thigh_l": rot=(0,sign*18*step,0)
  elif bone=="thigh_r": rot=(0,-sign*18*step,0)
  elif bone=="calf_l": rot=(0,-22*step if sign<0 else -10*step,0)
  elif bone=="calf_r": rot=(0,-22*step if sign>0 else -10*step,0)
  elif bone=="foot_l": rot=(0,sign*8*step,0)
  elif bone=="foot_r": rot=(0,-sign*8*step,0)
  elif bone=="upperarm_l": rot=(0,-sign*16*step,0)
  elif bone=="upperarm_r": rot=(0,sign*16*step,0)
 return pos,rot
def add_curve(seq,name,keys):
 try: unreal.AnimationLibrary.remove_curve(seq,name,False)
 except Exception: pass
 try: unreal.AnimationLibrary.add_curve(seq,name,unreal.RawCurveTrackTypes.RCT_FLOAT,False)
 except Exception: unreal.AnimationLibrary.add_curve(seq,name)
 dur=float(unreal.AnimationLibrary.get_sequence_length(seq)); unreal.AnimationLibrary.add_float_curve_keys(seq,name,[u*dur for u,v in keys],[v for u,v in keys])
def build(mesh,state,name,frames,angle):
 path=OUT+"/"+name
 if unreal.EditorAssetLibrary.does_asset_exist(path): unreal.EditorAssetLibrary.delete_asset(path)
 fac=unreal.AnimSequenceFactory(); fac.set_editor_property("target_skeleton",mesh.get_editor_property("skeleton")); fac.set_editor_property("preview_skeletal_mesh",mesh)
 seq=unreal.AssetToolsHelpers.get_asset_tools().create_asset(name,OUT,unreal.AnimSequence,fac)
 if not seq: raise RuntimeError("Cannot create "+path)
 try: seq.create_animation(mesh)
 except Exception: pass
 seq.set_editor_property("loop",False); seq.set_editor_property("enable_root_motion",False)
 ref=ref_pose(mesh); ctrl=seq.controller; ctrl.open_bracket("IronOath v184 transition animation")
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
    u=i/frames; dp,de=profile(state,bone,u,angle); poss.append(uv((bp[0]+dp[0],bp[1]+dp[1],bp[2]+dp[2]))); rots.append(uq(qmul(br,axisq(*de)))); scls.append(uv(bs))
   if bone not in existing:
    try: ctrl.add_bone_track(bone,False)
    except Exception: pass
   ctrl.set_bone_track_keys(bone,poss,rots,scls,False)
 finally: ctrl.close_bracket()
 if state.startswith("stop"):
  # centimeters remaining. Runtime prediction feeds the same semantic value to UE5 Distance Matching.
  add_curve(seq,"DistanceToStop",[(0.0,140.0),(0.20,105.0),(0.50,55.0),(0.78,18.0),(1.0,0.0)])
 if state.startswith("pivot"):
  add_curve(seq,"PivotPhase",[(0.0,0.0),(1.0,1.0)])
 unreal.EditorAssetLibrary.save_loaded_asset(seq); log("built "+path)
def main():
 mesh=unreal.load_asset(MESH_PATH)
 if not mesh: raise RuntimeError("Female B mesh missing: "+MESH_PATH)
 unreal.EditorAssetLibrary.make_directory(OUT)
 for state,(name,frames,angle) in CLIPS.items(): build(mesh,state,name,frames,angle)
 unreal.EditorAssetLibrary.save_directory(OUT,only_if_is_dirty=False,recursive=True)
 log("DONE. Transition clips: %d"%len(CLIPS)); log("Next: 02_CREATE_TRANSITION_BLENDSPACES_V184_UE58.py")
main()
