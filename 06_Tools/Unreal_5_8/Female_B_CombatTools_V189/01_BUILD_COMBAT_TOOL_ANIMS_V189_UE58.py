# IronOath V189 - procedural combat/tool UAnimSequence builder for Female B / UE5.8
import unreal, math
MESH_PATH="/Game/IronOath/Characters/Female/SKM_IronOath_Female_B"
OUT="/Game/IronOath/Characters/Female/Animations/CombatToolsV189"
FPS=30
PROFILES={'KnifeLight1': {'key': 'KnifeLight1', 'name': 'A_FemaleB_Knife_Light_01_V189', 'frames': 24, 'weapon': 'Knife', 'kind': 'combat', 'strength': 0.55, 'impact': 0.46, 'hit': [0.34, 0.54], 'combo': [0.5, 0.82], 'pose': 'knife_slash_r'}, 'KnifeLight2': {'key': 'KnifeLight2', 'name': 'A_FemaleB_Knife_Light_02_V189', 'frames': 24, 'weapon': 'Knife', 'kind': 'combat', 'strength': 0.6, 'impact': 0.48, 'hit': [0.36, 0.56], 'combo': [0.52, 0.84], 'pose': 'knife_stab'}, 'KnifeHeavy': {'key': 'KnifeHeavy', 'name': 'A_FemaleB_Knife_Heavy_V189', 'frames': 34, 'weapon': 'Knife', 'kind': 'combat', 'strength': 0.9, 'impact': 0.57, 'hit': [0.48, 0.65], 'combo': [0.64, 0.88], 'pose': 'knife_heavy'}, 'SwordLight1': {'key': 'SwordLight1', 'name': 'A_FemaleB_Sword_Light_01_V189', 'frames': 28, 'weapon': 'Sword', 'kind': 'combat', 'strength': 0.7, 'impact': 0.47, 'hit': [0.34, 0.57], 'combo': [0.54, 0.83], 'pose': 'sword_diag_r'}, 'SwordLight2': {'key': 'SwordLight2', 'name': 'A_FemaleB_Sword_Light_02_V189', 'frames': 30, 'weapon': 'Sword', 'kind': 'combat', 'strength': 0.75, 'impact': 0.49, 'hit': [0.37, 0.59], 'combo': [0.56, 0.85], 'pose': 'sword_backhand'}, 'SwordHeavy': {'key': 'SwordHeavy', 'name': 'A_FemaleB_Sword_Heavy_V189', 'frames': 40, 'weapon': 'Sword', 'kind': 'combat', 'strength': 1.1, 'impact': 0.6, 'hit': [0.5, 0.7], 'combo': [0.69, 0.9], 'pose': 'sword_overhead'}, 'AxeLight': {'key': 'AxeLight', 'name': 'A_FemaleB_Axe_Light_V189', 'frames': 34, 'weapon': 'Axe', 'kind': 'combat', 'strength': 0.85, 'impact': 0.53, 'hit': [0.44, 0.62], 'combo': [0.61, 0.86], 'pose': 'axe_diag'}, 'AxeHeavy': {'key': 'AxeHeavy', 'name': 'A_FemaleB_Axe_Heavy_V189', 'frames': 44, 'weapon': 'Axe', 'kind': 'combat', 'strength': 1.25, 'impact': 0.62, 'hit': [0.53, 0.71], 'combo': [0.71, 0.9], 'pose': 'axe_overhead'}, 'AxeChopWood': {'key': 'AxeChopWood', 'name': 'A_FemaleB_Axe_Chop_Wood_V189', 'frames': 46, 'weapon': 'Axe', 'kind': 'tool', 'strength': 1.05, 'impact': 0.64, 'hit': [0.58, 0.69], 'combo': [0.75, 0.92], 'pose': 'axe_chop'}, 'PickaxeMine': {'key': 'PickaxeMine', 'name': 'A_FemaleB_Pickaxe_Mine_V189', 'frames': 48, 'weapon': 'Pickaxe', 'kind': 'tool', 'strength': 1.1, 'impact': 0.66, 'hit': [0.6, 0.71], 'combo': [0.77, 0.93], 'pose': 'pickaxe_mine'}, 'PickaxeCombat': {'key': 'PickaxeCombat', 'name': 'A_FemaleB_Pickaxe_Combat_V189', 'frames': 40, 'weapon': 'Pickaxe', 'kind': 'combat', 'strength': 1.05, 'impact': 0.59, 'hit': [0.5, 0.68], 'combo': [0.68, 0.89], 'pose': 'pickaxe_combat'}, 'SpearThrust1': {'key': 'SpearThrust1', 'name': 'A_FemaleB_Spear_Thrust_01_V189', 'frames': 30, 'weapon': 'Spear', 'kind': 'combat', 'strength': 0.72, 'impact': 0.5, 'hit': [0.41, 0.6], 'combo': [0.58, 0.85], 'pose': 'spear_thrust'}, 'SpearThrust2': {'key': 'SpearThrust2', 'name': 'A_FemaleB_Spear_Thrust_02_V189', 'frames': 32, 'weapon': 'Spear', 'kind': 'combat', 'strength': 0.78, 'impact': 0.52, 'hit': [0.43, 0.62], 'combo': [0.6, 0.86], 'pose': 'spear_thrust_low'}, 'SpearHeavyThrust': {'key': 'SpearHeavyThrust', 'name': 'A_FemaleB_Spear_Heavy_Thrust_V189', 'frames': 40, 'weapon': 'Spear', 'kind': 'combat', 'strength': 1.15, 'impact': 0.61, 'hit': [0.53, 0.7], 'combo': [0.7, 0.9], 'pose': 'spear_heavy'}, 'SpearSweep': {'key': 'SpearSweep', 'name': 'A_FemaleB_Spear_Sweep_V189', 'frames': 42, 'weapon': 'Spear', 'kind': 'combat', 'strength': 0.95, 'impact': 0.57, 'hit': [0.45, 0.69], 'combo': [0.68, 0.89], 'pose': 'spear_sweep'}}
BONES=["root","pelvis","spine_01","spine_02","spine_03","neck_01","head","clavicle_l","clavicle_r","upperarm_l","upperarm_r","lowerarm_l","lowerarm_r","hand_l","hand_r"]
def log(x): unreal.log("[IronOath V189 BUILD] "+str(x))
def clamp(v,a,b): return max(a,min(b,v))
def smooth(t): t=clamp(t,0.,1.); return t*t*(3.-2.*t)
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
 except Exception:
  try: comp.set_skeletal_mesh(mesh)
  except Exception: comp.set_editor_property("skeletal_mesh",mesh)
 out={}
 for b in BONES:
  i=comp.get_bone_index(b)
  if i<0: continue
  t=comp.get_ref_pose_transform(i); p=t.translation;r=t.rotation;s=t.scale3d
  out[b]=((p.x,p.y,p.z),(r.x,r.y,r.z,r.w),(s.x,s.y,s.z))
 return out
