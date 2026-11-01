IRONOATH PART 4 — V211.9 MINE UE5 ART / IMPLEMENTATION PASS

База: V211.8. Количество шахт и распределение руды НЕ изменены.

Сделано:
- 22 rock-shell mesh для входов (GLB/OBJ).
- 22 terrain cutter helper volume.
- Landscape Visibility planning mask 4096x2304 + точные world-space cut polygons.
- Vegetation exclusion mask и реально очищенные копии instance CSV.
- Simple collision proxy meshes (UCX style).
- NavMesh floor proxy meshes + world-space corridor metadata.
- UE5.8 implementation guide и QA.

Жёсткий канон:
- 1 шахта = 1 руда.
- 6 copper / 4 tin / 4 iron / 3 silver / 2 lead / 3 gold.
- металлическая руда на поверхности не собирается.
- природные пещеры — отдельная система.
- верёвочной механики нет.
- обязательных вертикальных шахт/лестниц нет.
- никаких вагонеток, рельсов, взрывчатки, электричества или современного шахтного оборудования.

Ограничение:
Без открытого UE5.8 Editor нельзя физически записать Landscape Visibility в .uasset. Поэтому V211.9 содержит точные маски, world-space polygons и cutter meshes для применения в проекте.
