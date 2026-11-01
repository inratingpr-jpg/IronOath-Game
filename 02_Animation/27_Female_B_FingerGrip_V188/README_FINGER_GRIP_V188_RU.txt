IRONOATH V188 — FINGER GRIP SYSTEM

V188 использует уже существующую библиотеку 27 поз рук V150 и добавляет отдельный knife1H. Всего runtime-профилей: 28.

Автоматическая привязка к V187:
- None: relaxed / relaxed
- Knife: relaxed / knife1H
- Sword: relaxed / sword1H
- Axe: twoHandSupport / axe1H
- Pickaxe: pickaxeSupport / pickaxePrimary
- Spear: spearSupport / spearPrimary

Есть ручные позы/жесты: fist, openPalm, pointIndex, bottleSmall, medicinePinch, carryBox, torchGrip, fishing и остальные профили V150.

ВАЖНО: V188 не угадывает локальную ось сгиба пальцев. 30 bones подтверждены, но их реальная локальная orientation должна один раз визуально калиброваться в UE5.8 Control Rig. После этого normalized curl/spread/opposition дают стабильные хваты на всех предметах.
