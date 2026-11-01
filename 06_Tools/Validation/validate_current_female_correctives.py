from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[2]
run=ROOT/'06_Tools/Blender/Female_B_CURRENT/RUN_FEMALE_B_CURRENT.bat'
author=ROOT/'06_Tools/Blender/Female_B_CURRENT/04_AUTHOR_13_CORRECTIVES_CURRENT.py'
reimp=ROOT/'06_Tools/Blender/Female_B_CURRENT/05_REIMPORT_VALIDATE_CORRECTIVES_CURRENT.py'
profile=ROOT/'01_Character/04_Morphs/V176_Corrective_Sculpts/FEMALE_B_CORRECTIVE_SCULPT_PROFILES_V176.json'
missing=[str(p.relative_to(ROOT)) for p in (run,author,reimp,profile) if not p.exists()]
if missing:
 print('FAIL missing:',*missing,sep='\n- ');sys.exit(1)
data=json.loads(profile.read_text(encoding='utf-8'))
# accept list/dict schemas and require 13 named corrective targets
text=profile.read_text(encoding='utf-8')
names=['Corrective_Shoulder_Raise_L','Corrective_Shoulder_Raise_R','Corrective_Elbow_Flex_L','Corrective_Elbow_Flex_R','Corrective_Knee_Flex_L','Corrective_Knee_Flex_R','Corrective_Squat_Pelvis','Corrective_Lunge_Hip_L','Corrective_Lunge_Hip_R','Corrective_Torso_Twist_L','Corrective_Torso_Twist_R','Corrective_Torso_Bend_Fwd','Corrective_Seated_Hip']
absent=[n for n in names if n not in text]
if absent:
 print('FAIL profile names:',absent);sys.exit(2)
print('PASS CURRENT FEMALE CORRECTIVES: 13/13')
