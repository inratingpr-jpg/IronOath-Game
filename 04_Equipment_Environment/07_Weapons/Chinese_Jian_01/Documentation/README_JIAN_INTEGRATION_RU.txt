IRONOATH — CHINESE JIAN 01 — SOURCE/INTEGRATION PASS

Что проверено автоматически:
- FBX binary 7400, 6 mesh parts / 6 material slots.
- 33 548 vertices, 66 511 triangles.
- Итоговый размер после учёта transforms: ~98.6 см длиной, ~19.7 см максимальная ширина гарды, ~8.3 см максимальная толщина.
- PBR: BaseColor, Normal, Roughness, Metallic; присутствуют также RM reference maps.
- BaseColor: 2048/1024; остальные карты: 1024/512 в зависимости от material part.

Интеграция IronOath:
- itemClass: sword_1h
- storage: SCK_Hip_R_Weapon
- active: SCK_Hand_R_Primary
- hand pose: sword1H
- weapon trace: Sword / Trace_Base -> Trace_Tip

Не сделано намеренно без визуальной проверки:
- не менялась исходная геометрия/UV;
- не придумывались damage/durability stats;
- не зафиксирован Grip_R transform вслепую — Blender helper создаёт стартовые markers, после чего хват проверяется на Female B;
- не утверждалась историческая точность декора только по данным FBX.

LOD:
LOD0 = исходные 66.5k tris. Для runtime сделать LOD1/LOD2/LOD3 после визуальной проверки орнамента. Не применять агрессивный auto-decimate к гарде/рукояти без QA.

UE5 textures:
BaseColor: sRGB ON. Normal: sRGB OFF + Normalmap compression. Roughness/Metallic/RM: sRGB OFF.
