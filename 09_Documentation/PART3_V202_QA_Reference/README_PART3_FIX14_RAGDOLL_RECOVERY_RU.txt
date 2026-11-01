IronOath v212 PART 3 — FIX14 / V193
Knockdown + Ragdoll Recovery + Get-Up

База: FIX13 / V192.
Runtime: IronOathAnimationRuntime 1.12.0.

Добавлено:
- живой Knockdown отдельно от DeathRagdoll;
- server-authoritative settle detection по скорости pelvis;
- автоматический и ручной RequestRagdollRecovery;
- определение положения: Back / Front / LeftSide / RightSide;
- SavePoseSnapshot("IronOathRagdollPose") перед отключением физики;
- ground trace и перенос capsule к pelvis;
- 4 Get-Up Montage в Slot FullBodyRecovery;
- блокировка CharacterMovement до завершения Get-Up;
- смерть отменяет recovery и остаётся ragdoll;
- bridge-переменные в Female B AnimInstance для AnimGraph.

Get-Up sequences — технический scaffold. Их задача сейчас проверить pipeline и capsule/pose handoff.
