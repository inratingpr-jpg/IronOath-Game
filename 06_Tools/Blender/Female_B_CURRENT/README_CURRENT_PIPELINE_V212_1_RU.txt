IRONOATH v212.1 — BLENDER CURRENT

ЗАПУСКАТЬ СЕЙЧАС ТОЛЬКО:
00_RUN_IN_BLENDER_UI_CURRENT.py

Он безопасно импортирует активный v212.1 FBX, проверяет 38 012 вершин / 87 morph targets, сохраняет рабочий .blend и добавляет внутрь Animation Stress QA.

Скрипты 01–15 ниже — исторические инструменты формирования/ремонта прошлых версий. НЕ запускать цепочкой автоматически на v212.1: они могут заново построить старые morph/skeleton варианты. Использовать только точечно после визуального решения в Blender.

До v213 запрещено: менять имена/иерархию 61 костей, retopology, vertex reorder, Apply Scale только на mesh.


V212.1D STRICT STEP 4:
- Run 23_BOUNDARY_SEAM_VISUAL_QA_V212_1D.py after import.
- It selects only unresolved main boundary loop 6 (6 edges).
- 9 loops are confirmed technological seams, 1 is probable; no auto-weld is allowed.