def phase_weights(u,impact):
 # anticipation -> strike -> recovery, continuous at boundaries
 wind_end=max(.12,impact-.12); strike_end=min(.88,impact+.10)
 if u<=wind_end: return smooth(u/wind_end),0.,0.
 if u<=strike_end: return 1.,smooth((u-wind_end)/max(.001,strike_end-wind_end)),0.
 return 1.,1.,smooth((u-strike_end)/max(.001,1.-strike_end))
def pose_delta(kind,bone,u,impact):
 w,s,r=phase_weights(u,impact); a=w*(1-r); strike=s*(1-r)
 pos=(0,0,0); rot=(0,0,0)
 # shared stable stance and torso contribution
 if bone=="pelvis": rot=(0,-4*a+8*strike,0); pos=(0,0,-1.5*a)
 if bone=="spine_01": rot=(0,-6*a+10*strike,-3*a)
 if bone=="spine_02": rot=(0,-8*a+14*strike,-4*a)
 if bone=="spine_03": rot=(0,-10*a+18*strike,-5*a)
 if bone=="head": rot=(0,4*a-7*strike,0)
 # action families: moderate values intended as editable scaffold, not mocap
 if kind in ("knife_slash_r","sword_diag_r","axe_diag","pickaxe_combat"):
  mul={"knife_slash_r":.65,"sword_diag_r":1.,"axe_diag":1.18,"pickaxe_combat":1.12}[kind]
  if bone=="clavicle_r": rot=(-6*a,8*a,10*a)
  elif bone=="upperarm_r": rot=(-35*a+55*strike,28*a-42*strike,50*a-75*strike)
  elif bone=="lowerarm_r": rot=(0,48*a-35*strike,18*a)
  elif bone=="hand_r": rot=(8*a,-14*a+20*strike,10*a)
  elif bone=="upperarm_l": rot=(10*a,-18*a,8*a)
  rot=tuple(v*mul if bone in ("upperarm_r","lowerarm_r","hand_r") else v for v in rot)
 elif kind in ("sword_backhand",):
  if bone=="upperarm_r": rot=(20*a-48*strike,-40*a+62*strike,-58*a+78*strike)
  elif bone=="lowerarm_r": rot=(0,32*a-18*strike,-18*a)
  elif bone=="hand_r": rot=(-5*a,18*a-22*strike,-12*a)
  elif bone=="spine_03": rot=(0,18*a-28*strike,8*a-14*strike)
 elif kind in ("knife_stab","spear_thrust","spear_thrust_low","spear_heavy"):
  heavy=1.25 if kind=="spear_heavy" else 1.0
  low=-10 if kind=="spear_thrust_low" else 0
  if bone=="upperarm_r": rot=((10+low)*a-(18+low)*strike,-18*a+8*strike,-30*a+18*strike)
  elif bone=="lowerarm_r": rot=(0,62*a-55*strike,0)
  elif bone=="hand_r": rot=(0,-8*a+8*strike,0)
  elif bone=="upperarm_l": rot=((-5+low*.4)*a+(8-low*.4)*strike,18*a-8*strike,30*a-18*strike)
  elif bone=="lowerarm_l": rot=(0,52*a-45*strike,0)
  elif bone=="pelvis": pos=(5*strike*heavy,0,-1*a); rot=(0,-5*a+9*strike,0)
  rot=tuple(v*heavy for v in rot)
 elif kind in ("knife_heavy","sword_overhead","axe_overhead","axe_chop","pickaxe_mine"):
  mul={"knife_heavy":.78,"sword_overhead":1.,"axe_overhead":1.18,"axe_chop":1.10,"pickaxe_mine":1.16}[kind]
  if bone=="upperarm_r": rot=(-70*a+88*strike,15*a,-10*a)
  elif bone=="lowerarm_r": rot=(0,70*a-60*strike,0)
  elif bone=="upperarm_l": rot=(-62*a+82*strike,-12*a,12*a)
  elif bone=="lowerarm_l": rot=(0,62*a-55*strike,0)
  elif bone=="spine_01": rot=(0,-3*a+5*strike,-14*a+23*strike)
  elif bone=="spine_03": rot=(0,-4*a+8*strike,-18*a+32*strike)
  elif bone=="pelvis": pos=(0,0,-3*a+1.5*strike); rot=(0,-3*a+5*strike,0)
  rot=tuple(v*mul for v in rot)
 elif kind=="spear_sweep":
  if bone=="spine_01": rot=(0,-25*a+45*strike,0)
  elif bone=="spine_03": rot=(0,-35*a+65*strike,0)
  elif bone=="upperarm_r": rot=(-15*a+5*strike,-25*a+20*strike,-50*a+20*strike)
  elif bone=="lowerarm_r": rot=(0,42*a-30*strike,0)
  elif bone=="upperarm_l": rot=(-8*a+4*strike,28*a-22*strike,48*a-22*strike)
  elif bone=="lowerarm_l": rot=(0,38*a-26*strike,0)
 return pos,rot
