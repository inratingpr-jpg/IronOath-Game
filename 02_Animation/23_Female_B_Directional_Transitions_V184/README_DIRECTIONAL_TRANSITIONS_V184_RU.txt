IRONOATH v184 — FEMALE B START / STOP / PIVOT + DIRECTIONAL LOCOMOTION

База: FIX4/V183. Скелет Female B НЕ изменяется.

Что добавляет V184:
- определение старта движения с места;
- определение торможения после отпускания ввода;
- прогноз оставшейся дистанции торможения StopDistancePredicted;
- DesiredDirection и угол между текущим движением и новым вводом;
- pivot 135–180 градусов с отдельными Left/Right/180 флагами;
- 12 реальных transition AnimationSequence assets, создаваемых в UE5.8;
- 3 directional BlendSpace: Start, Stop и Pivot;
- DistanceToStop curve на Stop-анимациях для опционального UE5.8 Distance Matching;
- Foot Lock из V183 автоматически снимается на dynamic pivot;
- LocomotionPlayRate во время Start/Stop/Pivot возвращается к 1.0, чтобы не искажать короткие transition-клипы.

ПОРЯДОК В UE5.8:
1. Закрыть Editor. Заменить IronOathAnimationRuntime на PluginSource из V184.
2. Пересобрать проект и открыть Editor.
3. Запустить 00_PRECHECK_DIRECTIONAL_V184_UE58.py.
4. Запустить 01_BUILD_TRANSITION_ANIMS_V184_UE58.py.
5. Запустить 02_CREATE_TRANSITION_BLENDSPACES_V184_UE58.py.
6. В ABP_FemaleB добавить StartDirectional / StopDirectional / PivotDirectional по DIRECTIONAL_TRANSITION_ANIMGRAPH_CONTRACT_V184.json.
7. Для простого варианта Stop использовать BS_FemaleB_Stop_Directional. Для варианта Distance Matching сначала включить UE5.8 plugin Animation Locomotion Library и перезапустить Editor; затем SequenceEvaluator + Distance Match To Target, Curve=DistanceToStop, Distance=StopDistancePredicted.
8. Запустить 03_VALIDATE_DIRECTIONAL_V184_UE58.py.
9. PIE: проверить старт F/B/L/R, остановку с Walk/Run/Sprint и резкий разворот 135–180°.

ВАЖНО:
- CharacterMovement остаётся источником реального движения; transition-клипы in-place.
- FIX3 продолжает отвечать за высоту/наклон стоп и pelvis.
- FIX4 продолжает отвечать за anti-slide.
- V184 не подменяет анимации Motion Matching. Motion Matching имеет смысл позже, когда будет большой набор качественных mocap locomotion clips.

ПРИМЕЧАНИЕ DISTANCE MATCHING: V184 Stop-анимации in-place, поэтому DistanceToStop задан вручную как стартовая калибровочная кривая, а не извлечён из root motion. После PIE её нужно подогнать под фактическое CharacterMovement braking.
