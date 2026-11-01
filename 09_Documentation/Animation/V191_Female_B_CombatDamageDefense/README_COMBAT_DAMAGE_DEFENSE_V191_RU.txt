IronOath V191 — Combat Damage / Health / Block / Parry / Armor

V191 подключается ПОСЛЕ V190 Weapon Trace/Combo.

Цепочка:
Weapon Sweep -> OnCombatHitConfirmed -> CombatDamageComponent -> HealthDefenseComponent.

На атакующем:
1) IronOathWeaponTraceComponent
2) IronOathCombatComboComponent
3) IronOathCombatDamageComponent

На игроке/NPC/животном, который может получать урон:
- IronOathHealthDefenseComponent

HealthDefense содержит:
- Health
- Stamina
- Poise
- Block
- Parry Window
- Guard Break
- Poise Break
- Armor Head/Torso/Arms/Legs
- Dead state

ВАЖНО: цифры DAMAGE_PROFILE_MATRIX_V191 — стартовый баланс для тестирования, не финальный баланс IronOath.
Armor по умолчанию 0. Его позже заполняет equipment/armor system.

Block:
- вызывай RequestSetBlocking(true/false) для player input.
- функция сама отправляет server RPC, если вызвана owning client.

Parry:
- точное окно открывает IronOath Parry Window Notify State в defensive montage.
- authoritative montage/logic должны исполняться на server.

Replication:
- компонент реплицирует vitals/state, но Actor-владелец также должен иметь Replicates=true.
