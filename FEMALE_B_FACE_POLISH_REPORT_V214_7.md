# FEMALE B FACE POLISH — V214.7

## Scope and source

Work is limited to Female B facial audit and a safe Blender pipeline. No changes were made to main, Weapon Grip, Jian, animation runtime, world, mines, caves, NPCs, roads, or other gameplay systems.

The V214.5 archive was extracted and validated. The active source is the exact FBX consumed by the Jian V204 generator:

`build/02_Animation/43_Jian_1H_Animation_Blockout_V204/GeneratorPackage/CharacterSource/FemaleB/IronOath_Female_B_v212_1P_FULL_CHARACTER_PRODUCTION_READY.fbx`

The two other copies in the V214.5 archive, under the V205 generator and `build/SourceAssets/Character/Female_B`, are byte-identical.

- Size: 12,314,903 bytes
- FBX binary version: 7400
- SHA-256: `84315441f246f14b222a13789374f4b3f663b3be1c4bebcaeb55d1eb96b0ea1b`
- Git blob SHA-1: `80907a004ade8c72ceb518b9b00dd08b307efd12`

The current source is verified against V214.5’s own `QA_V212_1P_FINAL_CHARACTER.json`. No older face-patch FBX was substituted.

## Technical audit from the actual FBX

The binary FBX was parsed directly because Blender is unavailable in this execution environment.

| Area | Measured result |
|---|---|
| Geometry | 1 mesh geometry; 38,012 vertices; 37,759 polygons; 75,732 edges |
| Topology | 0 loose vertices, 0 duplicate-coordinate groups at 1e-6, 0 zero-length edges; 471 boundary edges; no edges used by more than two polygons |
| Connected pieces | 43 connected components inside the single mesh geometry; the largest contains 36,794 vertices; the other 42 are unnamed islands and need Blender inspection |
| Skeleton | 61 unique deform bones, 61 skin clusters; hierarchy includes `neck_01 → head`; no named jaw, eye, lid, brow, or facial bones |
| Skin weights | Every vertex has weights; 0 vertices outside a 0.001 tolerance around weight sum 1; 1–4 influences per vertex |
| Shape keys | 87 unique shape geometries; all sparse indices are in range and all morph deltas are finite |
| Face morphs | 36 names for face proportions/features, including eyes, upper/lower lids, brows, nose, lips, ears, cheeks, jaw, and chin |
| Blink | No morph name indicates blink or eye closure. Eye/lid shape keys exist, but their visual behavior is not established by binary inspection |
| UV | 1 UV layer, `Retopo_Untitled_NewUVMap`; 56,047 direct UV points and 150,993 polygon-corner indices; finite UV values in approximately 0–1 |
| Normals | 114,114 finite normal scalar values; orientation and shading still require Blender review |
| Materials | 1 material; 4 linked texture nodes (base color, normal, roughness, metallic); all 4 relative texture files exist |
| Eye assets/materials | The FBX names no separate eye/lash/brow object or eye-specific material/eye-mask texture. The single mesh has unnamed disconnected components, so this does not establish what each island represents |

The 471 boundary edges and 42 disconnected components are concrete structural findings, not proof that the face is defective: they may include intended openings or attached details. Their location and visual effect must be checked in Blender before any topology or facial correction.

## Что изменено

- Добавлен `06_Tools/Blender/Female_B_V214_7/IO_FEMALE_B_FACE_POLISH_V214_7.py`.
- Добавлен полный FBX binary QA record `FEMALE_B_FACE_POLISH_QA_V214_7.json`.
- Обновлён этот отчёт по результатам фактического чтения FBX из прикреплённого V214.5 архива.
- Работа относится только к ветке `feature/v214-7-female-b-face-final-polish`; `main` не изменялся.

Сам FBX не изменён. Новые `.blend` и экспортированный кандидат FBX здесь не созданы.

## Pipeline

Скрипт проверяет хеш правильного источника, делает byte-for-byte backup и в Blender 5.2.x импортирует FBX в чистую сцену. Он снимает состояние mesh, armature, morph names, UV, materials, textures и topology, а затем блокирует экспорт при изменении числа вершин, списка morphs, иерархии skeleton или material slots.

Скрипт также можно запустить обычным Python: он выполнит бинарный FBX-анализ и обновит QA JSON. Если запустить его в Blender 5.2.x, он создаст файлы с запрошенными именами:

- `Generated/IronOath_Female_B_v214_7_FACE_POLISH_CANDIDATE.blend`
- `Generated/IronOath_Female_B_v214_7_FACE_POLISH_CANDIDATE.fbx`
- `QA/FEMALE_B_FACE_POLISH_QA_V214_7.json`

На данный момент correction profile пуст. Скрипт не перемещает вершины лица автоматически: в исходнике один объединённый mesh без семантических групп глаз/век/губ/ушей, а Blender-визуальная проверка здесь не запускалась. Автоматически сдвигать найденные по координатам вершины было бы небезопасно для идентичности и 87 morphs. Candidate export из Blender в таком режиме будет исходной геометрией для проверки, с явным флагом `geometry_changed: false`; он не должен считаться исправленной моделью.

## Статус проверок

- Archive ZIP integrity: **PASS** — архив проверен, ошибок структуры ZIP нет.
- Source path and hash match V214.5 QA: **PASS**.
- FBX binary structure audit: **PASS** — counts, UV arrays, normals arrays, skin weights, morph indices/deltas читаются и проходят перечисленные проверки.
- Python syntax for pipeline: **PASS** — `py_compile`.
- QA JSON syntax: **PASS** — JSON parsed successfully.
- Blender import and visual correction: **NOT RUN** — Blender отсутствует.
- Candidate BLEND/FBX creation: **NOT RUN**.
- UE5.8 import: **NOT RUN**.
- PIE: **NOT RUN**.

## Не изменено

- Не деформированы vertices лица и тела.
- Не изменены skeleton, UV, skin weights, materials и все 87 morph shapes.
- Не создавался новый персонаж, новая база Female B или заменяющий mesh.
- Не выполнялся face redesign.

## Остаётся проверить в Blender 5.2.x

1. Открыть сформированный candidate и сопоставить 43 компонента с глазами, ресницами, бровями, зубами и другими деталями.
2. Проверить 471 boundary edge, особенно глазницы, губы, уши и соединение головы/шеи; не закрывать края автоматически.
3. Проверить посадку и симметрию глаз, eyeball/eyelid clearance, clipping eye-mask и закрытие век.
4. Проверить нейтральное смыкание губ, уголки рта, jaw movement и доступные mouth morphs.
5. Проверить уши, нос, cheek/jaw/chin и head-to-neck transition без изменения identity.
6. Проверить материалы и назначение всех четырёх текстур; отдельно решить, нужен ли eye-mask/eye material.
7. Проверить, нужен ли blink morph: сейчас в FBX нет shape key с blink/eye-close именем.
8. Сделать запрошенные фронтальные, 3/4, профильные и крупные планы; проверить neutral, blink, open mouth и smile.
9. Если будут внесены corrections, повторить сравнение vertex count, UV, skeleton и morph names/deltas.
10. Импортировать только отдельным тестовым asset в UE5.8 и проверить morph targets; не заменять рабочую Female B до визуального одобрения.

## Итог

Полный технический анализ реального FBX выполнен. **Лицо визуально не исправлено** и не объявляется исправленным. Без Blender нельзя безопасно подтвердить или выполнить адресные визуальные corrections. Подготовлен одноразовый pipeline для запуска в Blender 5.2.x; его кандидат будет явно помечен как неизменённый, пока не появятся проверенные коррекции.

