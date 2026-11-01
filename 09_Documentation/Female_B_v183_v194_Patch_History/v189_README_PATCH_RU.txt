IronOath v189 — Female B Material / UV Audit

Зачем:
Серые/нетекстурированные полигоны на ногах, плечах или возле волос были видны ДО v188.
Поэтому v189 ничего не удаляет и проверяет именно материалы и UV.

Запуск в Blender 5.2:
Скриптинг -> Открыть -> 11_MATERIAL_UV_AUDIT_CURRENT_V14.py -> Alt+P

Проверяет:
- 38012 вершин
- 88 Shape Keys
- material slots и количество полигонов на каждом
- наличие Image Texture в материалах
- полигоны с отсутствующим/пустым материалом
- UV за пределами 0..1
- UV нулевой площади

Подозрительные faces только ВЫДЕЛЯЮТСЯ в Edit Mode.
Ничего не удаляется, material_index/UV/topology/Shape Keys не меняются.

Создаётся JSON-отчёт IronOath_Female_B_v14_MATERIAL_UV_QA.json рядом с .blend
(или на Desktop, если .blend не сохранён).
