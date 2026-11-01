IRONOATH v212 PART 3 — V202 FINAL ANIMATION QA / PRODUCTION PASS

База: V201 Historical China.
Runtime package: 1.21.0.
Setting lock: Китай XII века, Song/Jin survival baseline.

ИТОГ СТАТИЧЕСКОГО АУДИТА
Всего состояний: 949
KEEP: 666
POLISH: 220
REPLACE: 49
REMOVE: 14
Production-blocked (REPLACE+REMOVE): 63

V202 не маскирует scaffold-анимации как финальные. Даже KEEP требует визуального PIE-просмотра в UE5.8.

ЖЁСТКИЕ ПРАВИЛА
- Rope/vine traversal нет.
- Slide/DiveRoll/SprintVault/arcade dodge нет.
- Скалы рискованные: захват не гарантирован; stamina/speed/distance влияют; промах = падение.
- Большая скала: летальный удар => death ragdoll, без Get-Up.
- Формальное приветствие: gongshou/chashou/bow, не handshake.
- Generic 1H/2H combat не production-approved: нужен dao/jian/long-dao/polearm visual pass.
- Lute не production-approved: нужен pipa replacement.
- Portcullis/drawbridge, wall-press stealth, cinematic nonlethal takedown и hands-up surrender отключены от production approval.

КАНОНИЧЕСКИЕ ФАЙЛЫ
02_Animation/00_Master/CHARACTER_ANIMATION_RUNTIME_V202_PRODUCTION.json
02_Animation/00_Master/FEMALE_B_ANIMATION_PRODUCTION_QA_V202.csv
02_Animation/41_Final_Production_QA_V202/FINAL_BLOCKERS_V202.json
02_Animation/41_Final_Production_QA_V202/FINAL_UE58_TEST_MATRIX_V202.csv
06_Tools/Unreal_5_8/Female_B_FinalQA_V202/PluginSource

Порядок UE5.8:
1. Поставить PluginSource V202 и собрать проект.
2. Запустить 00_PRECHECK_FINAL_V202_UE58.py.
3. Запустить 01_VALIDATE_FINAL_ASSETS_V202_UE58.py.
4. PIE: пройти FINAL_UE58_TEST_MATRIX_V202.csv.
5. Только после устранения BLOCKER можно помечать PART 3 как Production Final.
