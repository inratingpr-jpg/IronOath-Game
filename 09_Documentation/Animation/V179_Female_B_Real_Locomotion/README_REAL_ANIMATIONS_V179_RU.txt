IRONOATH v179 — FEMALE B REAL LOCOMOTION ANIMATIONS

Цель версии: создать НЕ контракты, а реальные Unreal UAnimSequence assets.

Порядок:
1. Female B должна быть импортирована как /Game/IronOath/Characters/Female/SKM_IronOath_Female_B
2. В Unreal Engine 5.8 запустить:
   06_Tools/Unreal_5_8/Female_B_RealAnimations_V179/01_BUILD_REAL_ANIMSEQUENCES_V179_UE58.py
3. Скрипт сначала ищет реальные Manny AnimationSequence и ретаргетит найденные.
4. Для отсутствующих состояний он создаёт UAnimSequence непосредственно на Skeleton Female B и пишет реальный bone-track key data через AnimationDataController.
5. Запустить 02_VALIDATE_REAL_ANIMSEQUENCES_V179_UE58.py.

Создаётся 14 клипов:
Idle, Walk Fwd/Back, Run, Sprint, Strafe L/R, Jump Start, Fall, Land, Crouch Idle/Walk, Turn L/R 90.

Важно: начальный пакет IN-PLACE. Перемещение капсулы остаётся CharacterMovement-driven. Это осознанно — сначала проверяем ноги, скольжение, IK и переходы. Root Motion можно включать после визуального QA.
