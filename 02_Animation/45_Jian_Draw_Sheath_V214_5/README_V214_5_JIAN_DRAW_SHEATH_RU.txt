IRONOATH — V214.5 JIAN DRAW / SHEATH ANIMATION FOUNDATION

Что сделано:
- ножны переведены на левое бедро (SCK_Hip_L_Weapon) как исторически/эргономически логичный вариант для праворукого Jian;
- подготовлена неразрушающая подгонка ножен: 99.8047 см -> 75.0 см только по продольной Y;
- добавлены 4 клипа: обычные Draw/Sheath и Fast Draw/Fast Sheath;
- добавлен точный notify-план переключения меча между хранением и правой рукой;
- добавлен реальный runtime source: UIronOathWeaponEquipComponent + UAnimNotify_IronOathWeaponAttach;
- добавлен Blender 4.x generator, который должен создать fitted scabbard FBX, 4 animation FBX и .blend preview.

ВАЖНО:
В этой среде Blender/UE5.8 отсутствуют. Поэтому Generated/*.fbx и .blend НЕ созданы и нельзя считать анимации финальными. Source/code/config проверены статически. После запуска Blender generator обязательно визуально проверить попадание клинка в ножны, гарду, кисти и бедро. После этого импортировать в UE5.8 и запустить Compile + PIE.

Стиль: Китай XII века, компактное функциональное движение, без вращений меча и голливудских flourish.
