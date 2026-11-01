IRONOATH v180 — CURRENT WORKING CLEAN

Это очищенная рабочая сборка без накопленных копий версий.

ГЛАВНОЕ:
- Предыдущие v155-v179 metadata/readme/changelog копии удалены.
- Blender pipeline сведён в одну папку: 06_Tools/Blender/Female_B_CURRENT/
- Основной запуск Female B: RUN_FEMALE_B_CURRENT.bat
- UE5 оставлены только актуальные инструменты: Character Creator, material binding, semantic masks, correctives, eyes, brows/lashes, real locomotion.
- __pycache__ и .pyc удалены.
- Старые Female B animation runtime v159/v160 удалены; актуальный locomotion находится в 02_Animation/18_Female_B_Real_Locomotion_V179.

ВЕБ-ПРЕВЬЮ:
START_IRONOATH_V180.bat

BLENDER FEMALE B:
06_Tools\Blender\Female_B_CURRENT\RUN_FEMALE_B_CURRENT.bat

Этот BAT создаёт:
1) v06 production candidate: исправленные пальцы + 74 base morphs.
2) v08: +13 corrective morphs.
3) Reimport QA результата.

Важно: названия некоторых data-папок V172-V179 сохранены намеренно, потому что это не копии, а разные подсистемы (materials, semantic masks, eyes, brows/lashes, animation).
