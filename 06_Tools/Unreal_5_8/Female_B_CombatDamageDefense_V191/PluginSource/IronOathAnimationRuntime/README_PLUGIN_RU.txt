IronOath Animation Runtime 1.10.0 / V191

Добавлено поверх V190:
- UIronOathCombatDamageComponent: server-authoritative resolver удара из OnCombatHitConfirmed.
- UIronOathHealthDefenseComponent: Health/Stamina/Poise, armor zones, block, parry, guard break, poise break, death.
- Репликация vitals/defense state.
- Один компонент цели подходит игрокам, NPC и животным.
- UAnimNotifyState_IronOathParryWindow для точных parry-окон в будущих defensive montage.

Урон НЕ находится в AnimNotify и НЕ вызывается напрямую WeaponTrace. V190 trace -> Combo hit event -> V191 damage resolver -> target HealthDefense.
Это сохраняет сетевую ответственность на server/gameplay layer.
