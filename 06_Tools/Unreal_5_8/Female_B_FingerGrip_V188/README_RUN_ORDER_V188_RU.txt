IRONOATH V188 / UE5.8 — ПОРЯДОК

1. Заменить IronOathAnimationRuntime на V188 / 1.7.0 и пересобрать C++.
2. Запустить 00_PRECHECK_FINGER_GRIP_V188_UE58.py.
3. В Control Rig создать/проверить слой пальцев для 30 bones по FINGER_GRIP_ANIMGRAPH_CONTRACT_V188.json.
4. Один раз откалибровать локальные axes сгиба/spread по FINGER_BONE_CALIBRATION_V188.json.
5. Поставить V188 Finger Control Rig ПОСЛЕ V187 Hand IK.
6. Запустить 01_VALIDATE_FINGER_GRIP_V188_UE58.py.
7. PIE: None -> Knife -> Sword -> Axe -> Pickaxe -> Spear.
8. Проверить ручные SetFingerPose(Fist/OpenPalm/PointIndex) и ClearFingerPoseOverride.

Ноги, pelvis, Aim Offset и Hand IK V187 не менять.
