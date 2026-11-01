IRONOATH — UE5.8 WORLD IMPORT

Heightmap:
4033 x 2269 vertices
32 x 18 Landscape Components
2x2 sections/component
63 quads/section
X/Y scale = 396.825397 cm
Z scale = 320.3125
Landscape Actor Z = +81000 cm

Это соответствует:
X = -8000..+8000 м
Y = -4500..+4500 м
encoded height range = -10..1630 м.

После Landscape:
1) включить World Partition для карты;
2) импортировать дороги из DT_IO_RoadSplineControlPoints_V212_9_2.csv;
3) проверить 6 перевалов;
4) расставить 22 шахты и 5 пещер по текущим POI;
5) восстановить реки/озёра/3 оазиса;
6) только после этого делать PCG/biome dressing.

Важно:
- V212.9.1 terrain — frozen macro terrain.
- V212.9.2 меняет только 4 road splines.
- никаких глобальных выемок terrain под дорогу.
