IRONOATH v212 PART 3 — FIX18 / V197
VAULT / MANTLE / CLIMB OVER OBSTACLES

Добавлено:
- UIronOathTraversalComponent;
- server-authoritative obstacle detection;
- LowVault / HighVault / MantleLow / MantleHigh / ClimbOver;
- front/top/depth/landing/capsule clearance checks;
- air-mantle с ограничением скорости падения;
- traversal автоматически отменяет combat и сбрасывает fall accumulator;
- 5 scaffold sequences + 5 Montages;
- FullBodyTraversal slot;
- Motion Warping contract TraversalTop / TraversalEnd;
- traversal имеет приоритет над Ladder/Swimming/Ground;
- максимальная стандартная высота 225 см, поэтому 3 м стена не является обычным mantle.

Runtime: IronOathAnimationRuntime 1.16.0. Skeleton topology: без изменений.
