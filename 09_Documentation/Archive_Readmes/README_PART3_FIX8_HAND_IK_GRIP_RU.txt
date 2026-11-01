IRONOATH v212 PART 3 — FIX8 / V187
HAND IK + WEAPON / TOOL GRIP

ДОБАВЛЕНО
- Right-primary equipment grip architecture;
- automatic left-hand secondary grip for Axe/Pickaxe/Spear;
- one-hand Knife/Sword modes;
- optional right-arm IK correction;
- world/component-space grip target API;
- elbow pole targets;
- recoil and tool-impact runtime offsets;
- plugin 1.6.0.

ПРАВИЛЬНАЯ СХЕМА
Предмет прикреплён к hand_r. На предмете Grip_L задаёт точку левой руки. Это предотвращает рассинхрон двух рук при Aim Offset, движении и recoil.

ПОРЯДОК В UE5.8
1) заменить plugin на V187 / 1.6.0 и пересобрать;
2) 00_PRECHECK_HAND_IK_V187_UE58.py;
3) подключить HAND_IK_ANIMGRAPH_CONTRACT_V187.json после V186 слоя;
4) поставить Grip_R / Grip_L на предметах;
5) Equipment BP вызывает SetHandGripMode + SetHandGripTargetsWorldSpace;
6) 01_VALIDATE_HAND_IK_V187_UE58.py;
7) PIE и ручная калибровка сокетов/локтей.

ВАЖНО
V187 не меняет skeleton topology. Готовые .uasset предметов в PART 3 отсутствуют, поэтому точное положение Grip_L нельзя честно зафиксировать вне UE и конкретного item mesh.
