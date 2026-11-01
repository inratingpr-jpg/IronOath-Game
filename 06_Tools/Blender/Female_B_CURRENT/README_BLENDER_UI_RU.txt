IRONOATH FEMALE B — ЗАПУСК ИЗ BLENDER 5.x

1. Распаковать архив полностью.
2. Открыть Blender -> Скриптинг.
3. Нажать Открыть и выбрать:
   06_Tools/Blender/Female_B_CURRENT/00_RUN_IN_BLENDER_UI_CURRENT.py
4. Нажать Alt+P (или Текст -> Выполнить сценарий).
5. Ничего больше вручную не запускать.

Скрипт сам выполняет:
- коррекцию rest-skeleton пальцев;
- создание 74 базовых morph targets;
- экспорт v06;
- создание 13 corrective morph targets;
- экспорт v08;
- повторный импорт v08 и QA.

Результат:
01_Character/01_Models/Female_B/GameMesh_v08_13_CORRECTIVES/
IronOath_Female_Base_B_FIXED_v08_13_CORRECTIVES.fbx

QA:
07_QA/CURRENT_FEMALE_B/

ВАЖНО: 01/02/03/04/05 отдельно из интерфейса Blender запускать не нужно.


V182 FIX:
- Убрано ошибочное требование ровно 9 исправленных пар пальцев.
- Теперь количество определяется реальным FBX.
- PASS требует, чтобы после коррекции все 15 L/R пар были <= заданного порога (по умолчанию 10%).


=== v210 MERGE NOTE ===
Активный source переименован в:
01_Character/99_SourceArchive/Female_B_v210_UE5_SOURCE_BACKUP/IronOath_Female_B_v210_UE5_SOURCE.fbx
Инструменты v183-v194 уже слиты в эту папку. v11_HAIR_CLEANUP удалён и не должен импортироваться в Unreal.


V211 NOTE: активный runtime FBX уже содержит реальные morph targets. Этот pipeline использует архивный clean v210 source только для воспроизводимой пересборки.
