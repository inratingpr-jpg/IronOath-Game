import unreal

PREFIX='[IronOath V191 VALIDATE]'
required = {
    'Damage':'/Script/IronOathAnimationRuntime.IronOathCombatDamageComponent',
    'HealthDefense':'/Script/IronOathAnimationRuntime.IronOathHealthDefenseComponent',
    'ParryNotify':'/Script/IronOathAnimationRuntime.AnimNotifyState_IronOathParryWindow',
}
failed=[]
for label,path in required.items():
    cls=unreal.load_class(None,path)
    if cls is None:
        failed.append(label)
        unreal.log_error(f'{PREFIX} {label}: class not loaded')
    else:
        unreal.log(f'{PREFIX} {label}: OK')

selected = unreal.EditorLevelLibrary.get_selected_level_actors()
if selected:
    unreal.log(f'{PREFIX} Selected actors: {len(selected)}')
    for actor in selected:
        names=[c.get_class().get_name() for c in actor.get_components_by_class(unreal.ActorComponent)]
        unreal.log(f'{PREFIX} {actor.get_name()} components: {", ".join(names)}')
else:
    unreal.log_warning(f'{PREFIX} No selected actor. Class validation only.')

if failed:
    raise RuntimeError('V191 validation failed: '+', '.join(failed))
unreal.log(f'{PREFIX} PASS. Run PIE/network QA from COMBAT_DAMAGE_DEFENSE_QA_CHECKLIST_V191.json')
