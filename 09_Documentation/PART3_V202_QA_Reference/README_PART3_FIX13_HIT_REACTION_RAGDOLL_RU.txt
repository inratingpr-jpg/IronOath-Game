IronOath v212 PART 3 — FIX13 / V192
Hit Reactions + Stagger + Knockback + Death + Ragdoll

Основа: FIX12/V191. Runtime: IronOathAnimationRuntime 1.11.0.

V192 подключает реакцию к результату V191, не меняя расчёт damage.
- directional light/heavy hit reactions;
- guard break / poise break;
- parried stagger на атакующем;
- server-authoritative knockback;
- death montage -> Physics Asset ragdoll;
- generic component подходит игрокам/NPC/животным, но для другого скелета нужны свои montages/Physics Asset.

15 procedural Female B sequences/montages — тестовый production scaffold, а не финальный mocap.
Скелет Female B не изменён.
