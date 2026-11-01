IRONOATH V212.8.3 — ROAD & MOUNTAIN PASS CONFORM

1. Импортировать V212.8.3 terrain (pass saddles heightfield).
2. ROADS_CONFORMED_LOCAL_M_V212_8_3.geojson / DT_IO_RoadSplineControlPoints_V212_8_3.csv — авторитетные spline centerlines.
3. Классы:
   cart_road: 4.5m, обычная дорога;
   mountain_road: 3.2m;
   pack_trail: 2.2m;
   steep_pack_trail: 1.8m.
4. Global terrain НЕ вырезается вдоль всей дороги. Для UE Landscape Spline применять только локальный micro-conform по width/falloff из таблицы.
5. Шесть mountain pass используют новые широкие естественные седловины. Старые Z перевалов V208 запрещены.
6. Никаких fake .uasset в архиве нет.
