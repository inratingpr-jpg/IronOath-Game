IRONOATH — PART 3 V204 / JIAN 1H ANIMATION BLOCKOUT

Что внутри:
- реальный Female B v212.1P Production Ready FBX;
- реальный SM_IO_Chinese_Jian_01 FBX + Grip V2;
- Blender-генератор 18 боевых Actions;
- 19-й asset — BS_Female_Jian1H_CombatMove, собирается из Idle/F/B/L/R;
- hit/combo/weapon-trail окна из V203 переносятся в Action markers/metadata;
- Heavy: 0.28 м root motion; Lunge: 0.65 м root motion;
- пальцы НЕ запекаются: используется существующий V188 sword1H Finger Grip;
- Equip/Unequip не генерируются до получения ножен.

Как запустить:
1. Распаковать архив полностью.
2. Запустить Scripts\RUN_GENERATE_JIAN1H_V204.bat.
3. Результат появится в Generated\:
   - IronOath_FemaleB_Jian1H_V204_BLOCKOUT.blend
   - FBX\*.fbx (18 клипов)
   - JIAN1H_BLENDSPACE_V204.json
4. Открыть .blend и визуально проверить хват, кисть, путь клинка, стопы и self-intersection.
5. После проверки использовать UE5\IO_UE58_IMPORT_JIAN1H_BLOCKOUT_V204.py для импорта FBX.

Важно:
Это честный procedural gameplay BLOCKOUT, не финальная mocap-анимация. Он создаёт физические Actions/FBX на реальном Female B риге, но требует визуального polish в Blender/UE5 перед production signoff.
