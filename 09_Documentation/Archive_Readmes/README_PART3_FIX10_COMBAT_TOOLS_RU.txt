IronOath v212 — PART 3 / FIX10 V189 — COMBAT + TOOL ANIMATIONS

Что добавлено:
- 15 процедурных UAnimSequence для ножа, меча, топора, кирки и копья.
- 15 AnimMontage shell-asset через UE5.8 AnimMontageFactory.
- точные HitWindow / CombatImpact / ComboWindow через C++ AnimNotify/AnimNotifyState.
- runtime-фазы Windup -> Active -> Recovery.
- очередь комбо без автоматического нанесения урона внутри анимационной системы.
- ToolImpact синхронизируется с Impact notify.
- V187 Hand IK и V188 Finger Grip остаются поверх поз предмета.

ВАЖНО: созданные процедурные клипы — рабочий production scaffold, а не mocap. Их можно заменить на mocap/Marketplace-анимации, сохранив те же окна Notify и runtime API.
Скелет Female B не меняется.

Порядок: plugin 1.8.0 -> compile -> 00_PRECHECK -> 01_BUILD -> 02_MONTAGES -> 03_NOTIFIES -> 04_VALIDATE -> AnimBP UpperBodyCombat slot -> PIE.
