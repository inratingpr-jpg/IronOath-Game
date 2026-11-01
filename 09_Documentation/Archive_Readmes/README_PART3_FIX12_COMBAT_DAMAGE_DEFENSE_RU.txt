IronOath v212 PART 3 — FIX12 / V191
Combat Damage + Health + Block + Parry + Armor

Основа: FIX11 / V190.
Runtime: IronOathAnimationRuntime 1.10.0.

FIX12 переводит уже готовое обнаружение попадания V190 в полноценный gameplay damage layer.
Цель может быть игроком, NPC или животным — достаточно IronOathHealthDefenseComponent.

Главное:
- server-authoritative damage;
- replicated Health/Stamina/Poise;
- armor zones по BoneName;
- directional block/parry;
- guard break / poise break;
- death state;
- стартовые, полностью редактируемые профили урона для 15 действий V189/V190.

Финальные death/hit reaction animations, AI defense и equipment armor binding — следующие слои, а не скрытые заглушки V191.
