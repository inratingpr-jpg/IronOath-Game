IRON OATH v210 — FEMALE B FINAL PRODUCTION MERGE

База: v209 BODY_SKELETON_PREVIEW_FIX.

СДЕЛАНО:
- Старый визуальный кандидат GameMesh_v11_HAIR_CLEANUP удалён из активного проекта вместе с FBX/BLEND.
- Также убраны промежуточные активные ветки v09 Surface Repair и v10 Face Repair; их текстовые QA-свидетельства сохранены в 07_QA.
- Единственный активный низкополигональный Female B source для Unreal:
  01_Character/01_Models/Female_B/GameMesh_v210_UE5_SOURCE/IronOath_Female_B_v210_UE5_SOURCE.fbx
- Этот FBX: 38 012 вершин, 75 475 треугольников, 61 кость, 0 невзвешенных вершин, максимум 4 влияния.
- FBX в v210 байт-в-байт совпадает с каноническим файлом Female B из Library (SHA-256: 3c4139b42547ddb77a37c83c43413075116ffb91e7eb5c2c9b828d24a9711ff9).
- В основной проект слиты исправления/инструменты Female B v183–v194.
- WebPreview оставлен только как диагностический proxy и больше не должен восприниматься как модель Female B для Unreal.

ВАЖНО ПРО MORPH TARGETS:
Текущий канонический source FBX физически содержит 0 BlendShape/Morph Targets. Это подтверждается и schema v154.
88 Shape Keys (Basis + 74 base + 13 corrective) создаются включённым Blender production pipeline.
В Library не найден уже сгенерированный финальный v19 FBX, поэтому я НЕ подменял его старым HairCleanup-файлом и НЕ создавал пустые morph placeholders.

ДЛЯ UE5:
Импортировать как основу только файл из GameMesh_v210_UE5_SOURCE. После генерации 88-key production candidate в Blender финальным для UE5 становится именно сгенерированный candidate, а не удалённый v11 HairCleanup.

Смотри:
- 00_Project/CURRENT_BUILD_V210.json
- 07_QA/01_Character/V210_FEMALE_PRODUCTION_MERGE_QA.json
- 09_Documentation/Female_B_V210_UNREAL_IMPORT_RU.txt
