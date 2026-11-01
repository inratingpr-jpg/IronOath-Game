IRONOATH v176 — UE5.8 CORRECTIVE VALIDATION

1. Импортируйте v08 FBX с Import Morph Targets = ON.
2. Выберите Skeletal Mesh Female B в Content Browser.
3. Запустите 01_VALIDATE_13_CORRECTIVES_V176_UE58.py.
4. Скрипт требует минимум 74 базовых morph targets + все 13 corrective.
5. После PASS выполните stress-pose визуальную проверку по 07_QA/14_Female_Correctives_V176/CORRECTIVE_VISUAL_QA_CHECKLIST_V176.csv.

Runtime driver можно использовать из Female_B_V170/IronOathFemaleCorrectiveDriverComponent.* — имена morph targets и thresholds совместимы.
