import bpy
FACE=['Face_Width', 'Face_Height', 'Jaw_Width', 'Jaw_Height', 'Jaw_Angle', 'Chin_Width', 'Chin_Height', 'Chin_Depth', 'Cheeks_Width', 'Cheeks_Height', 'Temples_Width', 'Eyes_Size', 'Eyes_Spacing', 'Eyes_Height', 'Eyes_Tilt', 'Eyes_Depth', 'Brows_Height', 'Brows_Width', 'Nose_Overall', 'Nose_Width', 'Nose_Length', 'Nose_Bridge', 'Nose_Tip', 'Mouth_Width', 'Mouth_Height', 'Lips_Fullness', 'Upper_Lip_Fullness', 'Lower_Lip_Fullness', 'Ears_Size', 'Ears_Length', 'Ears_Angle', 'Face_Asymmetry', 'Upper_Lid', 'Lower_Lid', 'Nose_Projection', 'Brows_Angle']
o=next((x for x in bpy.context.scene.objects if x.type=='MESH' and x.data.shape_keys),None)
if not o: raise RuntimeError('Female B mesh with shape keys not found')
missing=[n for n in FACE if n not in o.data.shape_keys.key_blocks]
if missing: raise RuntimeError('Missing: '+', '.join(missing))
for kb in o.data.shape_keys.key_blocks: kb.value=0
for i,n in enumerate(FACE):
 kb=o.data.shape_keys.key_blocks[n];f=1+i*10;kb.keyframe_insert('value',frame=f-1);kb.value=.45;kb.keyframe_insert('value',frame=f+3);kb.value=0;kb.keyframe_insert('value',frame=f+7)
bpy.context.scene.frame_start=1;bpy.context.scene.frame_end=1+len(FACE)*10
print('v212.1E face visual QA ready',len(FACE))
