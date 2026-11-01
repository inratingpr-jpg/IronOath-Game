IRONOATH V185 / UE5.8 — RUN ORDER

1. Закрыть UE. Заменить Plugins/IronOathAnimationRuntime версией из PluginSource и собрать проект.
2. В Unreal Python выполнить 00_PRECHECK_8WAY_V185_UE58.py
3. Выполнить 01_BUILD_8WAY_LOCOMOTION_V185_UE58.py
4. Выполнить 02_CREATE_8WAY_BLENDSPACE_V185_UE58.py
5. В ABP_FemaleB Grounded заменить steady-state BS на BS_FemaleB_8Way. X=DirectionalBlendAngle, Y=Speed, PlayRate=LocomotionPlayRate.
6. Start/Stop/Pivot V184 оставить более высоким приоритетом, чем Grounded.
7. Если подключаешь directional-warp fallback: pelvis + spine_01..03 применять по 8WAY_ANIMGRAPH_CONTRACT_V185.json ДО V183/V182 foot stages.
8. Выполнить 03_VALIDATE_8WAY_V185_UE58.py
9. PIE: пройти все 8 направлений на walk/run/sprint и отдельно Start/Stop/Pivot.

Не добавляй ik_foot bones вручную в этот FIX. Native Orientation Warping — отдельная миграция после проверки V185.
