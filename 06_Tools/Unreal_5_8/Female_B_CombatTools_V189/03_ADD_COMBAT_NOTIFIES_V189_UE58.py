# IronOath V189 - add C++ CombatImpact + HitWindow + ComboWindow notifies to sequences
import unreal
ROOT="/Game/IronOath/Characters/Female/Animations/CombatToolsV189"
TRACK="IronOathCombat"
PROFILES={'KnifeLight1': {'key': 'KnifeLight1', 'name': 'A_FemaleB_Knife_Light_01_V189', 'frames': 24, 'weapon': 'Knife', 'kind': 'combat', 'strength': 0.55, 'impact': 0.46, 'hit': [0.34, 0.54], 'combo': [0.5, 0.82], 'pose': 'knife_slash_r'}, 'KnifeLight2': {'key': 'KnifeLight2', 'name': 'A_FemaleB_Knife_Light_02_V189', 'frames': 24, 'weapon': 'Knife', 'kind': 'combat', 'strength': 0.6, 'impact': 0.48, 'hit': [0.36, 0.56], 'combo': [0.52, 0.84], 'pose': 'knife_stab'}, 'KnifeHeavy': {'key': 'KnifeHeavy', 'name': 'A_FemaleB_Knife_Heavy_V189', 'frames': 34, 'weapon': 'Knife', 'kind': 'combat', 'strength': 0.9, 'impact': 0.57, 'hit': [0.48, 0.65], 'combo': [0.64, 0.88], 'pose': 'knife_heavy'}, 'SwordLight1': {'key': 'SwordLight1', 'name': 'A_FemaleB_Sword_Light_01_V189', 'frames': 28, 'weapon': 'Sword', 'kind': 'combat', 'strength': 0.7, 'impact': 0.47, 'hit': [0.34, 0.57], 'combo': [0.54, 0.83], 'pose': 'sword_diag_r'}, 'SwordLight2': {'key': 'SwordLight2', 'name': 'A_FemaleB_Sword_Light_02_V189', 'frames': 30, 'weapon': 'Sword', 'kind': 'combat', 'strength': 0.75, 'impact': 0.49, 'hit': [0.37, 0.59], 'combo': [0.56, 0.85], 'pose': 'sword_backhand'}, 'SwordHeavy': {'key': 'SwordHeavy', 'name': 'A_FemaleB_Sword_Heavy_V189', 'frames': 40, 'weapon': 'Sword', 'kind': 'combat', 'strength': 1.1, 'impact': 0.6, 'hit': [0.5, 0.7], 'combo': [0.69, 0.9], 'pose': 'sword_overhead'}, 'AxeLight': {'key': 'AxeLight', 'name': 'A_FemaleB_Axe_Light_V189', 'frames': 34, 'weapon': 'Axe', 'kind': 'combat', 'strength': 0.85, 'impact': 0.53, 'hit': [0.44, 0.62], 'combo': [0.61, 0.86], 'pose': 'axe_diag'}, 'AxeHeavy': {'key': 'AxeHeavy', 'name': 'A_FemaleB_Axe_Heavy_V189', 'frames': 44, 'weapon': 'Axe', 'kind': 'combat', 'strength': 1.25, 'impact': 0.62, 'hit': [0.53, 0.71], 'combo': [0.71, 0.9], 'pose': 'axe_overhead'}, 'AxeChopWood': {'key': 'AxeChopWood', 'name': 'A_FemaleB_Axe_Chop_Wood_V189', 'frames': 46, 'weapon': 'Axe', 'kind': 'tool', 'strength': 1.05, 'impact': 0.64, 'hit': [0.58, 0.69], 'combo': [0.75, 0.92], 'pose': 'axe_chop'}, 'PickaxeMine': {'key': 'PickaxeMine', 'name': 'A_FemaleB_Pickaxe_Mine_V189', 'frames': 48, 'weapon': 'Pickaxe', 'kind': 'tool', 'strength': 1.1, 'impact': 0.66, 'hit': [0.6, 0.71], 'combo': [0.77, 0.93], 'pose': 'pickaxe_mine'}, 'PickaxeCombat': {'key': 'PickaxeCombat', 'name': 'A_FemaleB_Pickaxe_Combat_V189', 'frames': 40, 'weapon': 'Pickaxe', 'kind': 'combat', 'strength': 1.05, 'impact': 0.59, 'hit': [0.5, 0.68], 'combo': [0.68, 0.89], 'pose': 'pickaxe_combat'}, 'SpearThrust1': {'key': 'SpearThrust1', 'name': 'A_FemaleB_Spear_Thrust_01_V189', 'frames': 30, 'weapon': 'Spear', 'kind': 'combat', 'strength': 0.72, 'impact': 0.5, 'hit': [0.41, 0.6], 'combo': [0.58, 0.85], 'pose': 'spear_thrust'}, 'SpearThrust2': {'key': 'SpearThrust2', 'name': 'A_FemaleB_Spear_Thrust_02_V189', 'frames': 32, 'weapon': 'Spear', 'kind': 'combat', 'strength': 0.78, 'impact': 0.52, 'hit': [0.43, 0.62], 'combo': [0.6, 0.86], 'pose': 'spear_thrust_low'}, 'SpearHeavyThrust': {'key': 'SpearHeavyThrust', 'name': 'A_FemaleB_Spear_Heavy_Thrust_V189', 'frames': 40, 'weapon': 'Spear', 'kind': 'combat', 'strength': 1.15, 'impact': 0.61, 'hit': [0.53, 0.7], 'combo': [0.7, 0.9], 'pose': 'spear_heavy'}, 'SpearSweep': {'key': 'SpearSweep', 'name': 'A_FemaleB_Spear_Sweep_V189', 'frames': 42, 'weapon': 'Spear', 'kind': 'combat', 'strength': 0.95, 'impact': 0.57, 'hit': [0.45, 0.69], 'combo': [0.68, 0.89], 'pose': 'spear_sweep'}}
def log(x): unreal.log("[IronOath V189 NOTIFY] "+str(x))
def load_cls(path):
 c=unreal.load_class(None,path)
 if not c: raise RuntimeError("Class unavailable. Compile/enable IronOathAnimationRuntime 1.8.0 first: "+path)
 return c
