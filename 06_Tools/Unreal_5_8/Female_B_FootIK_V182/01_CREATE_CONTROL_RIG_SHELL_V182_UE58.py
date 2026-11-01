# IronOath v182 - create Female B Foot IK Control Rig shell in UE5.8
# Creates the rig asset and named effectors used by the v134/v143 contract.
import unreal
MESH="/Game/IronOath/Characters/Female/SKM_IronOath_Female_B"
OUT="/Game/IronOath/Characters/Female/Animations/IK"
RIG=OUT+"/CR_FemaleB_FootIK"

def warn(x): unreal.log_warning("[IronOath v182 ControlRig] "+str(x))
def log(x): unreal.log("[IronOath v182 ControlRig] "+str(x))

def add_transform_control(rig,name):
    h=rig.get_hierarchy(); hc=rig.get_hierarchy_controller()
    key=unreal.RigElementKey(name=unreal.Name(name), type=unreal.RigElementType.CONTROL)
    try:
        if h.contains(key): return key
    except Exception: pass
    settings=unreal.RigControlSettings()
    try: settings.set_editor_property("control_type", unreal.RigControlType.TRANSFORM)
    except Exception: pass
    try: settings.set_editor_property("animation_type", unreal.RigControlAnimationType.ANIMATION_CONTROL)
    except Exception: pass
    try: settings.set_editor_property("shape_visible", False)
    except Exception: pass
    value=unreal.RigHierarchy.make_control_value_from_transform(unreal.Transform())
    return hc.add_control(unreal.Name(name), unreal.RigElementKey(), settings, value, True, False)

def main():
    mesh=unreal.load_asset(MESH)
    if not mesh: raise RuntimeError("Female B mesh missing: "+MESH)
    unreal.EditorAssetLibrary.make_directory(OUT)
    rig=unreal.load_asset(RIG)
    if not rig:
        unreal.load_module("ControlRigDeveloper")
        temp=unreal.ControlRigBlueprintFactory.create_control_rig_from_skeletal_mesh_or_skeleton(mesh,False)
        if not temp: raise RuntimeError("Could not create Control Rig from Female B mesh")
        old=temp.get_path_name().split('.')[0]
        if old!=RIG:
            if unreal.EditorAssetLibrary.does_asset_exist(RIG): unreal.EditorAssetLibrary.delete_asset(RIG)
            if not unreal.EditorAssetLibrary.rename_asset(old,RIG):
                warn("Could not rename generated Control Rig to "+RIG+"; current="+old)
            rig=unreal.load_asset(RIG) or temp
    try: rig.set_preview_mesh(mesh,True)
    except Exception:
        try: unreal.ControlRigBlueprintLibrary.set_preview_mesh(rig,mesh,True)
        except Exception as e: warn("preview mesh: "+str(e))
    created=[]
    for n in ("CTRL_FootIK_L","CTRL_FootIK_R","CTRL_PelvisIK"):
        try:
            k=add_transform_control(rig,n); created.append(str(k))
        except Exception as e: warn("control %s: %s"%(n,e))
    try:
        rig.set_editor_property("blueprint_description","IronOath Female B Foot IK V182 shell. Runtime targets come from UIronOathFemaleBAnimInstance. Wire TwoBoneIK solve per FOOT_IK_ANIMGRAPH_CONTRACT_V182.json.")
    except Exception: pass
    try: unreal.ControlRigBlueprintLibrary.request_control_rig_init(rig)
    except Exception: pass
    unreal.EditorAssetLibrary.save_loaded_asset(rig)
    log("DONE rig=%s controls=%s"%(rig.get_path_name(),created))
    log("Open FOOT_IK_ANIMGRAPH_CONTRACT_V182.json for the solve graph. Runtime traces are already in the V182 plugin source.")
main()
