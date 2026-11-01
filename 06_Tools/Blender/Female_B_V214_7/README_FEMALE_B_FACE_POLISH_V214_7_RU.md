# Female B Face Polish V214.7 — запуск Blender pipeline

Источник должен быть актуальным production FBX из V214.5. Скрипт сверяет SHA-256 и Git blob SHA и остановится, если выбран другой файл.

В корне распакованного проекта выполните:

```bash
blender --background --factory-startup --python 06_Tools/Blender/Female_B_V214_7/IO_FEMALE_B_FACE_POLISH_V214_7.py
```

Скрипт сам находит FBX в `02_Animation/...` или `build/02_Animation/...`, сохраняет резервную копию, проверяет mesh, skeleton, shape keys, UV, материалы, текстуры и topology и экспортирует candidate BLEND/FBX с QA JSON.

Важно: нынешний FBX содержит одну объединённую сетку, 87 morph shapes, 43 компонента и не имеет morph key для blink. Поскольку геометрия и мимика не были проверены визуально в Blender, pipeline не применяет слепые смещения вершин. Candidate в текущем режиме будет геометрически идентичен источнику; QA укажет `geometry_changed: false`. Это техническая основа для визуальной проверки, а не готовое исправление лица.

Запуск через обычный Python выполнит только бинарный FBX audit и обновит QA JSON. Он не создаёт BLEND/FBX.

