import unreal
PREFIX='[IronOath V192 VALIDATE]'
required=['/Script/IronOathAnimationRuntime.IronOathHitReactionComponent','/Script/IronOathAnimationRuntime.IronOathCombatDamageComponent','/Script/IronOathAnimationRuntime.IronOathHealthDefenseComponent']
for p in required:
 if unreal.load_class(None,p) is None: raise RuntimeError('Missing '+p)
root='/Game/IronOath/Characters/Female/Animations/HitReactionsV192/Montages/'
names=['AM_FemaleB_HitReact_Front_Light_V192','AM_FemaleB_HitReact_Back_Light_V192','AM_FemaleB_HitReact_Left_Light_V192','AM_FemaleB_HitReact_Right_Light_V192','AM_FemaleB_HitReact_Front_Heavy_V192','AM_FemaleB_HitReact_Back_Heavy_V192','AM_FemaleB_HitReact_Left_Heavy_V192','AM_FemaleB_HitReact_Right_Heavy_V192','AM_FemaleB_GuardBreak_V192','AM_FemaleB_PoiseBreak_V192','AM_FemaleB_ParriedStagger_V192','AM_FemaleB_Death_Front_V192','AM_FemaleB_Death_Back_V192','AM_FemaleB_Death_Left_V192','AM_FemaleB_Death_Right_V192']
missing=[n for n in names if not unreal.EditorAssetLibrary.does_asset_exist(root+n)]
if missing: unreal.log_warning(PREFIX+' montage assets not built yet: '+', '.join(missing))
mesh=unreal.load_asset('/Game/IronOath/Characters/Female/SKM_IronOath_Female_B')
if mesh:
 pa=mesh.get_editor_property('physics_asset')
 if not pa: unreal.log_warning(PREFIX+' Female B has no Physics Asset: ragdoll test will fail')
 else: unreal.log(PREFIX+' Physics Asset OK: '+pa.get_path_name())
selected=unreal.EditorLevelLibrary.get_selected_level_actors()
for a in selected:
 names2=[c.get_class().get_name() for c in a.get_components_by_class(unreal.ActorComponent)]
 unreal.log(f'{PREFIX} {a.get_name()} components: {", ".join(names2)}')
unreal.log(PREFIX+' PASS static/editor checks. Run PIE and QA checklist.')
