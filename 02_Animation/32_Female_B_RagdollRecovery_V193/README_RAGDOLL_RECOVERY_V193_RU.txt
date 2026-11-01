FIX14 / V193 переводит V192 ragdoll из «только смерть» в полноценный живой knockdown/recovery.

Главные этапы:
Ragdoll -> проверка скорости pelvis -> определение Back/Front/Left/Right -> ground trace ->
SavePoseSnapshot -> выключение физики -> перенос capsule к pelvis -> FullBodyRecovery montage -> Walking.

Pose Snapshot нужен для сохранения фактической физической позы в момент выхода из ragdoll.
4 Get-Up клипа внутри V193 являются техническими scaffold-анимациями; после проверки механики их можно заменить качественными mocap/Blender-анимациями без изменения runtime API.
