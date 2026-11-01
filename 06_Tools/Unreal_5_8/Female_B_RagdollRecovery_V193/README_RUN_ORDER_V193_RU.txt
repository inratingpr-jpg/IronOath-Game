IronOath PART 3 / FIX14 / V193 — Ragdoll Recovery

Порядок в UE 5.8:
1. Заменить plugin IronOathAnimationRuntime на V193 / 1.12.0 и собрать проект.
2. 00_PRECHECK_RAGDOLL_RECOVERY_V193_UE58.py
3. 01_BUILD_GETUP_ANIMS_V193_UE58.py
4. 02_CREATE_GETUP_MONTAGES_V193_UE58.py
5. В ABP_FemaleB добавить Pose Snapshot с именем IronOathRagdollPose.
6. Добавить Slot FullBodyRecovery и использовать bRagdollRecoveryActive как управляющий флаг.
7. 03_VALIDATE_RAGDOLL_RECOVERY_V193_UE58.py
8. PIE: TriggerKnockdown -> дождаться успокоения -> Get-Up -> locomotion.

Важно:
- Get-Up анимации V193 — технический scaffold, не финальный mocap.
- Смерть не восстанавливается из ragdoll.
- Recovery запускается только для живого Knockdown и только если под pelvis найден грунт.
- Capsule переносится к pelvis по X/Y и ставится на найденную поверхность по Z.
- Точный стартовый ragdoll-поз сохраняется через AnimInstance.SavePoseSnapshot("IronOathRagdollPose").
