# IronOath V214.6 Weapon Attachment / Grip System Report

## Candidate status
Changes are committed to feature/v214-6-weapon-grip-system. V214.5 source contracts remain preserved. This branch is a candidate, not a new canonical master.

## Repository analysis
- IronOath.uproject declares EngineAssociation 5.8; its description still identifies V213.7.
- Active runtime plugin: Plugins/IronOathAnimationRuntime.
- Existing equipment component used Stored, Drawing, InHand and Sheathing, initially tracking one weapon/holder pair.
- Existing notify supported Hand and Storage; semantic event support was added while keeping legacy target behavior.
- Existing Female B AnimInstance already has V187 hand IK and V188 finger channels. Those runtime channels are now fed by weapon profile data.
- V214.5 Jian contracts specify separate sword/scabbard objects, left-hip storage and right-hand active socket.
- Existing Build.cs dependencies include Core, CoreUObject and Engine; no additions were needed.

## Changed files
- Plugins/IronOathAnimationRuntime/Source/IronOathAnimationRuntime/Public/IronOathWeaponEquipComponent.h: weapon registry, switching API, grip phase/alpha, per-finger outputs, IK accessor, debug control, and the profile animation helper declaration.
- Plugins/IronOathAnimationRuntime/Source/IronOathAnimationRuntime/Private/IronOathWeaponEquipComponent.cpp: data-driven attachment, notify-gated switching, profile montage playback with Blueprint event fallback, finger interpolation, support-hand target, and non-Shipping debug draw. Duplicate sheath playback dispatch was removed.
- Plugins/IronOathAnimationRuntime/Source/IronOathAnimationRuntime/Public/AnimNotify_IronOathWeaponAttach.h: semantic EventName and event-only toggle.
- Plugins/IronOathAnimationRuntime/Source/IronOathAnimationRuntime/Private/AnimNotify_IronOathWeaponAttach.cpp: event dispatch and explicit hand/storage event routing with legacy compatibility.
- Plugins/IronOathAnimationRuntime/Source/IronOathAnimationRuntime/Private/IronOathFemaleBAnimInstance.cpp: maps profile type and support-hand configuration to existing Female B IK; maps weapon curl outputs into V188 finger channels.

## New files
- Plugins/IronOathAnimationRuntime/Source/IronOathAnimationRuntime/Public/IOWeaponProfiles.h: UHT profile types and UDataAsset wrapper.
- SourceAssets/Weapons/Chinese_Jian_01/WEAPON_ATTACHMENT_GRIP_PROFILE_V214_6.json: Jian data profile; physical offsets require visual calibration.
- 02_Animation/45_Jian_Draw_Sheath_V214_5/Config/WEAPON_ATTACHMENT_NOTIFY_EXTENSIONS_V214_6.csv: additive notify timing plan.
- QA/WEAPON_ATTACHMENT_GRIP_STATIC_QA_V214_6.json: static check record.
- WEAPON_ATTACHMENT_GRIP_SYSTEM_REPORT_V214_6.md: this report.

## Architecture
Each weapon has a UDataAsset profile and an equipment registry entry with actor component references. Profiles hold ID/type, stored and active sockets/transforms, hands, holder, animation asset references, one/two-hand mode, stances, IK target and weapon-owned grip data. Socket names are FName values, allowing profiles to use standard or future-added sockets.

A switch request stores a pending inventory index. The active item enters Sheathing and plays the profile montage when the configured asset is a UAnimMontage; otherwise the component broadcasts PlaySheath for Blueprint handling. The storage attach notify attaches the old item at its stored socket; then the next profile is selected, its holder remains attached, and the Draw montage or PlayDraw fallback starts. The hand attach notify completes the draw. No switch attachment occurs before its notify.

Grip Alpha interpolates through Open, Contact, Grip and Release. Per-finger channels are consumed by the existing Female B AnimInstance V188 channels. The profile support hand, type and mode drive the existing V187 IK values. The AnimGraph continues using its established V187/V188 contracts; no serialized ABP assets are present in the repository to edit.

## QA results
- Project/plugin paths and EngineAssociation: PASS, inspected in repository.
- JSON profile: PASS, parsed using JSON.parse.
- Notify CSV: PASS, header plus 8 rows; all 8 requested event names present.
- C++ member declaration cross-check: PASS, 23 component definitions matched declarations.
- Female B bridge presence: PASS by static source inspection; V187/V188 runtime variables exist in the active class and receive profile driven support-hand IK and finger curl values.
- Profile animation helper declaration/definition: PASS by static source inspection; draw/sheath playback has no duplicate sheath event.
- Includes and Build.cs dependencies: PASS by source review only.
- Original Jian contracts and legacy notify target routing: PASS, preserved.
- Duplicate profile type names: PASS in inspected active plugin paths.
- Static QA: PASS for source/config consistency and integration wiring.
- UE 5.8 compile: NOT RUN.
- PIE: NOT RUN.

## Remaining integration / limits
- No serialized AnimBP assets are present, so no graph asset could be directly edited or visually calibrated here.
- Assign actual animation assets to each UIOWeaponAttachmentProfile in Unreal. UAnimMontage assets play directly; non-montage/missing assets require Blueprint to handle PlayDraw/PlaySheath.
- Populate the component profile, weapon component and holder arrays for each equipped item.
- Calibrate Jian/scabbard transforms and Female B correction in UE/Blender; current profile marks this pending.
- AllowedStances remains metadata; connect it to project stance rules.
- Verify replication authority and montage interruption behavior in UE5.8.

## Visual checks
Verify separate Jian/scabbard attachment; scabbard stays on hip during draw; blade clears and inserts before storage attach; switching waits for storage notify; right-hand Jian grip and staged finger closure; support-hand target on a two-hand test; debug axes/state/profile appear only in non-Shipping.

## Candidate download
Use Code -> Download ZIP on the branch page:
https://github.com/inratingpr-jpg/IronOath-Game/tree/feature/v214-6-weapon-grip-system
A separately named IronOath_v214_6_WEAPON_GRIP_SYSTEM_CANDIDATE.zip was not generated by this GitHub connector workflow. Keep this branch a candidate until UE5.8 compile and visual checks pass.
