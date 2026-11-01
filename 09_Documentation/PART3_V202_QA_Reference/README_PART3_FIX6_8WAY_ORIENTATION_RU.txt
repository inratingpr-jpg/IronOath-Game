IRONOATH v212 PART 3 — FIX6 / V185
8-WAY DIRECTIONAL LOCOMOTION + ORIENTATION WARP READY

ЧТО ДОБАВЛЕНО
- полноценная 8-направленная сетка движения: F / FR / R / BR / B / BL / L / FL;
- новые циклы для диагоналей и высокоскоростных боковых/задних направлений;
- новый BS_FemaleB_8Way (Direction -180..180, Speed 0..600);
- runtime: DirectionalBlendAngle, DirectionalWarpAngle, Warp Alpha, OctantDirection;
- компенсация таза/трёх spine-костей для directional warp без изменения root;
- небольшой directional lean;
- совместимость с V182 Foot IK, V183 Anti-Slide/Foot Lock и V184 Start/Stop/Pivot.

ВАЖНО ПО UE5.8 ORIENTATION WARPING
Штатный узел Epic Orientation Warping в этом FIX не включается автоматически. Текущий Female B skeleton имеет foot_l/foot_r, но не имеет отдельного ik_foot_root/ik_foot_l/ik_foot_r. Добавлять их сейчас означало бы менять топологию скелета и рисковать ретаргетом. Поэтому V185 даёт безопасный 8-way fallback и runtime-переменные, а native node оставлен как следующий upgrade после отдельной миграции IK helper bones.

ПОРЯДОК В UE5.8
1) заменить plugin на версию V185 / 1.4.0 и пересобрать;
2) 00_PRECHECK_8WAY_V185_UE58.py;
3) 01_BUILD_8WAY_LOCOMOTION_V185_UE58.py;
4) 02_CREATE_8WAY_BLENDSPACE_V185_UE58.py;
5) в Grounded state заменить старый steady-state Blend Space на BS_FemaleB_8Way;
6) при желании подключить fallback yaw compensation по 8WAY_ANIMGRAPH_CONTRACT_V185.json;
7) 03_VALIDATE_8WAY_V185_UE58.py;
8) проверить PIE: 8 направлений, walk/run/sprint, старт/стоп/pivot, склоны.
