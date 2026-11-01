IRONOATH v186 — FEMALE B MESH QA + SAFE SURFACE POLISH

Этот патч нужен ДО импорта Female B в UE5.

Что проверяет:
- ровно 38 012 вершин;
- ровно 88 Shape Keys (Basis + 87 morphs);
- все 87 morph values = 0.0;
- loose vertices;
- zero-length edges;
- degenerate faces;
- boundary/non-manifold edges;
- несогласованное направление соседних полигонов;
- connected components;
- подозрительно длинные рёбра/«шипы».

Что меняет безопасно:
- включает smooth shading;
- отмечает sharp edges по углу 55°;
- сохраняет topology и Shape Keys;
- НЕ двигает вершины;
- НЕ делает Subdivision;
- НЕ делает Merge by Distance;
- НЕ делает Remesh;
- НЕ удаляет подозрительные участки автоматически.

Как запускать:
1. Открыть текущую нейтральную Female B (после v184, где MORPHS RESET: 87).
2. Blender -> Скриптинг -> Открыть.
3. Открыть 08_MESH_QA_SURFACE_POLISH_CURRENT_V11.py.
4. Alt+P.

Результат создаётся в папке IronOath_Female_B_v11_MeshQA рядом с .blend,
либо на Desktop, если .blend ещё не сохранён.

Если статус PASS_SAFE_SURFACE_QA — получишь *_PASS.fbx.
Если REVIEW_REQUIRED_GEOMETRY_QA — получишь *_QA_PREVIEW.fbx и JSON-отчёт.
Второй статус не означает, что модель сломана: boundary/components могут быть волосами/одеждой.
Но loose/zero/degenerate/non-manifold/winding нужно сначала разобрать по отчёту.
