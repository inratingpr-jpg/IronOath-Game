IRONOATH v183 — FEMALE B FOOT LOCK / ANTI-SLIDE + PLAY-RATE CALIBRATION

База: FIX3/V182. Скелет не изменяется.

Что делает V183:
- добавляет FootPlant_L / FootPlant_R curves к core locomotion;
- runtime читает curves и фиксирует опорную стопу в world space по X/Y;
- FIX3 по-прежнему отвечает за Z, pelvis и наклон стопы;
- добавляет LocomotionPlayRate для согласования цикла шага с CharacterMovement;
- добавляет StrideScaleSuggested как диагностическое значение для будущего Stride Warping;
- снимает foot lock на прыжке и turn-in-place;
- ограничивает максимальную горизонтальную коррекцию 22 см, чтобы исключить резкий snap.

Порядок UE5.8:
1. Закрыть Editor и заменить IronOathAnimationRuntime на PluginSource из V183.
2. Пересобрать проект.
3. Запустить 00_PRECHECK_ANTI_SLIDE_V183_UE58.py.
4. Запустить 01_ADD_FOOT_PLANT_CURVES_V183_UE58.py.
5. В ABP_FemaleB: Play Rate Grounded/Sprint/Crouch = LocomotionPlayRate. Jump/Fall/Land/Turn оставить 1.0.
6. В CR_FemaleB_FootIK после базового FIX3 добавить горизонтальные Left/RightFootLockOffset * соответствующий Alpha к эффекторам ног.
7. Запустить 02_VALIDATE_ANTI_SLIDE_V183_UE58.py.
8. PIE: walk 170, run 380, sprint 600, crouch 150 см/с. Проверить дрейф опорной стопы.

Почему без автоматического Stride Warping прямо сейчас:
текущий IronOath Female B намеренно не имеет постоянных ik_foot_l/r bones. UE5.8 Stride Warping рассчитан на корректно заданные IK/FK foot definitions. V183 поэтому сначала решает anti-slide без изменения топологии скелета.
