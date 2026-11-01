IRONOATH v212.1D — FEMALE B BOUNDARY / SEAM QA

Основа: v212.1C. Строгий этап №4.

Проверено по фактической геометрии:
- Boundary edges всего: 471.
- Non-manifold edges >2: 0.
- Основной компонент: 77 boundary edges / 11 замкнутых loops.
- 9 loops / 67 edges: CONFIRMED_TECH_SEAM — рядом полезный отдельный остров <1 мм.
- 1 loop / 4 edges: PROBABLE_TECH_SEAM — рядом clothing detail ~4,1 мм.
- 1 loop / 6 edges: VISUAL_REVIEW_GAP — ближайший остров ~24 мм. Это единственный main-loop, который реально требует решения в Blender.
- Малые компоненты: 394 boundary edges. Подтверждённые hair/skin/clothing/eye islands не зашиваются и не удаляются автоматически.
- Никакого auto Fill/Weld не выполнено.

Blender:
1) 00_RUN_IN_BLENDER_UI_CURRENT.py
2) 23_BOUNDARY_SEAM_VISUAL_QA_V212_1D.py
Скрипт выделит только unresolved main loop №6.

ВАЖНО: Face/eyes/FaceAnim пока не трогаем. Следующий строгий пункт после визуального решения loop №6 — №5 FACE CLOSE-UP.
