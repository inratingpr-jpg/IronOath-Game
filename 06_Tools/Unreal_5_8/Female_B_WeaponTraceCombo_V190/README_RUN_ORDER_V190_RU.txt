IronOath V190 / UE5.8 — порядок

1. Заменить/скопировать plugin IronOathAnimationRuntime 1.9.0 в проект.
2. Пересобрать C++ проект и открыть UE5.8.
3. Запустить 00_PRECHECK_WEAPON_TRACE_COMBO_V190_UE58.py.
4. На Character добавить IronOathWeaponTraceComponent и IronOathCombatComboComponent.
5. На mesh каждого оружия создать sockets Trace_Base и Trace_Tip. Grip_R/Grip_L из V187 оставить.
6. При экипировке вызвать SetWeaponSource(WeaponMesh) и SetCombatWeaponMode(...).
7. Input Light -> RequestLightAttack; Heavy -> RequestHeavyAttack.
8. Gameplay/server подписать OnWeaponTraceHit или OnCombatHitConfirmed и там делать damage/block/resource logic.
9. Запустить 01_VALIDATE_WEAPON_TRACE_COMBO_V190_UE58.py.
10. PIE желательно Listen Server + client: проверить authority-only и отсутствие duplicate hit за swing.

Damage намеренно НЕ вызывается из анимации.
