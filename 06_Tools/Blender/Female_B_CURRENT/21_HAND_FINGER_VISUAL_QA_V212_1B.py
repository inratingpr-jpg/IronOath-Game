# IronOath v212.1B — Hand/Finger visual QA helper
import bpy, json
from pathlib import Path
EXPECTED=['thumb_01_l','thumb_02_l','thumb_03_l','thumb_01_r','thumb_02_r','thumb_03_r','index_01_l','index_02_l','index_03_l','index_01_r','index_02_r','index_03_r','middle_01_l','middle_02_l','middle_03_l','middle_01_r','middle_02_r','middle_03_r','ring_01_l','ring_02_l','ring_03_l','ring_01_r','ring_02_r','ring_03_r','pinky_01_l','pinky_02_l','pinky_03_l','pinky_01_r','pinky_02_r','pinky_03_r']
arms=[o for o in bpy.context.scene.objects if o.type=='ARMATURE']
if not arms: raise RuntimeError('No armature in scene')
arm=arms[0]
missing=[n for n in EXPECTED if n not in arm.data.bones]
if missing: raise RuntimeError('Missing finger bones: '+', '.join(missing))
print('IRONOATH v212.1B: 30/30 finger bones found. Visual QA: relaxed/fist/grips/bow. Do not rename bones or change hierarchy.')
