IronOath v184 — NEUTRAL MORPH DEFAULTS PATCH

Проблема обнаружена на реальном Blender 5.2 reimport: 74 base morphs импортировались со значением 1.0 одновременно, поэтому Female B выглядела раздутой.

Патч:
1) 03_BUILD_PRODUCTION_CANDIDATE_CURRENT.py — перед FBX export ставит все non-Basis Shape Keys = 0.0 и блокирует экспорт при ненулевом значении.
2) 04_AUTHOR_13_CORRECTIVES_CURRENT.py — включает Blender 5.2 None-bone fix из v183 и перед v08 export обнуляет все 74+13 morphs.
3) 05_REIMPORT_VALIDATE_CORRECTIVES_CURRENT.py — после реимпорта FAIL, если хотя бы один morph default != 0.
4) 06_REPAIR_CURRENT_V08_TO_NEUTRAL_V09.py — быстрый ремонт уже открытой v08 сцены без полного перерасчета: reset + экспорт v09 рядом с текущим .blend.

Рекомендуемый быстрый путь сейчас:
- На уже открытой v08 сцене открыть 06_REPAIR_CURRENT_V08_TO_NEUTRAL_V09.py через Scripting и Alt+P.
- Получить IronOath_Female_Base_B_FIXED_v09_13_CORRECTIVES_NEUTRAL.fbx.
- Затем импортировать v09 в новую Blender сцену и убедиться: 88 Shape Keys, все 87 non-Basis values = 0.0.
