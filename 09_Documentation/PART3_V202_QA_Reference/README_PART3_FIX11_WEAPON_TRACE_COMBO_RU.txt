IronOath v212 — PART 3 / FIX11 V190 — WEAPON TRACE + HIT DETECTION + COMBO CONTROLLER

Что добавлено:
- UIronOathWeaponTraceComponent: swept-sphere trace вдоль оружия между Trace_Base и Trace_Tip.
- 4–6 samples по длине оружия + sphere radius по профилю Knife/Sword/Axe/Pickaxe/Spear.
- защита от повторного попадания: один Actor учитывается только один раз за swing.
- SwingSerial и UniqueHitCount для отладки/геймплея.
- authority-only режим включён по умолчанию: hit detection предназначен для server/gameplay authority.
- V189 IronOath Hit Window автоматически включает/выключает Weapon Trace, если компонент найден на владельце mesh.
- UIronOathCombatComboComponent: Light/Heavy input buffer, цепочки Knife/Sword/Axe/Pickaxe/Spear, автозагрузка V189 montages.
- OnCombatHitConfirmed возвращает рекомендованный hit-stop, но runtime НЕ меняет Global Time Dilation автоматически.
- никакой ApplyDamage внутри AnimNotify/AnimationRuntime нет — damage остаётся в gameplay/server слое.
- V190 также исправляет найденный packaging-дефект V189: literal \n в combat-блоке IronOathFemaleBAnimInstance.cpp преобразованы обратно в реальные переводы строк.

ОБЯЗАТЕЛЬНО НА МОДЕЛИ ОРУЖИЯ:
Trace_Base — начало рабочей части оружия.
Trace_Tip  — конец рабочей части/остриё.
Для V187 Hand IK также сохраняются Grip_R / Grip_L.

Для теста сначала достаточно Knife/Sword/Axe/Pickaxe/Spear mesh с двумя trace sockets.
Скелет Female B не меняется.

Порядок: plugin 1.9.0 -> compile -> 00_PRECHECK -> настроить Trace_Base/Trace_Tip -> добавить два компонента на Character -> 01_VALIDATE -> PIE/server test.
