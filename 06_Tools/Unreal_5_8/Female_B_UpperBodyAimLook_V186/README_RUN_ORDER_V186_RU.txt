IRONOATH V186 / UE5.8 — ПОРЯДОК

1. Заменить IronOathAnimationRuntime на V186 (VersionName 1.5.0) и пересобрать C++.
2. Запустить 00_PRECHECK_UPPER_BODY_V186_UE58.py.
3. Запустить 01_BUILD_AIM_POSES_V186_UE58.py.
4. Запустить 02_CREATE_AIM_OFFSET_V186_UE58.py.
5. Подключить UPPER_BODY_ANIMGRAPH_CONTRACT_V186.json в ABP_FemaleB.
6. Запустить 03_VALIDATE_UPPER_BODY_V186_UE58.py.
7. PIE: passive camera look, затем bAimModeRequested=true, затем walk/run/sprint/pivot.

Не удалять V182/V183/V184/V185 логику. V186 — верхний слой начиная с spine_01.
