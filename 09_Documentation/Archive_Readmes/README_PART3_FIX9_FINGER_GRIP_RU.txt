IRONOATH v212 PART 3 — FIX9 / V188
FINGER GRIP / 30-BONE HAND POSES

ДОБАВЛЕНО
- 30 finger bones используются процедурно;
- 27 существующих hand poses V150 подключены к runtime;
- новый knife1H = всего 28 профилей;
- автоматическая поза пальцев по V187 GripMode;
- ручные жесты/позы: Fist, OpenPalm, PointIndex и др.;
- плавное смешивание отдельно для левой/правой руки;
- plugin 1.7.0.

ПОРЯДОК
V185 locomotion -> V186 Aim/Look -> V187 arm Hand IK -> V188 Finger Control Rig.

ВАЖНО
V188 не меняет скелет. Локальные оси сгиба пальцев нельзя честно угадать только по именам bones, поэтому FINGER_BONE_CALIBRATION_V188.json содержит диапазоны углов, а flexion/spread axis нужно один раз визуально проверить в UE5.8. После этого все 28 профилей работают через normalized channels.
