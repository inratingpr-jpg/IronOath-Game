V189 UE5.8 RUN ORDER
1) Скопировать/заменить IronOathAnimationRuntime 1.8.0 в Plugins и пересобрать C++.
2) 00_PRECHECK_COMBAT_TOOLS_V189_UE58.py
3) 01_BUILD_COMBAT_TOOL_ANIMS_V189_UE58.py
4) 02_CREATE_COMBAT_MONTAGES_V189_UE58.py
5) 03_ADD_COMBAT_NOTIFIES_V189_UE58.py
6) В Skeleton/AnimBP создать Slot UpperBodyCombat и провести через Layered Blend Per Bone от spine_01.
7) 04_VALIDATE_COMBAT_TOOLS_V189_UE58.py
8) PIE: BeginCombatAction перед Play Montage; weapon trace разрешён только при bHitWindowOpen.
