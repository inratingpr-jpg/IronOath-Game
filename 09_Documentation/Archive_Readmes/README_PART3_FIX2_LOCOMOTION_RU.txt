IRONOATH v212 — PART 3 ANIMATION UE5 — FIX2 / V181

FIX2 adds the Female B locomotion system layer on top of FIX1/V180.
Run order inside UE5.8:
  1) 06_Tools/Unreal_5_8/Female_B_LocomotionSystem_V181/00_PRECHECK_LOCOMOTION_V181_UE58.py
  2) 01_CREATE_BLENDSPACES_V181_UE58.py
  3) 02_CREATE_ANIMBLUEPRINT_SHELL_V181_UE58.py
  4) Wire LocomotionSM from 02_Animation/20_Female_B_Locomotion_System_V181/LOCOMOTION_STATE_MACHINE_CONTRACT_V181.json
  5) 03_VALIDATE_LOCOMOTION_V181_UE58.py
  6) Select Female B in the level and run 04_APPLY_ABP_TO_SELECTED_FEMALE_B_V181_UE58.py

Optional: install PluginSource/IronOathAnimationRuntime for native automatic animation variables.