def build(mesh,p):
 name=p['name']; path=OUT+"/"+name
 if unreal.EditorAssetLibrary.does_asset_exist(path): unreal.EditorAssetLibrary.delete_asset(path)
 fac=unreal.AnimSequenceFactory(); fac.set_editor_property("target_skeleton",mesh.get_editor_property("skeleton")); fac.set_editor_property("preview_skeletal_mesh",mesh)
 seq=unreal.AssetToolsHelpers.get_asset_tools().create_asset(name,OUT,unreal.AnimSequence,fac)
 if not seq: raise RuntimeError("Cannot create "+path)
 seq.set_editor_property("loop",False); seq.set_editor_property("enable_root_motion",False)
 ref=ref_pose(mesh); frames=int(p['frames']); samples=frames+1; ctrl=seq.controller; ctrl.open_bracket("IronOath V189 combat tool scaffold")
 try:
  try: ctrl.set_frame_rate(unreal.FrameRate(FPS,1),False)
  except Exception: ctrl.set_frame_rate(unreal.FrameRate(numerator=FPS,denominator=1),False)
  try: ctrl.set_number_of_frames(unreal.FrameNumber(frames),False)
  except Exception: ctrl.set_number_of_frames(frames,False)
  for bone in BONES:
   if bone not in ref: continue
   bp,br,bs=ref[bone]; poss=[];rots=[];scls=[]
   for i in range(samples):
    u=i/float(frames); dp,dr=pose_delta(p['pose'],bone,u,p['impact'])
    poss.append(uv((bp[0]+dp[0],bp[1]+dp[1],bp[2]+dp[2])))
    rots.append(uq(qmul(br,axisq(*dr)))); scls.append(uv(bs))
   try: ctrl.add_bone_track(bone,False)
   except Exception: pass
   ctrl.set_bone_track_keys(bone,poss,rots,scls,False)
 finally: ctrl.close_bracket()
 unreal.EditorAssetLibrary.save_loaded_asset(seq); log("built "+path)
def main():
 mesh=unreal.load_asset(MESH_PATH)
 if not mesh: raise RuntimeError("Female B missing")
 unreal.EditorAssetLibrary.make_directory(OUT)
 for p in PROFILES.values(): build(mesh,p)
 unreal.EditorAssetLibrary.save_directory(OUT,only_if_is_dirty=False,recursive=True)
 log("DONE: %d combat/tool UAnimSequence assets"%len(PROFILES)); log("Next: 02_CREATE_COMBAT_MONTAGES_V189_UE58.py")
main()
