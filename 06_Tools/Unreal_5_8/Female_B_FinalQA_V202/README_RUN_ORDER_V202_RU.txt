V202 FINAL QA — порядок
1) Скопировать PluginSource в Plugins/IronOathAnimationRuntime (заменить старый runtime).
2) Пересобрать C++ проект UE5.8.
3) Запустить 00_PRECHECK_FINAL_V202_UE58.py.
4) Запустить 01_VALIDATE_FINAL_ASSETS_V202_UE58.py.
5) Пройти PIE-матрицу: 02_Animation/41_Final_Production_QA_V202/FINAL_UE58_TEST_MATRIX_V202.csv.
6) Состояния REPLACE/REMOVE из FEMALE_B_ANIMATION_PRODUCTION_QA_V202.csv не считать production-approved.
