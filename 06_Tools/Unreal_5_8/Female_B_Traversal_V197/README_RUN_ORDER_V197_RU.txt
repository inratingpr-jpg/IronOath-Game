IRONOATH V197 — ПОРЯДОК
1. Заменить plugin на PluginSource V197 / 1.16.0 и скомпилировать UE5.8 проект.
2. Добавить IronOathTraversalComponent персонажу.
3. Запустить 00_PRECHECK_TRAVERSAL_V197_UE58.py.
4. Запустить 01_BUILD_TRAVERSAL_ANIMS_V197_UE58.py.
5. Запустить 02_CREATE_TRAVERSAL_MONTAGES_V197_UE58.py.
6. В AnimBP добавить FullBodyTraversal branch выше Climbing/Swimming.
7. На input Interact/Jump-Context вызвать TryTraversal().
8. Запустить 03_VALIDATE_TRAVERSAL_V197_UE58.py и PIE.

Для production root-motion: включить Motion Warping plugin, добавить Motion Warping windows и Warp Targets TraversalTop/TraversalEnd, затем отключить bUseProceduralTraversalMotion.
