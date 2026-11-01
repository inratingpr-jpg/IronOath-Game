IRONOATH v180 — FEMALE B REAL CORE LOCOMOTION / UE 5.8

Это исправление PART 3 поверх исторического v179. V179 не удалён.

Что исправлено:
1. Исправлена длительность процедурно создаваемых UAnimSequence: frames теперь означает реальную длительность в кадрах, а генератор пишет endpoint sample (frames+1 ключей).
2. Добавлен A_FemaleB_Land_Hard — он уже требовался контрактом AnimBP v120, но отсутствовал в v179.
3. Расширены реальные bone tracks: neck/head, hands, ball_l/ball_r. Для шага добавлен простой toe/ball roll.
4. IK Rig chain coverage синхронизирован с v143: clavicles + fingers добавлены к базовым chains.
5. Для UE 5.8 сначала используется IKRetargetBatchOperation.run_batch_retarget; старый duplicate_and_retarget оставлен только fallback.
6. QA теперь проверяет не только наличие assets, но и длительность, число tracks и Skeleton Female B.

Порядок в Unreal Engine 5.8:
0. Female B должна быть импортирована в /Game/IronOath/Characters/Female/SKM_IronOath_Female_B
1. Включить Python Editor Script Plugin и IK Rig.
2. Запустить 00_PRECHECK_FEMALE_B_ANIMATION_V180_UE58.py
3. Запустить 01_BUILD_REAL_ANIMSEQUENCES_V180_UE58.py
4. Запустить 02_VALIDATE_REAL_ANIMSEQUENCES_V180_UE58.py
5. После PASS открыть минимум Walk/Run/Sprint/Crouch/Land Hard и визуально проверить стопы, колени, плечи и переходы.

Важно:
- В архиве нет готовых .uasset: они создаются только внутри Unreal Editor.
- Core locomotion остаётся IN-PLACE; движение капсулы делает CharacterMovement.
- Combat/Traversal/Swimming/Social и прочие 954 states пока остаются контрактами/реестрами, а не 954 реальными клипами.
