IRONOATH v212 PART 3 — FIX17 / V196
CLIMBING / LADDER SYSTEM

Добавлено:
- UIronOathLadderComponent для лестницы;
- UIronOathClimbingComponent для Character;
- вход и выход снизу/сверху;
- idle / climb up / climb down / fast climb;
- rung phase;
- цели рук/ног на перекладинах;
- AnimInstance bridge в Component Space;
- FullBodyClimb Slot + 4 transition Montage;
- 7 scaffold sequences + BS_FemaleB_Ladder_V196;
- climb отменяется при death/ragdoll;
- Climbing выше Swimming/Fall/Ground в AnimGraph;
- Weapon Hand IK/Combat подавляются на лестнице, пальцы -> RopeGrip.

Runtime: IronOathAnimationRuntime 1.15.0. Skeleton topology: без изменений.
Motion Warping не является обязательной compile-зависимостью V196, но рекомендован для финального root-motion совмещения EnterTop/ExitTop.
