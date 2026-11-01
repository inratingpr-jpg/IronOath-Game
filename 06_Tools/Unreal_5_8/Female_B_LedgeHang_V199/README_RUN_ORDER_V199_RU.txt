V199 UE5.8 порядок:
1) Скопировать PluginSource в Plugins/IronOathAnimationRuntime и пересобрать проект.
2) Добавить IronOathLedgeComponent персонажу.
3) 00_PRECHECK_LEDGE_V199_UE58.py
4) 01_BUILD_LEDGE_ANIMS_V199_UE58.py
5) 02_CREATE_LEDGE_BLENDSPACE_V199_UE58.py
6) 03_CREATE_LEDGE_MONTAGES_V199_UE58.py
7) AnimBP: Ledge full-body branch выше Traversal/Agility/Ladder/Swimming. Hang/Shimmy = BS_FemaleB_LedgeShimmy_V199(LedgeShimmyInput). IK targets = V199 bridge.
8) Добавить Slot FullBodyLedge. Production ClimbUp: root-motion Montage + Motion Warping target LedgeClimbEnd.
9) Input: TryGrabLedge / SetShimmyInput / TryClimbUp / DropFromLedge.
10) 04_VALIDATE_LEDGE_V199_UE58.py и PIE/multiplayer тест.
