IRONOATH v212 — PART 4 V212.4 CARTOGRAPHY UI + PHYSICAL MAP

ЦЕЛЬ
V212.4 превращает систему V212.3 в физический игровой предмет-карту. Это не fullscreen GPS и не отдельная PNG-география.

КАНОН
- Карта существует как предмет размером 57.6 x 32.4 см в раскрытом виде, 19.2 x 16.2 см в сложенном.
- Схема складывания: 3 x 2 панели, всего 6.
- География всегда берётся из V212/V212.1/V212.2 authoritative world data.
- Нажатие M не ставит multiplayer на паузу.
- Нет minimap, точной стрелки игрока и GPS-линии маршрута.
- 22 шахты и 5 пещер не напечатаны на базовой карте.
- 6 перевалов могут быть на базовой карте как известные ориентиры.
- 4 planned road connectors V212.2 не показываются как существующие дороги.

ПАМЯТЬ И ЧЕРНИЛА
V212.4 разделяет два слоя:
1) MEMORY OVERLAY — локальная память владельца. Она может подсказать знакомую дорогу/местность, но не считается физическими чернилами и не передаётся другому игроку вместе с картой.
2) INK MAP — то, что реально нанесено на конкретный предмет карты: базовая печатная/рисованная география, обновления картографа, собственные отметки, явно скопированные сведения.
Сам факт прохождения по дороге больше не означает, что бумага магически дорисовала её.

ФИЗИЧЕСКАЯ КАРТА
В комплекте есть:
- Open OBJ 3x2 panel layout;
- Folded proxy OBJ;
- Base chart texture 4096x2304;
- Blender generator для skeletal fold/unfold prop;
- UI/RenderTarget/Material contracts для UE5.8.

FEMALE B
Character animation hooks подготовлены, но реальные .uasset/FBX персонажа для Equip/Unfold/Hold/Inspect/Fold/Unequip в этом проходе не создавались.
Правило: при открытии карты персонаж выходит из Jian combat stance; меч и карта не занимают правую руку одновременно.

СТАТУС
DATA/UI/PROP STRUCTURE: READY FOR BLENDER + UE5 IMPLEMENTATION QA
CHARACTER MAP ANIMATIONS: PENDING
FINAL UMG/UASSET: NOT GENERATED / NOT CLAIMED
