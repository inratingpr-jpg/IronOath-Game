IronOath V192 / UE5.8 — порядок

1. Заменить текущий IronOathAnimationRuntime на PluginSource/IronOathAnimationRuntime V1.11.0 и собрать проект.
2. 00_PRECHECK_HIT_REACTION_RAGDOLL_V192_UE58.py
3. 01_BUILD_HIT_REACTION_ANIMS_V192_UE58.py
4. 02_CREATE_HIT_REACTION_MONTAGES_V192_UE58.py
5. В ABP_FemaleB добавить FullBodyReaction Slot в full-body ветку.
6. На combat Actor добавить IronOathHitReactionComponent. Для цели остаётся HealthDefenseComponent V191.
7. 03_VALIDATE_HIT_REACTION_RAGDOLL_V192_UE58.py
8. PIE: Light/Heavy/GuardBreak/PoiseBreak/Parry/Knockback/Death.
9. Multiplayer PIE: server + client, проверить одинаковый reaction state и переход в ragdoll.

Physics Asset обязателен для ragdoll. Partial physics по попаданию оставлен OFF до ручной настройки Physics Asset.
