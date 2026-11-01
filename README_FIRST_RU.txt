АКТУАЛЬНЫЙ УКАЗАТЕЛЬ — 01.11.2026
Текущая рабочая основа: IronOath V214.5. Текущая ветка разработки: feature/v214-6-weapon-grip-system; V214.6 — candidate, не новый canonical master.
Старые заголовок и инструкции ниже описывают исторический V213 gameplay patch. Они сохранены как история и не являются инструкцией по выбору текущей основы.
Не использовать V212/V213 пакеты как базу этой разработки. В репозитории нет .uasset/.umap; UE5.8 compile/PIE и Blender generation не запускались.
Актуальный сводный статус: 00_Project/CURRENT_BUILD_V214_6_CANDIDATE_MANIFEST.json.

--- ИСТОРИЧЕСКАЯ ИНСТРУКЦИЯ V213 НИЖЕ ---

IRONOATH V213 — GAMEPLAY INTEGRATION PATCH
==========================================

Что сделано автоматически в этом пакете:

1. V212.9.2 ROAD REPROFILE
   - road_04, road_11, road_18, road_21 пересчитаны как terrain-following серпантины.
   - финальный terrain V212.9.1 НЕ менялся.
   - конечные XY сохранены.
   - все 43 дороги теперь PASS по своему классовому лимиту.

2. Настоящий UE5.8 source skeleton
   - IronOath.uproject
   - Source/IronOath
   - Config
   - GameMode / Character
   - 1-е / 3-е лицо
   - WASD / sprint / crouch / jump
   - Health/Stamina
   - XP / level 1–70
   - inventory 40 slots
   - interaction trace
   - SaveGame
   - Jian runtime trace / light / heavy / lunge / parry window
   - mine face + mine site rotation
   - foundation placement validation
   - basic replication/RPC foundation

3. Female B
   - реальный production FBX v212_1P
   - текстуры / masks / QA
   - Unreal Python import script
   - никаких выдуманных .uasset

4. Chinese Jian
   - реальный FBX + textures
   - Unreal Python import script
   - gameplay runtime class использует SCK_Hand_R_Primary,
     Trace_Base / Trace_Tip.

5. World import
   - финальный V212.9.1 U16 heightmap
   - UE5.8 Landscape import settings
   - V212.9.2 road GeoJSON/CSV
   - World Partition integration notes

6. Canon cleanup
   - активные руды: copper/tin/iron/silver/gold (lead удалён из текущего канона V213.9)
   - bronze = copper + tin, не руда
   - no rope gameplay
   - one mine = one ore
   - скрипт удаления явных старых fantasy-ore image assets
   - текстовые упоминания только аудируются, чтобы не удалить исторические NO_* документы.

ВАЖНО
------
Этот архив НЕ содержит фальшивых .uasset/.umap.
Настоящие Unreal assets создаются только после открытия проекта в UE5.8 и импорта FBX/heightmap.
Сохранение Editor assets и PIE-проверка должны выполняться в установленном UE5.8.

Как объединить с D:\IronOath_v213_INTEGRATION_MASTER
----------------------------------------------------
Не удаляй текущий V213.
Скопируй СОДЕРЖИМОЕ этой папки в корень существующего проекта.
Если Windows спросит про одинаковые файлы:
- 05_World V212.9.2: заменить/добавить.
- Source / Config / SourceAssets: добавить.
- 08_WebPreview этот пакет не трогает.

После копирования:
1) открыть IronOath.uproject;
2) Generate Visual Studio project files;
3) собрать Development Editor / Win64;
4) открыть UE5.8;
5) выполнить 06_Tools/Unreal_5_8/IO_IMPORT_FEMALE_B.py;
6) выполнить 06_Tools/Unreal_5_8/IO_IMPORT_JIAN.py;
7) импортировать Landscape по
   05_World/.../UE5/README_UE5_WORLD_IMPORT_V213_RU.txt.

Текущая граница ответственности:
- source/runtime foundation сделан;
- настоящие .uasset/.umap, AnimBP/Montage и PIE физически требуют UE5 Editor.
