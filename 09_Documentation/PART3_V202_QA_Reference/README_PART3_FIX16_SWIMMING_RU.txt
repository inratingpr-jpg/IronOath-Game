IRONOATH v212 PART 3 — FIX16 / V195
SWIMMING / DIVING / UNDERWATER LOCOMOTION

Добавлено:
- UIronOathSwimmingComponent;
- UE5.8 MOVE_Swimming integration;
- surface idle/move;
- dive transition;
- underwater idle/move;
- ascend / descend;
- fast swim request;
- physics-volume water surface fallback;
- external surface Z API для WaterBody/волн;
- 14 technical animation sequences;
- 2 directional/speed swimming Blend Spaces;
- bridge variables в UIronOathFemaleBAnimInstance;
- отключение ground Foot IK/Foot Lock/StartStopPivot в воде.

Runtime: IronOathAnimationRuntime 1.14.0.
Skeleton topology: без изменений.

V194 наследованный compile-fix:
UIronOathFallDamageComponent::ResetFallState() больше не использует несуществующую FallStartZ; используется HighestAirborneZ.

Scaffold-анимации нужны для проверки системы и позже могут быть заменены качественными Blender/mocap без изменения runtime API.
