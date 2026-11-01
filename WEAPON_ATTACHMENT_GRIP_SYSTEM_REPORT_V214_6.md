# IronOath V214.6 Weapon Attachment / Grip System Report

## Candidate status
Candidate work is on branch `feature/v214-6-weapon-grip-system`. The canonical V214.5 files were preserved. The branch is not a new canonical master.

## Repository analysis
- `IronOath.uproject` declares EngineAssociation 5.8; its description still says V213.7.
- Active plugin path is `Plugins/IronOathAnimationRuntime`.
- Existing `UIronOathWeaponEquipComponent` already defines Stored, Drawing, InHand and Sheathing, with a single weapon/holder pair.
- Existing `UAnimNotify_IronOathWeaponAttach` supports Hand and Storage and has now been extended with an optional semantic EventName while retaining its original Target behavior.
- V214.5 contracts identify `SM_IO_Chinese_Jian_01`, separate scabbard, `SCK_Hip_L_Weapon` storage and `SCK_Hand_R_Primary` active attachment.
- Build.cs already depends on Core, CoreUObject and Engine; no dependency change was required for the profile types.

## Changed files
- `Plugins/IronOathAnimationRuntime/Source/IronOathAnimationRuntime/Public/IronOathWeaponEquipComponent.h`: profile reference, grip phase/alpha, notify delegate and optional debug flag.
- `Plugins/IronOathAnimationRuntime/Source/IronOathAnimationRuntime/Private/IronOathWeaponEquipComponent.cpp`: profile-resolved sockets/transforms, smooth alpha interpolation, semantic event dispatch, optional debug drawing guarded out of Shipping builds.
- `Plugins/IronOathAnimationRuntime/Source/IronOathAnimationRuntime/Public/AnimNotify_IronOathWeaponAttach.h`: optional EventName property.
- `Plugins/IronOathAnimationRuntime/Source/IronOathAnimationRuntime/Private/AnimNotify_IronOathWeaponAttach.cpp`: dispatches EventName and retains legacy attach target behavior.

## New files
- `Plugins/IronOathAnimationRuntime/Source/IronOathAnimationRuntime/Public/IOWeaponProfiles.h`: UHT-reflected enums, finger curl/grip/attachment structs and UDataAsset profile wrapper.
- `SourceAssets/Weapons/Chinese_Jian_01/WEAPON_ATTACHMENT_GRIP_PROFILE_V214_6.json`: Jian profile values with transform calibration explicitly pending.
- `02_Animation/45_Jian_Draw_Sheath_V214_5/Config/WEAPON_ATTACHMENT_NOTIFY_EXTENSIONS_V214_6.csv`: additive notify timing proposal.
- `WEAPON_ATTACHMENT_GRIP_SYSTEM_REPORT_V214_6.md`: this report.

## Architecture delivered
Per-weapon UDataAsset profiles now define identity, type, stored/active sockets, transforms, draw/support hands, holder metadata, animation references, equip mode, stances, support IK target and weapon-owned hand curl settings. Socket names remain data-driven FName values, so new sockets do not require per-model C++ branches. The component reads the active profile's sockets and transforms. GripPhase transitions update a smoothed GripAlpha that can be consumed by an AnimBP. Notify names can be forwarded to Blueprint through OnWeaponNotifyEvent. Debug drawing can show socket/grip/IK axes and state/profile text when enabled and is compiled out for Shipping.

## QA results
- Structure and active plugin paths: PASS, inspected through GitHub tree.
- C++ include/dependency review: PASS with caveat; Build.cs unchanged and required engine modules already present.
- UHT declaration review: PASS by static inspection only; UHT was not run.
- JSON/CSV syntax: PASS by manual structure review; parser execution was unavailable.
- Legacy Jian references: PASS, V214.5 source contracts and original notify target behavior preserved.
- Duplicate profile declarations: PASS in inspected active plugin; no prior matching profile structs found.
- Static QA overall: FAIL / INCOMPLETE for the full requested feature. Multi-equipped weapon inventory/switch orchestration, animation playback coordination, actual finger bone posing, support-hand IK evaluation, and calibrated Jian transforms are not fully implemented. GripAlpha is exposed for AnimBP consumption, not directly applied to fingers by this C++ component.
- UE 5.8 compile: NOT RUN.
- PIE: NOT RUN.

## Required UE visual checks
Calibrate Jian and scabbard transforms on Female B; verify the scabbard remains hip-attached throughout draw; test blade clearance and insertion; bind GripAlpha and per-finger curves in the AnimBP; validate support IK on a two-handed test profile; inspect all debug axes and the state/profile text; test draw/sheath notify timing.

## Candidate archive
GitHub branch archive is available through **Code → Download ZIP** on the branch page. This workflow did not produce a separately named `IronOath_v214_6_WEAPON_GRIP_SYSTEM_CANDIDATE.zip` file. Compile/PIE and full feature status remain unverified/incomplete.
