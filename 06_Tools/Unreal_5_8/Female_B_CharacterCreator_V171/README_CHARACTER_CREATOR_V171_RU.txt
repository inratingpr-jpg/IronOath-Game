IRONOATH v171 — FEMALE CHARACTER CREATOR UI FINAL

Что готово:
- 5 вкладок: Лицо / Тело / Волосы / Цвета / Пресеты.
- 74 base Morph Target из v161/v162.
- 20 слотов женских причёсок.
- отдельная camera state редактора: 360° orbit, face/body focus, wheel zoom.
- local save/load + JSON import/export schemaVersion 21.
- Reset / Random / Save & Start.

UE5 binding:
1. Импортировать v06 production candidate или v07 corrective candidate.
2. Использовать IronOathFemaleMorphRuntimeComponent из v162.
3. Creator Camera не должна наследовать игровую third-person camera. Сделать отдельный SpringArm/CameraActor или Preview Scene.
4. Face focus: target Head/neck_01, distance около 92 cm. Body focus: pelvis/spine_02 midpoint, distance около 310 cm.
5. Orbit не вращает Skeletal Mesh; вращается камера вокруг preview pivot.
6. Save & Start сохраняет preset и применяет его к игровому персонажу.

ВАЖНО: WebPreview остаётся диагностическим 2D preview. Настоящая 3D геометрия меняется только после импорта FBX с реальными Morph Targets в UE5.
