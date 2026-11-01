IronOath PART 3 / FIX15 / V194 — Fall Damage + Lethal Fall

Порядок в UE 5.8:
1. Заменить plugin IronOathAnimationRuntime на V194 / 1.13.0 и собрать проект.
2. Добавить IronOathFallDamageComponent персонажу (рядом с HealthDefense + HitReaction).
3. 00_PRECHECK_FALL_DAMAGE_V194_UE58.py
4. 01_BUILD_FALL_IMPACT_ANIMS_V194_UE58.py
5. 02_CREATE_FALL_MONTAGES_V194_UE58.py
6. В ABP_FemaleB добавить Slot FullBodyLanding над базовой locomotion, ниже/с понятным приоритетом относительно Death/Ragdoll.
7. 03_VALIDATE_FALL_DAMAGE_V194_UE58.py
8. PIE: проверить 5 классов падения и сетевой authority.

Правило пользователя зафиксировано:
- очень высокое падение = МГНОВЕННАЯ СМЕРТЬ;
- после lethal fall сразу Death Ragdoll;
- recovery/get-up для lethal fall запрещён.

Стартовые пороги V194 (настраиваемые в компоненте):
- Hard Landing: 900 cm/s;
- Damage starts: 1050 cm/s;
- Roll band: 1100..1500 cm/s при horizontal >=260 cm/s;
- Knockdown: 1650 cm/s;
- Lethal: >=2500 cm/s И падение >=2200 cm.

Scaffold landing-анимации технические, их позже можно заменить Blender/mocap без изменения runtime.
