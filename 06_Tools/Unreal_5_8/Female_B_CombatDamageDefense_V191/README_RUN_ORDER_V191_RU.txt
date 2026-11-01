IronOath V191 / UE 5.8 — порядок запуска

1. Заменить текущий IronOathAnimationRuntime на PluginSource/IronOathAnimationRuntime из V191.
2. Regenerate project files при необходимости и собрать C++ проект.
3. В UE включить plugin и перезапустить Editor.
4. Запустить 00_PRECHECK_COMBAT_DAMAGE_DEFENSE_V191_UE58.py.
5. На атакующий Character/Pawn добавить IronOathCombatDamageComponent (V190 Trace + Combo уже должны быть там).
6. На каждого damageable player/NPC/animal добавить IronOathHealthDefenseComponent.
7. Для player input блока использовать RequestSetBlocking(true/false).
8. В defensive/parry montage поставить IronOath Parry Window Notify State только на реальное окно парирования.
9. Запустить 01_VALIDATE_COMBAT_DAMAGE_DEFENSE_V191_UE58.py.
10. PIE: проверить front/rear block, parry, armor, guard break, poise break, death.
11. Затем обязательно network PIE/dedicated server test.

Не включать ApplyDamage отдельно поверх V191 без осознанной интеграции — иначе можно получить двойной урон.
