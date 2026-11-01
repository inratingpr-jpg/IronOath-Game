IRONOATH PART 4 — V212.2 ROAD & RIVER GEOGRAPHY

База: V212.1 WORLD GEOGRAPHY SCULPT.
Мир: 16 x 9 км. Master terrain: 4033 x 2269.

СДЕЛАНО
- 43 дороги переведены в design-профили с тремя исторически правдоподобными классами: REGIONAL / LOCAL / CONNECTOR;
- старые проблемные XY-маршруты разрешено менять только там, где V212.1 пометил их REVIEW/REROUTE_REQUIRED;
- для крутых участков строится более пологий путь/серпантин;
- целевой продольный уклон: regional 10°, local 12°, connector 14°;
- под дорогами создан узкий terrain roadbed, но вода не засыпается;
- все пересечения дороги/вода вычислены в world coordinates;
- мелкие пересечения помечены как FORD_CANDIDATE только до проверки реальной глубины;
- остальные пересечения получают BRIDGE/FERRY/REROUTE review;
- из существующего water footprint извлечены river centerline flow-сегменты;
- направление течения определяется по V212.2 terrain, но WaterBody surface Z/depth ещё не считается финальным;
- D8 drainage analysis пересчитан после дорожного sculpt.

РЕЗУЛЬТАТ
Road final PASS/REVIEW/MANUAL: 38/5/0
XY изменено у дорог: 27 / 43
Road-water crossings: 0
River flow segments: 39
D8 overlap existing water: 0.3464

ВАЖНО
Это географический и spline-design pass. Он не создаёт готовые UE5 Bridge/WaterBody .uasset и не знает фактическую глубину воды.
