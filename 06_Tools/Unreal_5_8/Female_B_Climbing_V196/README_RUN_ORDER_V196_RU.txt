IRONOATH V196 RUN ORDER
1. Replace plugin with PluginSource (1.15.0) and compile UE5.8 project.
2. Add IronOathClimbingComponent to Character.
3. Add IronOathLadderComponent to each ladder actor; +X must point away from wall toward climber.
4. Run 00_PRECHECK_CLIMBING_V196_UE58.py
5. Run 01_BUILD_LADDER_ANIMS_V196_UE58.py
6. Run 02_CREATE_LADDER_BLENDSPACE_V196_UE58.py
7. Run 03_CREATE_LADDER_MONTAGES_V196_UE58.py
8. ABP: Climbing branch above Swimming; BS_FemaleB_Ladder_V196 for climb loop; rung IK after base pose; FullBodyClimb Slot for transitions.
9. Run 04_VALIDATE_CLIMBING_V196_UE58.py
10. PIE: test bottom entry, top entry, idle on rung, up/down, fast climb, both exits, ragdoll/death cancellation, multiplayer.

Motion Warping: optional production polish for root-motion EnterTop/ExitTop. Scaffold works without plugin dependency.
