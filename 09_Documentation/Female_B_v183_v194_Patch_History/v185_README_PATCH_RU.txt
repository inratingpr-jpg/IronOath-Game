IRONOATH v185 — FEMALE B SURFACE & NORMALS POLISH

Назначение:
Безопасный финальный shading-pass после успешного v09 neutral FBX.

Что делает 07_SURFACE_NORMALS_POLISH_CURRENT_V10.py:
- требует ровно 38 012 вершин;
- требует 88 Shape Keys (Basis + 87 morphs);
- обнуляет все morph values;
- включает smooth shading на полигонах;
- отмечает sharp edges по углу 55° и на boundary/non-manifold границах;
- НЕ применяет Subdivision;
- НЕ делает Merge by Distance;
- НЕ делает Remesh;
- НЕ меняет topology;
- сохраняет отдельный .blend и экспортирует отдельный v10 FBX;
- пишет JSON QA-отчёт.

Как запускать:
1. Открыть сцену Female B после v184/v09.
2. Blender -> Скриптинг -> Открыть.
3. Открыть 07_SURFACE_NORMALS_POLISH_CURRENT_V10.py.
4. Alt+P.
5. Дождаться окна "IronOath Female B v185 — PASS".

Если текущий .blend ещё не сохранён, результат будет в:
Desktop\IronOath_Female_B_v10_SurfacePolish\

Основной FBX:
IronOath_Female_Base_B_FIXED_v10_SURFACE_NORMALS_POLISH.fbx
