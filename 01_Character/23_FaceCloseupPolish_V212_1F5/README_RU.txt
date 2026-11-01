IronOath Female B v212.1F5 — FACE CLOSE-UP POLISH

Назначение:
- точечный corrective pass поверх подтвержденного v212.1F4;
- снижает жесткость переходов hairline и eye/tearline mask;
- немного возвращает живость коже;
- уменьшает сильные specular highlights;
- мягко снижает Normal Map Strength, только если в материале один безопасно редактируемый Normal Map узел;
- не меняет геометрию, топологию, skin weights и текущие значения morphs.

Запуск:
1. Открой сцену с рабочей Female B v212.1F4.
2. Скриптинг -> Открыть -> RUN_THIS_IO_FEMALE_B_V212_1F5_FACE_CLOSEUP_POLISH.py
3. Alt+P.
4. Проверка в Python Console:
   [(o.name, o.get("IronOath_PolishVersion")) for o in bpy.data.objects if o.type == 'MESH']
5. Рабочий объект должен показывать v212.1F5.

Backup:
_IO_BACKUP_v212_1F5

После применения НЕ экспортируй FBX до визуальной проверки лица спереди и в профиль.
