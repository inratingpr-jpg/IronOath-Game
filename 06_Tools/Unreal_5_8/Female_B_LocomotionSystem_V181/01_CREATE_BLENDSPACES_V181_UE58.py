# IronOath v181 - create real Female B locomotion BlendSpace assets in Unreal Engine 5.8
import unreal
MESH_PATH="/Game/IronOath/Characters/Female/SKM_IronOath_Female_B"
CORE="/Game/IronOath/Characters/Female/Animations/RealCore"
OUT="/Game/IronOath/Characters/Female/Animations/Locomotion"
GROUND=OUT+"/BS_FemaleB_Grounded"
CROUCH=OUT+"/BS_FemaleB_Crouch"
REBUILD=True

def log(x): unreal.log("[IronOath v181 BlendSpace] "+str(x))
def warn(x): unreal.log_warning("[IronOath v181 BlendSpace] "+str(x))

def asset(name):
    a=unreal.load_asset(CORE+"/"+name)
    if not a: raise RuntimeError("Missing core clip: "+name+". Run V180 first.")
    return a

def set_param(obj,index,name,lo,hi,grid,wrap=False):
    params=list(obj.get_editor_property("blend_parameters"))
    p=params[index]
    for key,val in (("display_name",name),("min",float(lo)),("max",float(hi)),("grid_num",int(grid)),("snap_to_grid",False),("wrap_input",bool(wrap))):
        try: p.set_editor_property(key,val)
        except Exception as e: warn("axis property %s: %s"%(key,e))
    params[index]=p
    obj.set_editor_property("blend_parameters",params)

def add_sample(obj,anim,x,y=0.0,rate=1.0):
    pos=unreal.Vector(float(x),float(y),0.0)
    idx=-1
    try:
        idx=obj.add_sample(anim,pos)
    except Exception:
        samples=list(obj.get_editor_property("sample_data"))
        s=unreal.BlendSample()
        s.set_editor_property("animation",anim)
        s.set_editor_property("sample_value",pos)
        s.set_editor_property("rate_scale",float(rate))
        samples.append(s)
        obj.set_editor_property("sample_data",samples)
        return
    if idx is not None and int(idx)>=0 and abs(rate-1.0)>0.001:
        try:
            samples=list(obj.get_editor_property("sample_data"))
            s=samples[int(idx)]; s.set_editor_property("rate_scale",float(rate)); samples[int(idx)]=s
            obj.set_editor_property("sample_data",samples)
        except Exception as e: warn("rate scale: "+str(e))

def make_ground(mesh,skel):
    if REBUILD and unreal.EditorAssetLibrary.does_asset_exist(GROUND): unreal.EditorAssetLibrary.delete_asset(GROUND)
    if unreal.EditorAssetLibrary.does_asset_exist(GROUND): return unreal.load_asset(GROUND)
    fac=unreal.BlendSpaceFactoryNew()
    fac.set_editor_property("target_skeleton",skel); fac.set_editor_property("preview_skeletal_mesh",mesh)
    bs=unreal.AssetToolsHelpers.get_asset_tools().create_asset("BS_FemaleB_Grounded",OUT,unreal.BlendSpace,fac)
    if not bs: raise RuntimeError("Could not create "+GROUND)
    set_param(bs,0,"Direction",-180,180,8,True)
    set_param(bs,1,"Speed",0,450,6,False)
    bs.set_editor_property("loop",True)
    try: bs.set_editor_property("interpolate_using_grid",False)
    except Exception: pass
    try: bs.set_editor_property("target_weight_interpolation_speed_per_sec",7.0)
    except Exception: pass
    idle=asset("A_FemaleB_Idle")
    wf=asset("A_FemaleB_Walk_Fwd"); wb=asset("A_FemaleB_Walk_Back")
    sl=asset("A_FemaleB_Strafe_L"); sr=asset("A_FemaleB_Strafe_R")
    run=asset("A_FemaleB_Run_Fwd")
    # Duplicate idle points across cyclic direction to keep zero-speed pose stable.
    for d in (-180,-90,0,90,180): add_sample(bs,idle,d,0)
    add_sample(bs,wb,-180,170); add_sample(bs,sl,-90,170); add_sample(bs,wf,0,170); add_sample(bs,sr,90,170); add_sample(bs,wb,180,170)
    # V180 currently has only forward run. Side/back high-speed samples reuse directional clips at faster rate, avoiding an empty blend-space perimeter.
    add_sample(bs,wb,-180,380,1.35); add_sample(bs,sl,-90,380,1.35); add_sample(bs,run,0,380); add_sample(bs,sr,90,380,1.35); add_sample(bs,wb,180,380,1.35)
    try: bs.resample_data()
    except Exception: pass
    try: bs.validate_sample_data()
    except Exception: pass
    unreal.EditorAssetLibrary.save_loaded_asset(bs)
    return bs

def make_crouch(mesh,skel):
    if REBUILD and unreal.EditorAssetLibrary.does_asset_exist(CROUCH): unreal.EditorAssetLibrary.delete_asset(CROUCH)
    if unreal.EditorAssetLibrary.does_asset_exist(CROUCH): return unreal.load_asset(CROUCH)
    fac=unreal.BlendSpaceFactory1D()
    fac.set_editor_property("target_skeleton",skel); fac.set_editor_property("preview_skeletal_mesh",mesh)
    bs=unreal.AssetToolsHelpers.get_asset_tools().create_asset("BS_FemaleB_Crouch",OUT,unreal.BlendSpace1D,fac)
    if not bs: raise RuntimeError("Could not create "+CROUCH)
    set_param(bs,0,"Speed",0,180,4,False)
    bs.set_editor_property("loop",True)
    try: bs.set_editor_property("target_weight_interpolation_speed_per_sec",6.0)
    except Exception: pass
    add_sample(bs,asset("A_FemaleB_Crouch_Idle"),0)
    add_sample(bs,asset("A_FemaleB_Crouch_Walk"),150)
    try: bs.resample_data()
    except Exception: pass
    try: bs.validate_sample_data()
    except Exception: pass
    unreal.EditorAssetLibrary.save_loaded_asset(bs)
    return bs

def main():
    mesh=unreal.load_asset(MESH_PATH)
    if not mesh: raise RuntimeError("Female B mesh missing: "+MESH_PATH)
    skel=mesh.get_editor_property("skeleton")
    unreal.EditorAssetLibrary.make_directory(OUT)
    g=make_ground(mesh,skel); c=make_crouch(mesh,skel)
    unreal.EditorAssetLibrary.save_directory(OUT,only_if_is_dirty=False,recursive=True)
    log("DONE: %s samples=%s"%(GROUND,g.get_number_of_blend_samples() if hasattr(g,'get_number_of_blend_samples') else '?'))
    log("DONE: %s samples=%s"%(CROUCH,c.get_number_of_blend_samples() if hasattr(c,'get_number_of_blend_samples') else '?'))
    log("Next: 02_CREATE_ANIMBLUEPRINT_SHELL_V181_UE58.py")
main()
