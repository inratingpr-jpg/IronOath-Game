IRONOATH v212 — PART 3 ANIMATION UE5 — FIX5 / V184

Это полный PART 3 поверх FIX4/V183.
Добавлены Start/Stop/Pivot transition assets, directional BlendSpaces и runtime detection.
Скелет Female B не менялся.

UE5.8: сначала заменить PluginSource/IronOathAnimationRuntime из Female_B_DirectionalTransitions_V184, собрать проект, затем выполнить Python scripts 00 -> 01 -> 02, подключить 3 transition state по JSON contract и запустить 03_VALIDATE.

Distance Matching: stop clips получают DistanceToStop curve. Для точной остановки используйте StopDistancePredicted как DistanceToTarget. Простой fallback — BS_FemaleB_Stop_Directional.
