IRONOATH — PART 3 V205 / FEMALE B PHYSICAL MAP BLOCKOUT

Что делает этот пакет:
- использует реальный Female B v212.1P Production Ready FBX;
- строит физическую карту 57.6 x 32.4 см, 3x2 складки;
- создаёт один готовый preview timeline: Equip -> Unfold -> Hold -> Inspect -> Annotate -> Fold -> Unequip;
- правая рука является главным держателем карты; левая поддерживает край;
- Annotate: левая рука временно отпускает край и делает пометку 8-см обугленным деревянным стержнем-blockout;
- создаёт Blender QA по хвату и дистанции карты от корпуса/лица;
- экспортирует 7 FBX-клипов Female B для UE5.8.

КАК ЗАПУСТИТЬ:
1) Полностью распаковать архив.
2) GeneratorPackage/Scripts/RUN_GENERATE_FEMALE_B_PHYSICAL_MAP_V205.bat.
3) После DONE открыть GeneratorPackage/Generated/IronOath_FemaleB_PhysicalMap_V205_BLOCKOUT.blend.
4) Нажать Space: весь цикл находится на кадрах 1-227.
5) Проверить Generated/BLENDER_QA_RESULT_V205.json.
6) FBX появятся в Generated/FBX.

ВАЖНО:
- это gameplay blockout, не финальная mocap-анимация;
- пальцы не запекаются сырыми Euler-углами: применяется существующая V188 finger-grip система с новыми профилями mapEdgeGrip/charcoalPinchLeft;
- Jian специально отсутствует в preview: карта и меч не могут занимать hand_r одновременно;
- финальное убирание Jian будет проверено после появления ножен;
- Blender отсутствует в среде сборки ChatGPT, поэтому .blend/FBX создаются при запуске скрипта на твоём Blender.
