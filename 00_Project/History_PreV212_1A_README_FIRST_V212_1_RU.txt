IRONOATH v212.1 — FEMALE B PRE-BLENDER CLEANUP

ЭТА СБОРКА — ПОСЛЕДНИЙ АВТОМАТИЧЕСКИЙ ЭТАП ДО BLENDER. UNREAL НЕ ТРОГАТЬ.

Что исправлено:
- один активный Female B FBX; 38 012 вершин; topology/polygon index сохранены;
- 87 реальных Morph Targets / 88 Shape Keys с Basis;
- все 3 902 hair-вершины исключены из ВСЕХ morph targets, включая body и 13 correctives;
- normals нейтральной геометрии пересчитаны после v212 surface clearance с сохранением существующих normal-index seams;
- skeleton names/hierarchy НЕ менялись; animation/IK contracts проверены против реального FBX;
- вся папка 02_Animation сохранена байт-в-байт;
- удалены __pycache__/pyc и старые пустые active model candidate folders v06/v08;
- старый v210 launcher архивирован.

Анимации сохранены:
- master runtime: 954 states;
- real locomotion v179: 14 clips;
- Foot IK / Hand IK / retarget map сохранены.

В BLENDER ОБЯЗАТЕЛЬНО ПРОВЕРИТЬ:
1) физический масштаб mesh+armature вместе; НЕ Apply Scale только на mesh;
2) кисти/пальцы и L/R суставы;
3) disconnected components и boundary seams — ничего не удалять автоматически;
4) глаза/веки;
5) бельё;
6) волосы/scalp;
7) body/face presets;
8) все 13 corrective morphs;
9) locomotion, crouch, jump/land, turns, hand IK и Foot IK stress poses.

После визуального Blender QA и сохранения исправленного FBX: v213 PRODUCTION LOCK.

BLENDER START:
06_Tools/Blender/Female_B_CURRENT/00_RUN_IN_BLENDER_UI_CURRENT.py
Это безопасный handoff-runner; старый автоматический rebuild pipeline отключён.
