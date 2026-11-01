IRONOATH PART 3 / FIX16 / V195 — SWIMMING + DIVING

V195 добавляет UIronOathSwimmingComponent и полный animation bridge для поверхности/подводного движения.
Основа движения — штатный UE5.8 CharacterMovement MOVE_Swimming. Это сохраняет стандартную сетевую prediction/replication модель Character.

ВАЖНО ПО ВОДЕ:
1) Для обычного PhysicsVolume включите Water Volume — компонент попробует получить поверхность из верхней границы volume.
2) Для WaterBody, волн и нестатической поверхности передавайте фактический Z воды через SetExternalWaterSurface().
3) V195 намеренно НЕ требует Water Plugin, чтобы не ломать проект, где вода пока реализована иначе.

ANIMGRAPH PRIORITY:
Death/Ragdoll > Recovery > Swimming > Fall/Landing > Ground Locomotion.
В Swimming ветке Foot IK, Foot Lock, Ground Start/Stop/Pivot и ground directional warp не используются.

14 создаваемых scaffold-клипов — технические. Механику можно проверить сразу, а финальные движения позже заменить Blender/mocap без переписывания runtime.
