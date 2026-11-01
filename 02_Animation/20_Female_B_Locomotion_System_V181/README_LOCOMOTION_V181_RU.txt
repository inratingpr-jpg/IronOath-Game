IronOath v212 PART 3 — FIX2 / V181 Female B Locomotion System (UE 5.8)

ЧТО ДОБАВЛЕНО
1. Автоматическое создание 2D Blend Space BS_FemaleB_Grounded.
2. Автоматическое создание 1D Blend Space BS_FemaleB_Crouch.
3. Автоматическое создание ABP_FemaleB (shell) с нужными locomotion-переменными.
4. Точная схема LocomotionSM: Grounded / Sprint / Crouch / JumpStart / FallLoop / LandSoft / LandHard / Turn L/R.
5. Опциональный C++ plugin IronOathAnimationRuntime: UIronOathFemaleBAnimInstance автоматически рассчитывает Speed, Direction, VerticalSpeed, Acceleration, InAir, Crouch, Sprint, landing и turn-in-place flags.
6. QA-скрипт для проверки assets и skeleton binding.

ПОРЯДОК В UE 5.8
A) Сначала выполнить V180 scripts и убедиться, что 15 RealCore AnimSequence существуют.
B) Запустить 00_PRECHECK_LOCOMOTION_V181_UE58.py.
C) Запустить 01_CREATE_BLENDSPACES_V181_UE58.py.
D) Запустить 02_CREATE_ANIMBLUEPRINT_SHELL_V181_UE58.py.
E) Для автоматического обновления переменных скопировать PluginSource/IronOathAnimationRuntime в <YourProject>/Plugins/, перезапустить Editor и пересобрать C++. После этого повторно запустить 02_CREATE... — скрипт сможет создать ABP с native parent.
F) В ABP_FemaleB собрать LocomotionSM строго по LOCOMOTION_STATE_MACHINE_CONTRACT_V181.json.
G) Запустить 03_VALIDATE_LOCOMOTION_V181_UE58.py.
H) Выбрать Female B в Level Editor и запустить 04_APPLY_ABP_TO_SELECTED_FEMALE_B_V181_UE58.py, затем проверить PIE.

ВАЖНО
Этот архив не содержит сгенерированных .uasset, потому что .uasset создаёт сам Unreal Editor. Python-скрипты создают реальные BlendSpace/AnimBlueprint assets внутри открытого UE5.8 project.
State Machine graph не подделывается бинарно вне UE: контракт подготовлен, а validation покажет его наличие/отсутствие.
