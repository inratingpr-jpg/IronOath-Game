# IronOath v181 - assign ABP_FemaleB to selected Female B actor(s) in the open UE5.8 level
import unreal
ABP_PATH="/Game/IronOath/Characters/Female/Animations/ABP_FemaleB"
TARGET_MESH="/Game/IronOath/Characters/Female/SKM_IronOath_Female_B"

def obj_path(o):
    try: return o.get_path_name()
    except Exception: return str(o)

def main():
    bp=unreal.load_asset(ABP_PATH)
    if not bp: raise RuntimeError("ABP_FemaleB missing. Run V181 creation scripts first.")
    cls=unreal.BlueprintEditorLibrary.generated_class(bp)
    if not cls: raise RuntimeError("ABP_FemaleB has no generated class; compile it first.")
    actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_selected_level_actors()
    if not actors: raise RuntimeError("Select the Female B Character/Actor in the level, then run this script.")
    applied=0
    for actor in actors:
        comps=actor.get_components_by_class(unreal.SkeletalMeshComponent)
        for comp in comps:
            mesh=None
            try: mesh=comp.get_skinned_asset()
            except Exception:
                try: mesh=comp.get_editor_property("skeletal_mesh_asset")
                except Exception:
                    try: mesh=comp.get_editor_property("skeletal_mesh")
                    except Exception: pass
            if mesh and obj_path(mesh)!=TARGET_MESH:
                continue
            try:
                comp.set_animation_mode(unreal.AnimationMode.ANIMATION_BLUEPRINT)
            except Exception:
                try: comp.set_editor_property("animation_mode",unreal.AnimationMode.ANIMATION_BLUEPRINT)
                except Exception: pass
            try:
                comp.set_anim_instance_class(cls)
            except Exception:
                try: comp.set_editor_property("anim_class",cls)
                except Exception as e:
                    unreal.log_warning("[IronOath v181 Apply] Could not set AnimClass on %s: %s"%(actor.get_name(),e)); continue
            applied+=1
            unreal.log("[IronOath v181 Apply] ABP_FemaleB -> %s / %s"%(actor.get_name(),comp.get_name()))
    if not applied:
        raise RuntimeError("No selected SkeletalMeshComponent using SKM_IronOath_Female_B was found.")
    unreal.log("[IronOath v181 Apply] DONE. Applied to %d component(s). Test in PIE."%applied)
main()
