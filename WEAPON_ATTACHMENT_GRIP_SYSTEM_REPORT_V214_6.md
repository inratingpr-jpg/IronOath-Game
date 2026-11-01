# IronOath V214.6 Weapon Attachment / Grip System Report

## Candidate status
Changes are committed to `feature/v214-6-weapon-grip-system`. V214.5 source contracts remain preserved. This branch is a candidate, not a new canonical master.

## Repository analysis
- `IronOath.uproject` declares EngineAssociation 5.8; project description still identifies V213.7.
- Active plugin: `Plugins/IronOathAnimationRuntime`.
- Existing component uses Stored, Drawing, InHand, Sheathing and originally tracked one weapon/holder pair.
- Existing attach notify supported Hand and Storage; its target behavior remains available alongside semantic events.
- V214.5 Jian contracts specify separate Jian/scabbard objects, `SCK_Hip_L_Weapon` storage and `SCK_Hand_R_Primary` active attachment.
- Existing Build.cs already includes Core, CoreUObject and Engine; no dependency changes were needed.

## Changed files
- `Plugins/IronOathAnimationRuntime/Source/IronOathAnimationRuntime/Public/IronOathWeaponEquipComponent.h`: equipment registry arrays, switch API, profile pointer, carry/grip state, finger outputs, IK accessor and debug toggle.
- `Plugins/IronOathAnimationRuntime/Source/IronOathAnimationRuntime/Private/IronOathWeaponEquipComponent.cpp`: profile-resolved sockets/transforms, notify-gated multi-weapon switching, smooth per-finger outputs, support IK world transform, optional debug axes/state/profile.
- `Plugins/IronOathAnimationRuntime/Source/IronOathAnimationRuntime/Public/AnimNotify_IronOathWeaponAttach.h`: semantic event name and attachment enable/disable.
- `Plugins/IronOathAnimationRuntime/Source/IronOathAnimationRuntime/Private/AnimNotify_IronOathWeaponAttach.cpp`: event-only notifications and explicit WeaponAttachHand/WeaponAttachStorage routing; legacy target routing retained.

## New files
- `Plugins/IronOathAnimationRuntime/Source/IronOathAnimationRuntime/Public/IOWeaponProfiles.h`: UHT profile enums/structs and UDataAsset wrapper.
- `SourceAssets/Weapons/Chinese_Jian_01/WEAPON_ATTACHMENT_GRIP_PROFILE_V214_6.json`: Jian attachment/grip data; physical offsets remain pending visual calibration.
- `02_Animation/45_Jian_Draw_Sheath_V214_5/Config/WEAPON_ATTACHMENT_NOTIFY_EXTENSIONS_V214_6.csv`: additive notify timing proposal.
- `QA/WEAPON_ATTACHMENT_GRIP_STATIC_QA_V214_6.json`: check record.
- `WEAPON_ATTACHMENT_GRIP_SYSTEM_REPORT_V214_6.md`: this report.

## Architecture
Each weapon is represented by a UDataAsset profile and runtime registry entry. Data includes weapon ID/type, stored/active sockets and transforms, draw/support hands, separate holder metadata, animation references, one/two-hand mode, stance labels, support IK target, hand curl values, strength, interpolation speed and character correction. Socket names are FName values so profiles can point to standard or later-added sockets without per-model code branches.

SwitchToWeapon records the requested inventory index. If a weapon is in hand, the component enters Sheathing and requests PlaySheath through OnWeaponNotifyEvent. The storage attach notify stores that weapon; only then is the next profile activated and PlayDraw requested. The hand attach notify finishes the draw. Animation playback is deliberately exposed to Blueprint/AnimBP through the event delegate so project animation assets can be played by the character's montage/animation setup.

Grip phase and alpha plus smoothed individual finger values for both hands are exposed for AnimBP consumption. Support-hand IK target is available in world space. The separate holder remains attached to its configured socket. Optional debug drawing is compiled out for Shipping builds.

## QA results
- Repository structure and active plugin paths: PASS, GitHub tree inspected.
- JSON profile: PASS, parsed with JSON.parse.
- Notify CSV: PASS, header plus 8 data rows; all 8 requested event names present.
- C++ declarations: PASS, source scan found 23 component definitions and no missing header declarations.
- Includes and Build.cs dependencies: PASS by source review; no dependency additions required.
- Existing Jian references and legacy attach target: PASS, original V214.5 contracts unchanged and Hand/Storage logic retained.
- Duplicate profile types: PASS in inspected active plugin paths.
- Static QA overall: PASS for source/config consistency checks.
- Feature completion: INCOMPLETE pending UE integration and visual QA. AnimBP must bind the event delegate, finger outputs, and support IK to the project skeleton.
- UE 5.8 compile: NOT RUN.
- PIE: NOT RUN.

## Known limitations and UE integration
- Bind OnWeaponNotifyEvent PlayDraw/PlaySheath to play the selected profile animation in the character AnimBP/Blueprint.
- Bind RightHandPose, LeftHandPose and GripAlpha to the skeleton's finger controls; C++ exports curves but does not directly pose arbitrary skeleton bones.
- Consume GetSupportHandIKWorldTransform in the AnimGraph IK node. Profile data and target are provided; no rig-independent solver is imposed.
- Populate the runtime profile/component arrays for each equipped weapon.
- Connect AllowedStances to the project's stance validation.
- Calibrate Jian/scabbard transforms, wrist/palm offsets and Female B correction in UE/Blender.
- Verify server authority, replicated state and montage interruption behavior in UE5.8.

## Visual checks
Verify Jian starts on the left hip; scabbard remains hip-attached during draw; notify timing moves Jian only at grip contact; sheath aligns/inserts before storage attach; grip curves animate smoothly; switching waits for storage attach before drawing the next item; two-hand IK reaches its target; debug axes/text appear only when enabled and are absent in Shipping.

## Candidate download and status
Download the branch snapshot with **Code → Download ZIP**:
`https://github.com/inratingpr-jpg/IronOath-Game/tree/feature/v214-6-weapon-grip-system`.
A separately named `IronOath_v214_6_WEAPON_GRIP_SYSTEM_CANDIDATE.zip` was not generated by the GitHub connector workflow. Keep this branch as a candidate until UE5.8 compile and visual checks pass.
