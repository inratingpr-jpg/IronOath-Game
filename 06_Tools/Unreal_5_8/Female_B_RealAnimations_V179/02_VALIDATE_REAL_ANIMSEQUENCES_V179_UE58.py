# IronOath v179 - validate real UAnimSequence assets in UE5.8
import unreal, json
BASE="/Game/IronOath/Characters/Female/Animations/RealCore"
EXPECTED=["A_FemaleB_Idle","A_FemaleB_Walk_Fwd","A_FemaleB_Walk_Back","A_FemaleB_Run_Fwd","A_FemaleB_Sprint_Fwd","A_FemaleB_Strafe_L","A_FemaleB_Strafe_R","A_FemaleB_Jump_Start","A_FemaleB_Fall_Loop","A_FemaleB_Land_Soft","A_FemaleB_Crouch_Idle","A_FemaleB_Crouch_Walk","A_FemaleB_Turn_L_90","A_FemaleB_Turn_R_90"]
failed=[]
for n in EXPECTED:
    p=BASE+"/"+n; a=unreal.load_asset(p)
    if not a:
        failed.append(n+":missing"); continue
    if not isinstance(a,unreal.AnimSequence): failed.append(n+":not AnimSequence"); continue
    frames=int(a.get_editor_property("number_of_sampled_frames"))
    tracks=[str(x) for x in a.get_editor_property("animation_track_names")]
    length=float(a.get_editor_property("sequence_length"))
    if frames<2 or length<=0: failed.append(n+":empty")
    if len(tracks)<5: failed.append(n+":tracks<5")
    unreal.log("[v179 QA] %s frames=%s len=%.3f tracks=%s"%(n,frames,length,len(tracks)))
if failed:
    raise RuntimeError("V179 REAL ANIMATION QA FAILED: "+", ".join(failed))
unreal.log("[IronOath v179 QA] PASS: 14 real AnimSequence assets present and non-empty")
