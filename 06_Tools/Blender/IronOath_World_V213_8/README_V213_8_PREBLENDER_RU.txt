IronOath V213.8 PRE-BLENDER

Назначение:
- единая точка входа в Blender для финальной географии перед художественной доводкой;
- карта 16 x 9 км;
- terrain authority: V212.9.1 TRANSITION_FIXED;
- road authority: V212.9.2, все 43 дороги PASS;
- vegetation Z/slope перепривязаны к финальному terrain;
- обычная растительность внутри permanent-water удалена;
- оазисные phragmites/typha допускаются в воде;
- 22 шахты и 5 природных пещер перепривязаны по Z; шахты и природные пещеры остаются разными системами.

Запуск:
1. Распаковать полный master.
2. В Blender открыть Scripting.
3. Запустить:
   build/06_Tools/Blender/IronOath_World_V213_8/OPEN_IRONOATH_WORLD_V213_8_PREBLENDER.py
   либо задать BLENDER_EXE и запустить BAT.

Важно:
- Terrain в Blender загружается как облегчённый preview mesh. Полный heightmap 4033x2269 остаётся авторитетным для UE5.
- Скрипт не создаёт .uasset/.umap и не заявляет UE5 Compile/PIE PASS.
- F7 final character FBX/.blend по-прежнему не экспортирован.
- UE runtime rectangular 16x9 migration остаётся отдельным этапом; этот пакет не делает HalfExtent-only patch.
