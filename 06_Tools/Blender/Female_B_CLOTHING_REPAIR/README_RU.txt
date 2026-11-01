ИСПРАВЛЕНИЕ ОДЕЖДЫ FEMALE B v182

Скрипт: REPAIR_CLOTHING_INTERSECTION_V182.py

1. Откройте Blender.
2. Scripting -> Open -> выберите скрипт.
3. Нажмите Run Script (Alt+P).
4. Скрипт импортирует исходный FBX в копию.
5. Если в FBX есть отдельные material slots одежды, он отделит их, добавит оболочку и зазор 3.5 мм.
6. Результат: 01_Character/01_Models/Female_B/GameMesh_v09_CLOTHING_REPAIR/
7. Исходный v03 не изменяется.

Важно: текущий v182, судя по аудиту, содержит единый меш/атлас. В таком случае скрипт честно остановится на режиме source_has_no_explicit_clothing_material_slots; нельзя безопасно угадывать границы лифчика и трусов по одной текстуре. Тогда нужна ручная маска в Blender/Contour3D.
