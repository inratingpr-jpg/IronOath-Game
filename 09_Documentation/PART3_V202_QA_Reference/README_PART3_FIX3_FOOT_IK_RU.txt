IRONOATH v212 — PART 3 ANIMATION UE5 — FIX3 / V182 FOOT IK

FIX3 добавляет реальную runtime-основу Foot IK поверх FIX2/V181.

Что добавлено:
- трассировка земли отдельно под foot_l и foot_r в UIronOathFemaleBAnimInstance;
- сглаженные смещения стоп по Z;
- сглаженная ориентация стоп по нормали поверхности;
- компенсация pelvis по более низкой стопе;
- автоматическое выключение IK в воздухе;
- коэффициент FootIKAlpha для плавного включения/выключения;
- данные для склонов, камней и ступеней;
- Control Rig shell CR_FemaleB_FootIK для текущего Female B skeleton;
- точный контракт подключения Control Rig/AnimGraph;
- QA-скрипты UE5.8.

ВАЖНО:
Текущий production skeleton Female B не содержит ik_foot_l / ik_foot_r / ik_foot_root. Поэтому FIX3 НЕ меняет topology и не добавляет фиктивные кости автоматически. Он продолжает существующий IronOath v134/v143 подход: foot_l / foot_r + pelvis + Control Rig effectors.

Порядок в UE 5.8:
1) Установить/обновить PluginSource/IronOathAnimationRuntime из папки V182 в <Project>/Plugins/.
2) Пересобрать проект/плагин и перезапустить Unreal Editor.
3) Запустить 00_PRECHECK_FOOT_IK_V182_UE58.py.
4) Запустить 01_CREATE_CONTROL_RIG_SHELL_V182_UE58.py.
5) Открыть контракт 02_Animation/21_Female_B_FootIK_System_V182/FOOT_IK_ANIMGRAPH_CONTRACT_V182.json и подключить CR_FemaleB_FootIK в ABP_FemaleB после LocomotionSM.
6) Запустить 02_VALIDATE_FOOT_IK_V182_UE58.py.
7) PIE: проверить ровную поверхность, склон, ступень/камень, crouch, run/sprint, jump/land.

Следующий этап после проверки FIX3: FIX4 — foot locking / anti-slide + stride calibration по фактическим скоростям CharacterMovement.
