# IronOath v183 - validate anti-slide curve/runtime prerequisites in Unreal Engine 5.8
import unreal
CORE="/Game/IronOath/Characters/Female/Animations/RealCore"
CHECK=["A_FemaleB_Idle","A_FemaleB_Walk_Fwd","A_FemaleB_Run_Fwd","A_FemaleB_Sprint_Fwd","A_FemaleB_Crouch_Idle","A_FemaleB_Crouch_Walk"]

def log(x): unreal.log("[IronOath v183 VALIDATE] "+str(x))
def err(x): unreal.log_error("[IronOath v183 VALIDATE] "+str(x))

def curve_names(seq):
    try: return set(str(x) for x in unreal.AnimationLibrary.get_animation_curve_names(seq,unreal.RawCurveTrackTypes.RCT_FLOAT))
    except Exception:
        try: return set(str(x) for x in unreal.AnimationLibrary.get_animation_curve_names(seq))
        except Exception: return set()

def main():
    failures=[]
    for n in CHECK:
        seq=unreal.load_asset(CORE+"/"+n)
        if not seq:
            failures.append(n+":missing"); continue
        names=curve_names(seq)
        for c in ("FootPlant_L","FootPlant_R"):
            if c not in names:
                failures.append(n+":"+c+":missing")
                continue
            try:
                times,values=unreal.AnimationLibrary.get_float_keys(seq,c)
                if len(times)<2 or len(times)!=len(values): failures.append(n+":"+c+":bad_keys")
                if any(float(v)<-0.001 or float(v)>1.001 for v in values): failures.append(n+":"+c+":out_of_range")
            except Exception as ex:
                failures.append(n+":"+c+":read_error")
        log("checked: "+n)
    if failures:
        for x in failures: err(x)
        raise RuntimeError("V183 validation failed: %d issues"%len(failures))
    log("PASS: required FootPlant curves exist and are 0..1.")
    log("PIE visual QA still required: 170 walk, 380 run, 600 sprint, 150 crouch; verify planted foot drift stays under ~3 cm on flat ground.")
main()
