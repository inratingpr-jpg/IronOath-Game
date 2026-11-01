# IronOath v181 - create/update ABP_FemaleB shell for Unreal Engine 5.8
# If IronOathAnimationRuntime plugin is loaded, the AnimBP inherits its native locomotion AnimInstance.
import unreal
MESH_PATH="/Game/IronOath/Characters/Female/SKM_IronOath_Female_B"
OUT="/Game/IronOath/Characters/Female/Animations"
ABP_PATH=OUT+"/ABP_FemaleB"
NATIVE_CLASS="/Script/IronOathAnimationRuntime.IronOathFemaleBAnimInstance"
FLOATS=["Speed","Direction","VerticalSpeed","Acceleration","YawDelta"]
BOOLS=["bIsInAir","bIsCrouching","bIsSprinting","bShouldMove","bJustLanded","bHardLand","bTurnLeft90","bTurnRight90"]

def log(x): unreal.log("[IronOath v181 AnimBP] "+str(x))
def warn(x): unreal.log_warning("[IronOath v181 AnimBP] "+str(x))

def load_native():
    try: return unreal.load_class(None,NATIVE_CLASS)
    except Exception: return None

def add_var(bp,name,type_name):
    existing=set(str(x) for x in unreal.BlueprintEditorLibrary.list_member_variable_names(bp,False))
    if name in existing: return
    t=unreal.BlueprintEditorLibrary.get_basic_type_by_name(type_name)
    if unreal.BlueprintEditorLibrary.add_member_variable(bp,name,t):
        try: unreal.BlueprintEditorLibrary.set_blueprint_variable_category(bp,name,unreal.Text("IronOath|Locomotion"))
        except Exception: pass

def create_bp(mesh,skel,parent):
    fac=unreal.AnimBlueprintFactory()
    fac.set_editor_property("target_skeleton",skel)
    fac.set_editor_property("preview_skeletal_mesh",mesh)
    fac.set_editor_property("parent_class",parent)
    bp=unreal.AssetToolsHelpers.get_asset_tools().create_asset("ABP_FemaleB",OUT,unreal.AnimBlueprint,fac)
    return bp

def main():
    mesh=unreal.load_asset(MESH_PATH)
    if not mesh: raise RuntimeError("Female B mesh missing: "+MESH_PATH)
    skel=mesh.get_editor_property("skeleton")
    native=load_native()
    bp=unreal.load_asset(ABP_PATH)
    if not bp:
        bp=create_bp(mesh,skel,native or unreal.AnimInstance)
        if not bp: raise RuntimeError("Could not create "+ABP_PATH)
    try:
        bp.set_editor_property("blueprint_description","IronOath Female B locomotion V181. LocomotionSM contract: 02_Animation/20_Female_B_Locomotion_System_V181.")
    except Exception: pass
    parent=unreal.BlueprintEditorLibrary.get_blueprint_parent_class(bp)
    parent_name=str(parent)
    if native and native==parent:
        log("Native runtime parent active: UIronOathFemaleBAnimInstance. Variables update automatically.")
    elif native and native!=parent:
        warn("Plugin is loaded but existing ABP has another parent. Reparent ABP_FemaleB to IronOathFemaleBAnimInstance in Class Settings, or recreate the ABP.")
    else:
        warn("IronOathAnimationRuntime plugin not loaded. Creating Blueprint variables as a safe fallback; they still need update logic until plugin is enabled.")
        for n in FLOATS: add_var(bp,n,"real")
        for n in BOOLS: add_var(bp,n,"bool")
    ok=unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    unreal.EditorAssetLibrary.save_loaded_asset(bp)
    graphs=[str(x) for x in unreal.BlueprintEditorLibrary.list_graph_names(bp)]
    log("ABP_FemaleB compile=%s parent=%s graphs=%s"%(ok,parent_name,graphs))
    log("BlendSpaces are ready. Build AnimGraph > LocomotionSM using LOCOMOTION_STATE_MACHINE_CONTRACT_V181.json, then run validator.")
main()
