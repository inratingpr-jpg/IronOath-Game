IronOath Female B v212.1F6 — LOCAL FACE STRUCTURAL CLEANUP

Назначение:
- следующий этап поверх подтвержденного v212.1F5;
- локально уменьшить фасетность/ступенчатость на лбу/hairline и в боковой зоне лица;
- не трогать материалы, скелет, skin weights и топологию;
- сохранить morph-дельты: одна и та же микродельта применяется ко всем Shape Keys.

Что делает скрипт:
1. Проверяет Female B v212.1F5 (38012 vertices).
2. Создает скрытый backup _IO_BACKUP_v212_1F6.
3. Находит самый большой connected component (основное тело/лицо).
4. Автоматически определяет вертикальную ось модели.
5. Создает vertex group IO_F6_FACE_STRUCTURAL_REGION.
6. В верхней зоне головы включает локальный Smooth Shading.
7. На плоских/низкокриволинейных вершинах выполняет очень слабое Laplacian relaxation с жестким лимитом смещения.
8. Ту же дельту добавляет во все shape keys, сохраняя morph differences.

Как запускать:
1. Открыть сцену с рабочей Female B v212.1F5.
2. Скриптинг -> Открыть -> RUN_THIS_IO_FEMALE_B_V212_1F6_LOCAL_FACE_STRUCTURAL_CLEANUP.py
3. Alt+P.
4. Проверить версию через Python Console:
   [(o.name, o.get("IronOath_PolishVersion")) for o in bpy.data.objects if o.type == 'MESH']
5. Рабочий tripo_node должен показать v212.1F6.

Важно:
- F6 не запускать повторно поверх F6.
- До визуальной проверки не перезаписывать предыдущий .blend.
- Если визуально хуже, использовать backup из _IO_BACKUP_v212_1F6.
