# Female B V214.7: безопасный аудит в Blender 5.2.x

Источник, который непосредственно открывает Blender-генератор V214.5: `02_Animation/43_Jian_1H_Animation_Blockout_V204/GeneratorPackage/CharacterSource/FemaleB/IronOath_Female_B_v212_1P_FULL_CHARACTER_PRODUCTION_READY.fbx`.

## Запуск

Откройте командную строку в корне проекта и запустите Blender 5.2.x в отдельном background-сеансе:

```text
blender --background --factory-startup --python 06_Tools/Blender/Female_B_V214_7/00_AUDIT_AND_BUILD_FACE_POLISH_CANDIDATE_V214_7.py
```

Скрипт проверит версию Blender и Git blob SHA исходника, создаст точную копию исходного FBX в `Generated/SourceBackup/`, сохранит `.blend` до любых правок, импортирует его в чистую сцену и запишет QA JSON. Исходник не перезаписывается.

По умолчанию режим только аудиторский: сохраняется `IronOath_Female_B_v214_7_FACE_SOURCE_AUDIT.blend`; FBX-кандидат не экспортируется.

## Допуск правок

`APPROVED_CORRECTIONS` оставлен пустым. Заполнять его можно только после осмотра модели и регистрации конкретной ручной правки: mesh object, vertex index, локальная дельта, причина, визуальное подтверждение и `approved_by="artist_visual_review"`.

Скрипт применяет такую дельту без изменения топологии и добавляет одинаковое смещение вершины в Basis и все shape keys. Имена morphs, число вершин и иерархия костей проверяются до экспорта. При пустом списке правок файл с именем `...FACE_POLISH_CANDIDATE.fbx` не создаётся.

Проверки век/глаз, губ, ушей и сопряжения головы с шеей в QA остаются `VISUAL_QA_REQUIRED`: автоматически доказать отсутствие пересечений без ручного просмотра модели скрипт не пытается.
