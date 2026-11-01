# IronOath v180 - validate real Female B core UAnimSequence assets in Unreal Engine 5.8
import unreal, math

TARGET_MESH = "/Game/IronOath/Characters/Female/SKM_IronOath_Female_B"
BASE = "/Game/IronOath/Characters/Female/Animations/RealCore"
FPS = 30.0
EXPECTED = {
    "A_FemaleB_Idle":120,
    "A_FemaleB_Walk_Fwd":30,
    "A_FemaleB_Walk_Back":30,
    "A_FemaleB_Run_Fwd":24,
    "A_FemaleB_Sprint_Fwd":18,
    "A_FemaleB_Strafe_L":24,
    "A_FemaleB_Strafe_R":24,
    "A_FemaleB_Jump_Start":15,
    "A_FemaleB_Fall_Loop":30,
    "A_FemaleB_Land_Soft":15,
    "A_FemaleB_Land_Hard":18,
    "A_FemaleB_Crouch_Idle":60,
    "A_FemaleB_Crouch_Walk":36,
    "A_FemaleB_Turn_L_90":21,
    "A_FemaleB_Turn_R_90":21,
}
MIN_TRACKS = 8
LENGTH_TOLERANCE = 1.5 / FPS


def path_of(obj):
    if not obj:
        return ""
    try:
        return obj.get_path_name()
    except Exception:
        try:
            return unreal.SystemLibrary.get_path_name(obj)
        except Exception:
            return str(obj)


def main():
    failed=[]
    mesh=unreal.load_asset(TARGET_MESH)
    if not mesh:
        raise RuntimeError("V180 QA: target mesh missing: "+TARGET_MESH)
    target_skel=mesh.get_editor_property("skeleton")
    target_skel_path=path_of(target_skel)

    for name,duration_frames in EXPECTED.items():
        p=BASE+"/"+name
        a=unreal.load_asset(p)
        if not a:
            failed.append(name+":missing")
            continue
        if not isinstance(a,unreal.AnimSequence):
            failed.append(name+":not AnimSequence")
            continue
        try:
            sampled=int(a.get_editor_property("number_of_sampled_frames"))
        except Exception:
            sampled=-1
        try:
            tracks=[str(x) for x in a.get_editor_property("animation_track_names")]
        except Exception:
            tracks=[]
        try:
            length=float(a.get_editor_property("sequence_length"))
        except Exception:
            length=-1.0
        try:
            skel=a.get_editor_property("skeleton")
            skel_path=path_of(skel)
        except Exception:
            skel_path=""

        expected_len=duration_frames/FPS
        if sampled < 2 or length <= 0:
            failed.append(name+":empty")
        if len(tracks) < MIN_TRACKS:
            failed.append(name+":tracks<%d"%MIN_TRACKS)
        if length > 0 and abs(length-expected_len) > LENGTH_TOLERANCE:
            failed.append("%s:length %.3f expected %.3f"%(name,length,expected_len))
        if target_skel_path and skel_path and target_skel_path != skel_path:
            failed.append(name+":wrong skeleton")

        unreal.log("[v180 QA] %s sampled=%s len=%.3f expected=%.3f tracks=%s skeleton=%s" %
                   (name,sampled,length,expected_len,len(tracks),skel_path))

    if failed:
        raise RuntimeError("V180 REAL ANIMATION QA FAILED: "+", ".join(failed))
    unreal.log("[IronOath v180 QA] PASS: 15 core AnimSequence assets present, non-empty, duration-checked and bound to Female B skeleton")

main()
