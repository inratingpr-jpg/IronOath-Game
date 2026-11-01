IRONOATH V187 / UE5.8 — ПОРЯДОК

1. Заменить IronOathAnimationRuntime на V187 / 1.6.0 и пересобрать C++.
2. Запустить 00_PRECHECK_HAND_IK_V187_UE58.py.
3. В ABP_FemaleB подключить HAND_IK_ANIMGRAPH_CONTRACT_V187.json ПОСЛЕ V186 Aim/Look.
4. На предметах создать/проверить сокеты Grip_R и Grip_L.
5. В Equipment/Character BP при экипировке вызвать SetHandGripMode и передавать grip targets через SetHandGripTargetsWorldSpace.
6. Запустить 01_VALIDATE_HAND_IK_V187_UE58.py.
7. PIE: Knife -> Axe -> Pickaxe -> Spear; проверить idle/walk/run/sprint/aim/pivot.
8. Проверить TriggerUpperBodyRecoil и TriggerToolImpact.

Правая рука по умолчанию НЕ решается IK — она является владельцем прикреплённого предмета. Левая рука следует Grip_L у двухручного предмета.
