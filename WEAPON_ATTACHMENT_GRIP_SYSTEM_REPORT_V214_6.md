# IronOath V214.6 Weapon Attachment / Grip System Report

## Candidate status
Changes are committed to `feature/v214-6-weapon-grip-system`. The V214.5 source contracts were preserved and not overwritten. This branch is a candidate and is not a new canonical master.

## Repository analysis
- `IronOath.uproject` declares EngineAssociation 5.8; its project description still says V213.7.
- Active plugin: `Plugins/IronOathAnimationRuntime`.
- Existing equipment component used the states Stored, Drawing, InHand and Sheathing, but initially tracked only one weapon/holder pair.
- Existing attach notify supported Hand and Storage. It now retains that behavior and accepts event-only semantic events.
- V214.5 Jian contracts specify sword and scabbard as separate objects, storage at `SCK_Hip_L_Weapon`, active hand at `SCK_Hand_R_Primary`, and timed draw/sheath events.
- Build.cs already includes Core, CoreUObject and Engine; no dependency changes were needed.

## Changed files
- `Plugins/IronOathAnimationRuntime/Source/IronOathAnimationRuntime/Public/IronOathWeaponEquipComponent.h`: profile and equipped-weapon arrays, switch API, carry state, grip phase/alpha, per-finger AnimBP outputs, support IK accessor, notify delegates and debug toggle.
- `Plugins/IronOathAnimationRuntime/Source/IronOathAnimationRuntime/Private/IronOathWeaponEquipComponent.cpp`: profile-driven sockets/transforms, multi-entry registration and notify-gated switching, smoothed finger pose values, support IK world target, and optional debug drawing guarded out of Shipping.
- `Plugins/IronOathAnimationRuntime/Source/IronOathAnimationRuntime/Public/AnimNotify_IronOathWeaponAttach.h`: semantic EventName and optional attachment execution.
- `Plugins/IronOathAnimationRuntime/Source/IronOathAnimationRuntime/Private/AnimNotify_IronOathWeaponAttach.cpp`: Grip/event dispatch and explicit WeaponAttachHand/WeaponAttachStorage routing with legacy target compatibility.

## New files
- `Plugins/IronOathAnimationRuntime/Source/IronOathAnimationRuntime/Public/IOWeaponProfiles.h`: UHT profile enums, finger curl/grip and attachment structs, and UDataAsset wrapper.
- `SourceAssets/Weapons/Chinese_Jian_01/WEAPON_ATTACHMENT_GRIP_PROFILE_V214_6.json`: Jian attachment/grip values; geometry transforms remain marked for visual calibration.
- `02_Animation/45_Jian_Draw_Sheath_V214_5/Config/WEAPON_ATTACHMENT_NOTIFY_EXTENSIONS_V214_6.csv`: additive event timing plan.
- `WEAPON_ATTACHMENT_GRIP_SYSTEM_REPORT_V214_6.md`: this report.
- `QA/WEAPON_ATTACHMENT_GRIP_STATIC_QA_V214_6.json`: static-check record.

## Architecture
Each weapon can have its own UDataAsset profile and runtime component entry. The profile provides identity/type, stored and hand sockets/transforms, primary/support hands, holder metadata, animation sequence references, one/two-hand mode, stance labels, support IK target, finger curl values, strength, interpolation speed, and character correction. Socket names are FName data, so profiles can use added socket names without a model-specific code branch.

A switch request records the target weapon and moves the current weapon into Sheathing. The animation notify attaches the old weapon to its storage socket. Only after that notify does the component activate the next entry and publish `PlayDraw`; the hand attach notify completes the draw. Existing V214.5 Hand/Storage target notify behavior remains available. The scabbard/holder is a separate component and remains attached to its configured socket.

Grip phase and alpha are exposed to AnimBP, as are interpolated per-finger curl values for both hands. Support-hand IK target is exposed as a world transform. The animation graph must consume these outputs and drive the actual finger/IK bones. Animation playback is requested through the component's `OnWeaponNotifyEvent` (`PlayDraw`/`PlaySheath`) so the project's AnimBP can play the selected profile animation asset.

## QA results
- Project/plugin structure and active runtime paths: PASS, inspected in the GitHub tree.
- JSON syntax: PASS, parsed with JSON.parse.
- CSV shape: PASS, header and 8 event rows parsed.
- C++ include and declaration linkage: PASS by source cross-check; no compiler/UHT execution.
- Build.cs dependency review: PASS; existing Core/CoreUObject/Engine dependencies cover the new types.
- Existing Jian contracts/references: PASS; originals preserved; notify target behavior remains compatible.
- Duplicate profile type names: PASS in the inspected active plugin paths.
- Static QA overall: PASS for source/config consistency checks; FEATURE COMPLETION: INCOMPLETE pending project integration and visual validation.
- UE 5.8 compile: NOT RUN.
- PIE: NOT RUN.

## Known limitations / required project integration
- Bind `OnWeaponNotifyEvent` to play DrawAnimation/SheathAnimation in the character AnimBP/Blueprint and bind state changes.
- Bind RightHandPose/LeftHandPose and GripAlpha to the project skeleton's finger controls; this plugin exports values but does not directly manipulate arbitrary skeleton finger bones.
- Consume the support-hand target in the AnimGraph IK node. IK is represented by profile data and accessor, but is not forcibly applied to every character rig.
- Supply actual mesh component references/profile registrations for each equipped inventory item.
- Calibrate Jian, scabbard, palm offsets and Female B correction in UE/Blender; current data deliberately marks these as pending.
- Stance labels are profile metadata; stance validation policy must be connected to the project's stance system.
- Test notify timing, multiplayer authority/replication and concurrent montage interruption in UE5.8.

## Visual checks in UE5.8
Verify Jian starts stored on the left hip; the scabbard remains on the hip throughout draw; sword attaches on the grip notify; sheathing aligns and inserts before storage attach; fingers close gradually; switching two profiles waits for storage attach before next draw; two-hand IK reaches its target; debug axes/state/profile appear only when enabled and do not draw in Shipping.

## Candidate download
Use **Code → Download ZIP** on the branch page:
`https://github.com/inratingpr-jpg/IronOath-Game/tree/feature/v214-6-weapon-grip-system`.
The GitHub connector workflow did not create a separately named `IronOath_v214_6_WEAPON_GRIP_SYSTEM_CANDIDATE.zip` file. Do not treat this branch as canonical until UE5.8 compile and visual checks pass.
