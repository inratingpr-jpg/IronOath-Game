IRONOATH V198 / FIX19 — ПОРЯДОК В UE5.8

1. Установить PluginSource как актуальный IronOathAnimationRuntime 1.17.0.
2. Скомпилировать проект.
3. Добавить IronOathAgilityComponent персонажу Female B.
4. Запустить 00_PRECHECK_AGILITY_V198_UE58.py.
5. Запустить 01_BUILD_AGILITY_ANIMS_V198_UE58.py.
6. Запустить 02_CREATE_AGILITY_MONTAGES_V198_UE58.py.
7. В AnimGraph добавить FullBodyAgility выше Ground Locomotion, но ниже Death/Ragdoll/Traversal.
8. SprintVault остаётся типом Traversal и использует FullBodyTraversal.
9. Input: TrySprintVault / TrySlide / TryDiveRoll / TryContextAgility.
10. Запустить 03_VALIDATE_AGILITY_V198_UE58.py и проверить PIE + multiplayer.
