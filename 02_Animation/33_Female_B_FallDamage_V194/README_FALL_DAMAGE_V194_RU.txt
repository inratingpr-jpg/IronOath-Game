IronOath Female B — Fall Damage V194 / FIX15

Система классифицирует посадку по фактической скорости падения.
Safe: без урона.
HardLanding: full-body hard landing.
LandingRoll: только в заданном диапазоне скорости и при достаточной горизонтальной скорости; уменьшает fall damage.
Knockdown: живой V193 ragdoll с последующим Get-Up, если персонаж пережил урон.
Lethal: сервер принудительно ставит Health=0 и сразу запускает Death Ragdoll. Recovery запрещён.

Fall damage обходит Block / Parry / Armor, но уважает bInvulnerable.
