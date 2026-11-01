# IronOath v143 - Target IK Rig creation for Female B
# Run INSIDE Unreal Editor 5.8 Python after importing the fixed FBX as a Skeletal Mesh.
# This creates/updates the TARGET IK Rig only. It does not fabricate animation sequences.
import unreal

TARGET_MESH = "/Game/IronOath/Characters/Female/SKM_IronOath_Female_B"
IKRIG_PACKAGE = "/Game/IronOath/Characters/Female/Rigs"
IKRIG_NAME = "IK_IronOath_Female_B"

CHAINS = [
    ("Spine", "spine_01", "spine_03"),
    ("Neck", "neck_01", "head"),
    ("LeftClavicle", "clavicle_l", "clavicle_l"),
    ("RightClavicle", "clavicle_r", "clavicle_r"),
    ("LeftArm", "upperarm_l", "hand_l"),
    ("RightArm", "upperarm_r", "hand_r"),
    ("LeftLeg", "thigh_l", "ball_l"),
    ("RightLeg", "thigh_r", "ball_r"),
    ("LeftThumb", "thumb_01_l", "thumb_03_l"),
    ("LeftIndex", "index_01_l", "index_03_l"),
    ("LeftMiddle", "middle_01_l", "middle_03_l"),
    ("LeftRing", "ring_01_l", "ring_03_l"),
    ("LeftPinky", "pinky_01_l", "pinky_03_l"),
    ("RightThumb", "thumb_01_r", "thumb_03_r"),
    ("RightIndex", "index_01_r", "index_03_r"),
    ("RightMiddle", "middle_01_r", "middle_03_r"),
    ("RightRing", "ring_01_r", "ring_03_r"),
    ("RightPinky", "pinky_01_r", "pinky_03_r"),
]

def log(msg):
    unreal.log("[IronOath v143] " + msg)

def main():
    skel_mesh = unreal.load_asset(TARGET_MESH)
    if not skel_mesh:
        raise RuntimeError("Target Skeletal Mesh not found: " + TARGET_MESH)

    asset_path = IKRIG_PACKAGE + "/" + IKRIG_NAME
    ikr = unreal.load_asset(asset_path)
    if not ikr:
        tools = unreal.AssetToolsHelpers.get_asset_tools()
        ikr = tools.create_asset(
            asset_name=IKRIG_NAME,
            package_path=IKRIG_PACKAGE,
            asset_class=unreal.IKRigDefinition,
            factory=unreal.IKRigDefinitionFactory())
        if not ikr:
            raise RuntimeError("Failed to create IK Rig asset")
        log("Created " + asset_path)
    else:
        log("Using existing " + asset_path)

    ctl = unreal.IKRigController.get_controller(ikr)
    ctl.set_skeletal_mesh(skel_mesh)
    ctl.set_retarget_root("pelvis")

    # Remove only chains with names owned by this setup, then recreate deterministically.
    try:
        existing = list(ctl.get_retarget_chains())
        existing_names = []
        for chain in existing:
            # API may return chain structs; get chain_name where available.
            name = getattr(chain, "chain_name", None)
            if name:
                existing_names.append(str(name))
        for name, _, _ in CHAINS:
            if name in existing_names:
                ctl.remove_retarget_chain(name)
    except Exception as exc:
        log("Chain cleanup skipped: " + str(exc))

    for name, start, end in CHAINS:
        ok = ctl.add_retarget_chain(name, start, end, "")
        log("chain %-16s %s -> %s : %s" % (name, start, end, str(ok)))

    try:
        unreal.EditorAssetLibrary.save_loaded_asset(ikr)
    except Exception as exc:
        log("Save call warning: " + str(exc))

    log("Target retarget root = " + str(ctl.get_retarget_root()))
    log("Female B IK Rig foundation complete. Next: create/select source IK Rig + IK Retargeter and validate retarget pose.")

main()
