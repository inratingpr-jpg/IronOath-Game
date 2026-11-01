IRONOATH v212 PART 3 — FIX7 / V186
UPPER BODY + AIM OFFSET + PASSIVE CAMERA LOOK

ДОБАВЛЕНО
- 9 Mesh Space additive aim poses;
- AO_FemaleB_UpperBody_V186 (Yaw -90..90 / Pitch -60..60);
- passive camera look для spine/neck/head;
- runtime bAimModeRequested;
- ограничение upper-body yaw при walk/run/sprint и переходах;
- Layered Blend Per Bone contract от spine_01, чтобы ноги не затрагивались;
- runtime plugin 1.5.0.

ПОРЯДОК В UE5.8
1) заменить plugin на V186 / 1.5.0 и пересобрать;
2) 00_PRECHECK_UPPER_BODY_V186_UE58.py;
3) 01_BUILD_AIM_POSES_V186_UE58.py;
4) 02_CREATE_AIM_OFFSET_V186_UE58.py;
5) подключить UPPER_BODY_ANIMGRAPH_CONTRACT_V186.json в ABP_FemaleB;
6) 03_VALIDATE_UPPER_BODY_V186_UE58.py;
7) PIE: idle look, aim mode, walk/run/sprint/pivot.

ВАЖНО
V186 не меняет skeleton topology. Weapon hand IK/recoil остаются следующим этапом.
