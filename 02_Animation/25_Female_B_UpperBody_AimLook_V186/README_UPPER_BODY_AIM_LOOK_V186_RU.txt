IRONOATH V186 — UPPER BODY / AIM OFFSET / LOOK SYSTEM

V186 накладывается поверх V185 locomotion и не меняет скелет.

Два режима:
1. Passive Look — камера мягко ведёт spine/neck/head в ограниченном диапазоне.
2. Aim Mode — при bAimModeRequested=true используется AO_FemaleB_UpperBody_V186.

Ключевое правило: ноги/таз остаются у locomotion + Foot IK; upper-body начинается с spine_01.
На движении yaw ограничен, на sprint ещё сильнее. Это предотвращает скручивание корпуса.

Порядок: PRECHECK -> BUILD AIM POSES -> CREATE AIM OFFSET -> VALIDATE -> подключить контракт в ABP.
