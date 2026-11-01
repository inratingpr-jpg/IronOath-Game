import unreal

PREFIX='[IronOath V191 PRECHECK]'
engine = unreal.SystemLibrary.get_engine_version()
unreal.log(f'{PREFIX} Engine: {engine}')
if not engine.startswith('5.8'):
    unreal.log_warning(f'{PREFIX} Expected UE 5.8, got {engine}')

classes = [
    '/Script/IronOathAnimationRuntime.IronOathCombatDamageComponent',
    '/Script/IronOathAnimationRuntime.IronOathHealthDefenseComponent',
    '/Script/IronOathAnimationRuntime.AnimNotifyState_IronOathParryWindow',
    '/Script/IronOathAnimationRuntime.IronOathCombatComboComponent',
    '/Script/IronOathAnimationRuntime.IronOathWeaponTraceComponent',
]
ok=True
for path in classes:
    cls=unreal.load_class(None,path)
    if cls:
        unreal.log(f'{PREFIX} OK {path}')
    else:
        ok=False
        unreal.log_error(f'{PREFIX} MISSING {path}')
if not ok:
    raise RuntimeError('V191 plugin classes missing. Compile/enable IronOathAnimationRuntime 1.10.0 first.')
unreal.log(f'{PREFIX} PASS')
