IRONOATH v212.1A — SCALE176 + STRICT ORDER QA

ОСНОВНАЯ ВЕТКА: v212.1 -> v212.1A.
v212.2 FaceAnim считать экспериментальной веткой и НЕ использовать как основу.

СДЕЛАНО:
1) Scale mesh + armature/bind structure: 0.9798938 m -> 1.7600000 m.
   Масштабированы mesh vertices, 87 morph deltas, bone local translations,
   cluster Transform/TransformLink/Associate и BindPose matrices.
   Topology, skin indices/weights, bone names/hierarchy не изменены.

ПРОВЕРЕНО, НО НЕ ПРАВИТЬ БЕЗ BLENDER:
2) Кисти/пальцы — подтверждена L/R rest-bone асимметрия.
3) 43 connected components — 42 маленьких острова содержат hair/clothing/skin/eye detail.
4) 471 boundary edge — только 77 на основном компоненте; закрывать только реальные разрывы.

СТРОГИЙ ПОРЯДОК:
Step 2 -> hands/fingers
Step 3 -> components
Step 4 -> seams
И только потом Step 5 -> face close-up.

ПРИЧЁСКИ: пользователь передаст отдельные готовые 3D-модели позже.

BLENDER:
Сначала 00_RUN_IN_BLENDER_UI_CURRENT.py
Затем 20_STRICT_ORDER_STAGE1_4_QA_V212_1A.py
Не запускать старые rebuild-скрипты 01–15 цепочкой.