def main():
 impact_cls=load_cls("/Script/IronOathAnimationRuntime.AnimNotify_IronOathCombatImpact")
 hit_cls=load_cls("/Script/IronOathAnimationRuntime.AnimNotifyState_IronOathHitWindow")
 combo_cls=load_cls("/Script/IronOathAnimationRuntime.AnimNotifyState_IronOathComboWindow")
 lib=unreal.AnimationBlueprintLibrary
 for p in PROFILES.values():
  seq=unreal.load_asset(ROOT+"/"+p['name'])
  if not seq: raise RuntimeError("Missing sequence: "+p['name'])
  try: lib.remove_animation_notify_events_by_track(seq,TRACK)
  except Exception: pass
  try: lib.remove_animation_notify_track(seq,TRACK)
  except Exception: pass
  try: lib.add_animation_notify_track(seq,TRACK,unreal.LinearColor(0.85,0.20,0.08,1.0))
  except Exception: pass
  length=float(seq.get_play_length())
  hs,he=p['hit']; cs,ce=p['combo']; it=p['impact']
  hit=lib.add_animation_notify_state_event(seq,TRACK,length*hs,max(.001,length*(he-hs)),hit_cls)
  imp=lib.add_animation_notify_event(seq,TRACK,length*it,impact_cls)
  try: imp.set_editor_property("impact_strength",float(p['strength']))
  except Exception: pass
  combo=lib.add_animation_notify_state_event(seq,TRACK,length*cs,max(.001,length*(ce-cs)),combo_cls)
  unreal.EditorAssetLibrary.save_loaded_asset(seq)
  log("notifies: %s hit %.3f-%.3f impact %.3f combo %.3f-%.3f"%(p['name'],length*hs,length*he,length*it,length*cs,length*ce))
 log("DONE. Notifies are deterministic animation-time windows. Gameplay damage remains external/server-authoritative.")
main()
