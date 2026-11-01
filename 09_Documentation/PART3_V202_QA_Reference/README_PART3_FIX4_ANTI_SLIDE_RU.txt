IRONOATH v212 — PART 3 ANIMATION / FIX4 V183
FOOT LOCK / ANTI-SLIDE + PLAY-RATE CALIBRATION

FIX4 построен поверх FIX3/V182.

Добавлено:
- FootPlant_L / FootPlant_R curves для 15 core AnimationSequence;
- world-space фиксация опорной стопы по горизонтали;
- Left/RightFootLockAlpha и Left/RightFootLockOffset;
- LocomotionPlayRate для Walk/Run/Sprint/Crouch;
- StrideScaleSuggested для диагностики/будущего Stride Warping;
- hard limit коррекции 22 см;
- автоматический release foot lock в воздухе и при Turn-in-Place;
- UE5.8 precheck, curve writer и validator;
- IronOathAnimationRuntime v1.2.0.

Скелет Female B НЕ изменяется. ik_foot_l/r не добавляются.

Порядок запуска описан в:
02_Animation/22_Female_B_AntiSlide_Stride_V183/README_ANTI_SLIDE_V183_RU.txt

Важно: Python/C++ исходники статически проверены здесь, но финальная компиляция модуля и визуальный PIE QA выполняются только в Unreal Engine 5.8.
