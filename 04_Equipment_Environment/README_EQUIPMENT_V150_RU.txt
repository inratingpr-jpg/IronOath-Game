IronOath v150 — Equipment / Sockets / Hand Poses

В этой версии одежда НЕ создавалась.

00_Runtime        — логика Stored/Draw/Equipped/Holster/Drop
01_Sockets        — реестр сокетов на Female B; трансформы намеренно требуют визуальной калибровки
02_Hand_Poses     — процедурные хваты пальцев, 27 профилей
03_Item_Profiles  — какой предмет где хранится, в какой руке и какой grip использует
04_Attachment_Rules — конфликты рук/спины/переноса
05_Future_Clothing — только зарезервированные слоты и будущие body-hide регионы; без одежды
06_Environment    — существующая система wetness v119

ВАЖНО: нулевые socket transforms — не финальная позиция предмета. Это безопасный contract до визуальной калибровки на финальном Skeletal Mesh.
