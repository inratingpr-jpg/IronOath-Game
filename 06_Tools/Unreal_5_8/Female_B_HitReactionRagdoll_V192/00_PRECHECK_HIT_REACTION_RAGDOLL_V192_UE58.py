import unreal
PREFIX='[IronOath V192 PRECHECK]'
engine=unreal.SystemLibrary.get_engine_version()
unreal.log(f'{PREFIX} Engine: {engine}')
if not engine.startswith('5.8'): unreal.log_warning(f'{PREFIX} Expected UE 5.8, got {engine}')
classes=['/Script/IronOathAnimationRuntime.IronOathHitReactionComponent','/Script/IronOathAnimationRuntime.IronOathCombatDamageComponent','/Script/IronOathAnimationRuntime.IronOathHealthDefenseComponent']
for path in classes:
    if unreal.load_class(None,path) is None: raise RuntimeError(f'Missing {path}. Compile IronOathAnimationRuntime 1.11.0 first.')
mesh=unreal.load_asset('/Game/IronOath/Characters/Female/SKM_IronOath_Female_B')
if not mesh: raise RuntimeError('Female B mesh missing')
pa=mesh.get_editor_property('physics_asset')
if pa: unreal.log(f'{PREFIX} Physics Asset: {pa.get_path_name()}')
else: unreal.log_warning(f'{PREFIX} Female B has NO Physics Asset. Montages can work; ragdoll cannot.')
unreal.log(f'{PREFIX} PASS')
