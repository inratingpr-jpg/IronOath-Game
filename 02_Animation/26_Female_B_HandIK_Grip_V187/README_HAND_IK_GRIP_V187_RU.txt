IRONOATH V187 — HAND IK / WEAPON & TOOL GRIP

Главная схема: предмет крепится к правой руке. Правая рука — ведущая. Для двухручного предмета сокет Grip_L на самом предмете становится целью левой руки.

Режимы:
- Knife / Sword: одна рука;
- Axe / Pickaxe / Spear: две руки;
- CustomOneHand / CustomTwoHand.

V187 не добавляет ik_hand bones и не меняет topology скелета. Используются существующие upperarm/lowerarm/hand bones через Two Bone IK в AnimGraph.

Recoil и Tool Impact рассчитываются в runtime как короткие затухающие upper-body offsets. Их надо применять ДО hand IK, чтобы после толчка кисти снова точно пришли в точки хвата.

Точки Grip_R / Grip_L нужно поставить на каждом конкретном предмете в UE5.8 — это нормальная часть калибровки предмета.
