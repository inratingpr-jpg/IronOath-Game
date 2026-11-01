IronOath Female B v212.1F7 — Targeted Geometry Cleanup

Назначение:
- следующий этап поверх v212.1F6;
- целевой cleanup зубчатого перехода щека/ухо и высокочастотных геометрических выбросов сбоку лица;
- НЕ делает общий smooth всего лица;
- НЕ меняет топологию, кости, skin weights, UV и материалы;
- одинаковая геометрическая дельта применяется ко всем shape keys, поэтому morph deltas сохраняются.

Папка проекта:
01_Character\25_TargetedGeometryCleanup_V212_1F7\

Запуск:
1. Открыть сцену с рабочей Female B v212.1F6.
2. Скриптинг -> Открыть -> RUN_THIS_IO_FEMALE_B_V212_1F7_TARGETED_GEOMETRY_CLEANUP.py
3. Alt+P.
4. Проверка Shift+F4:
   [(o.name, o.get("IronOath_PolishVersion")) for o in bpy.data.objects if o.type == "MESH"]
   Рабочий tripo_node должен показать v212.1F7.
5. Проверить лицо спереди, 45° и профиль проблемной стороны.

Скрипт создаёт backup: _IO_BACKUP_v212_1F7
