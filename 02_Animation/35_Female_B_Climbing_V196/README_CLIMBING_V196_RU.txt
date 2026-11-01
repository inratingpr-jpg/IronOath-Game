IRONOATH V196 — LADDER CLIMBING

Добавлено:
- UIronOathLadderComponent для объектов лестниц;
- UIronOathClimbingComponent на персонаже;
- вход снизу/сверху, пауза, подъем/спуск, выход снизу/сверху;
- Fast Climb;
- rung phase + 4 world-space IK targets;
- AnimInstance bridge в component space;
- приоритет Climbing выше Swimming/Ground Locomotion;
- Combat/Weapon Hand IK отключается на лестнице, Finger Grip -> EdgeGrip;
- death/ragdoll отменяет climb;
- 7 technical sequences, 1 Blend Space, 4 transition Montages;
- Motion Warping рекомендован для финального top/bottom root-motion polish.

ВАЖНО: V196 использует MOVE_Flying как безопасный UE5.8 scaffold движения по лестнице. Для окончательного competitive multiplayer при необходимости можно позже заменить его на собственный CharacterMovement MOVE_Custom с prediction, сохранив весь AnimBP/API контракт V196.
