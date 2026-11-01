# IronOath V186 - build nine Mesh Space additive upper-body aim poses in UE5.8
import unreal, math
MESH_PATH="/Game/IronOath/Characters/Female/SKM_IronOath_Female_B"
BASE_PATH="/Game/IronOath/Characters/Female/Animations/RealCore/A_FemaleB_Idle"
OUT="/Game/IronOath/Characters/Female/Animations/UpperBodyV186"
FPS=30; FRAMES=1
BONES=["spine_01","spine_02","spine_03","neck_01","head"]
SAMPLES=[(-90,-60,"A_FemaleB_Aim_L_Down_V186"),(0,-60,"A_FemaleB_Aim_C_Down_V186"),(90,-60,"A_FemaleB_Aim_R_Down_V186"),(-90,0,"A_FemaleB_Aim_L_Center_V186"),(0,0,"A_FemaleB_Aim_C_Center_V186"),(90,0,"A_FemaleB_Aim_R_Center_V186"),(-90,60,"A_FemaleB_Aim_L_Up_V186"),(0,60,"A_FemaleB_Aim_C_Up_V186"),(90,60,"A_FemaleB_Aim_R_Up_V186")]
YAW_W={"spine_01":0.10,"spine_02":0.16,"spine_03":0.28,"neck_01":0.20,"head":0.26}
PITCH_W={"spine_01":0.10,"spine_02":0.18,"spine_03":0.28,"neck_01":0.20,"head":0.24}
def log(x): unreal.log("[IronOath V186 BUILD] "+str(x))
def warn(x): unreal.log_warning("[IronOath V186 BUILD] "+str(x))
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
def enum_value(enum_type,candidates):
 names={n.upper():n for n in dir(enum_type) if not n.startswith('_')}
 for c in candidates:
  if c.upper() in names: return getattr(enum_type,names[c.upper()])
 for n in names:
  if any(c.upper() in n for c in candidates): return getattr(enum_type,names[n])
 raise RuntimeError("Enum value not found in %s: %s"%(enum_type,candidates))
def set_additive(seq,base):
 try:
  a=enum_value(unreal.AdditiveAnimationType,["AAT_ROTATION_OFFSET_MESH_SPACE","ROTATION_OFFSET_MESH_SPACE","MESH_SPACE"])
  seq.set_editor_property("additive_anim_type",a)
 except Exception as e: warn("additive_anim_type: "+str(e))
 try:
  b=enum_value(unreal.AdditiveBasePoseType,["ABPT_ANIM_FRAME","ANIM_FRAME"])
  seq.set_editor_property("ref_pose_type",b)
 except Exception as e: warn("ref_pose_type: "+str(e))
 for prop,val in (("ref_pose_seq",base),("ref_frame_index",0)):
  try: seq.set_editor_property(prop,val)
  except Exception as e: warn(prop+": "+str(e))
def build_pose(mesh,base,yaw,pitch,name):
 path=OUT+"/"+name
 if unreal.EditorAssetLibrary.does_asset_exist(path): unreal.EditorAssetLibrary.delete_asset(path)
 fac=unreal.AnimSequenceFactory(); fac.set_editor_property("target_skeleton",mesh.get_editor_property("skeleton")); fac.set_editor_property("preview_skeletal_mesh",mesh)
 seq=unreal.AssetToolsHelpers.get_asset_tools().create_asset(name,OUT,unreal.AnimSequence,fac)
 if not seq: raise RuntimeError("Cannot create "+path)
 seq.set_editor_property("loop",False); seq.set_editor_property("enable_root_motion",False)
 ref=ref_pose(mesh); ctrl=seq.controller; ctrl.open_bracket("IronOath V186 upper-body aim pose")
 try:
  try: ctrl.set_frame_rate(unreal.FrameRate(FPS,1),False)
  except Exception: ctrl.set_frame_rate(unreal.FrameRate(numerator=FPS,denominator=1),False)
  try: ctrl.set_number_of_frames(unreal.FrameNumber(FRAMES),False)
  except Exception: ctrl.set_number_of_frames(FRAMES,False)
  for bone in BONES:
   if bone not in ref: continue
   bp,br,bs=ref[bone]
   # Synthetic neutral upper-body pose. Keep lower body untracked so additive output is identity below spine_01.
   pitch_local=pitch*PITCH_W[bone]; yaw_local=yaw*YAW_W[bone]
   dq=axisq(pitch_local,yaw_local,0.0); q=uq(qmul(br,dq))
   try: ctrl.add_bone_track(bone,False)
   except Exception: pass
   ctrl.set_bone_track_keys(bone,[uv(bp),uv(bp)],[q,q],[uv(bs),uv(bs)],False)
 finally: ctrl.close_bracket()
 set_additive(seq,base)
 unreal.EditorAssetLibrary.save_loaded_asset(seq); log("built %s yaw=%s pitch=%s"%(path,yaw,pitch))
def main():
 mesh=unreal.load_asset(MESH_PATH); base=unreal.load_asset(BASE_PATH)
 if not mesh or not base: raise RuntimeError("Female B mesh/base idle missing")
 unreal.EditorAssetLibrary.make_directory(OUT)
 for yaw,pitch,name in SAMPLES: build_pose(mesh,base,yaw,pitch,name)
 unreal.EditorAssetLibrary.save_directory(OUT,only_if_is_dirty=False,recursive=True)
 log("DONE: 9 additive aim poses"); log("Next: 02_CREATE_AIM_OFFSET_V186_UE58.py")
main()
