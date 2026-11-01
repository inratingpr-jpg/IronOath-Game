IronOath PART 2 — Integration Ready F3→F7

Что внутри:
- папки 21–25 со всеми актуальными патчами F3/F4/F5/F6/F7;
- слот для финального F7 .blend/.fbx;
- шаблон ACTIVE ASSET (не активируется автоматически);
- текущий QA status;
- PowerShell overlay, который ничего из старой истории не удаляет.

Если полный проект уже распакован (как у вас D:\IronOath_v213_INTEGRATION_MASTER):
1. Распакуйте этот ZIP в отдельную временную папку.
2. ПКМ по APPLY_PART2_F3_F7_TO_PROJECT.ps1 -> Запуск с PowerShell
   или в PowerShell:
   .\APPLY_PART2_F3_F7_TO_PROJECT.ps1 -ProjectRoot "D:\IronOath_v213_INTEGRATION_MASTER"
3. Скрипт добавит/обновит только наши папки 21–25 и служебные шаблоны.

ВАЖНО:
Этот пакет не может содержать ваш текущий локальный IronOath_Female_B_v212_1F3.blend, потому что он находится только на вашем ПК. После F7 визуального PASS сохраните отдельный v212.1F7 .blend и экспортируйте FBX в подготовленную папку 01_Models/Female_B/GameMesh_v212_1F7_TARGETED_CLEANUP.
