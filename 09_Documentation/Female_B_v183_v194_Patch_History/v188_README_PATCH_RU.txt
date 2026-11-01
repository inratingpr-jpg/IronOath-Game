IronOath v188 — Floating Debris Cleanup + Seam QA (Blender 5.2+)

Запуск:
1) Распаковать поверх текущей рабочей папки.
2) Blender -> Скриптинг -> Открыть:
   06_Tools/Blender/Female_B_CURRENT/10_FLOATING_DEBRIS_CLEANUP_SEAM_QA_CURRENT_V13.py
3) Alt+P.

Политика безопасности:
- Перед изменением создаётся полный .blend backup.
- Автоматически удаляются ТОЛЬКО disconnected-островки <= 8 вершин,
  компактные и удалённые от основного mesh более чем на 2.75 медианной длины ребра.
- Всё остальное сохраняется и маркируется QA-группами.
- 88 Shape Keys обязаны сохраниться; после удаления проверяется длина данных каждого Shape Key.
- UV seams только диагностируются, автоматически UV не переписываются.

Результат:
IronOath_Female_Base_B_FIXED_v13_FLOATING_DEBRIS_CLEANUP_CANDIDATE.fbx
+ .blend candidate + JSON report + BEFORE cleanup backup.
