IronOathAnimationRuntime 1.12.0 / V193

Содержит все runtime-возможности V192 плюс:
- TriggerKnockdown
- RequestRagdollRecovery
- server settle detection
- Back/Front/Left/Right get-up orientation
- SavePoseSnapshot("IronOathRagdollPose")
- capsule alignment to pelvis + ground
- FullBodyRecovery montage handoff
- death-ragdoll recovery lockout
- AnimInstance bridge: bRagdollPhysicsActive / bRagdollRecoveryActive / GetUpOrientationIndex

Скелет Female B не меняется.
Physics Asset обязателен.
Финальная проверка C++ возможна только сборкой UE5.8 проекта.
