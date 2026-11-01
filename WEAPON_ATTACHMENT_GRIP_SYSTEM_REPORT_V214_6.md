# IronOath V214.6 Weapon Attachment / Grip System Report

## Candidate status
Changes are committed to feature/v214-6-weapon-grip-system. V214.5 source contracts remain preserved. This branch is a candidate, not a new canonical master.

## Repository analysis
- IronOath.uproject declares EngineAssociation 5.8; candidate description now identifies V214.6 based on V214.5.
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
- Full repository JSON/CSV syntax and shape lint: PASS, 800 files checked (591 JSON/.uproject and 209 CSV), zero syntax or row-shape errors.
- Active C++ structure review: PASS, 66 files; 32 reflected headers; 19 unique reflected types; 110 project-prefixed includes resolved; delimiter scan clean across 64 headers/sources.
- UE 5.8 compile: NOT RUN (compiler unavailable).
- PIE: NOT RUN (Unreal Editor unavailable).

## Remaining integration / limits
- No serialized AnimBP assets are present, so no graph asset could be directly edited or visually calibrated here.
- Assign actual animation assets to each UIOWeaponAttachmentProfile in Unreal. UAnimMontage assets play directly; non-montage/missing assets require Blueprint to handle PlayDraw/PlaySheath.
- Populate the component profile, weapon component and holder arrays for each equipped item.
- Calibrate Jian/scabbard transforms and Female B correction in UE/Blender; current profile marks this pending.
- AllowedStances remains metadata; connect it to project stance rules.
- Verify replication authority and montage interruption behavior in UE5.8.

## Visual checks
Verify separate Jian/scabbard attachment; scabbard stays on hip during draw; blade clears and inserts before storage attach; switching waits for storage notify; right-hand Jian grip and staged finger closure; support-hand target on a two-hand test; debug axes/state/profile appear only in non-Shipping.

## Full animation fit audit

Repository-wide inventory and the active animation registry were reviewed from this candidate branch. This was a static source and metadata audit; no animation playback was available for visual judgment.

- The active V202 registry describes 949 animation states: 666 KEEP, 220 POLISH, 49 REPLACE and 14 REMOVE. The V202 policy still requires UE5.8 visual review for the production clips. The 63 REPLACE/REMOVE states are not production approved.
- The registry contains semantic clip names and contracts, but this branch contains no Unreal `.uasset`/ `.umap` animation assets and no exported Jian draw/sheath animation clips. The V214.5 Jian docs mark Blender output as not generated; the V204 blockout manifest also says its generator has not been run. Thus names such as `A_Female_Jian1H_Draw` are references/plans, not verified playable sequences.
- The existing historical blockers include generic sword/2H weapon clips that need Chinese dao/jian/polearm replacements; western-coded siege mechanisms; modern wall-press, cinematic takedown and hands-up surrender poses; plus lute-to-pipa and generic salute-to-gongshou replacements. The V202 alias map supplies replacement names for some weapon states, but does not prove those target clips exist or are visually approved.
- Jian notify order is coherent on paper: Draw contact (0.19) → hand attachment (0.27) → grip closed (0.32) → blade clear (0.66); Sheath tip alignment (0.28) → insertion (0.36) → storage attachment (0.80) → grip release (0.88). Existing V214.5 standard/fast clip contracts are preserved. These normalized times still need to be matched to actual motion frames; timing alone cannot prove the hand reaches the grip or the blade clears/inserts correctly.
- Grip, hand IK, retarget scale, root-motion distance, foot sliding, clothing clearance and weapon/body intersections remain unverified visually. The new profile animation properties must be assigned real montage assets in UE; the JSON names are not automatically loaded into UDataAssets.

### Remaining animation work

1. Generate/import the Jian Draw, Sheath and fast variants from the V214.5 authoring package, or provide the authored source clips.
2. Assign montage assets and notify events in UE5.8; bind the weapon profile DataAsset to Female B and confirm all requested sockets exist on the runtime skeleton.
3. Review the motion frame-by-frame with sword and separate scabbard attached. Adjust hand contact, blade-mouth alignment, insertion and release times from the actual frames.
4. Run the 949-state V202 visual checklist by production status, resolve the 63 REPLACE/REMOVE entries before production signoff, and record UE5.8 PIE results.
5. Compile and run PIE/network checks in the installed UE5.8 project.

## Candidate download
Use Code -> Download ZIP on the branch page:
https://github.com/inratingpr-jpg/IronOath-Game/tree/feature/v214-6-weapon-grip-system
A separately named IronOath_v214_6_WEAPON_GRIP_SYSTEM_CANDIDATE.zip was not generated by this GitHub connector workflow. Keep this branch a candidate until UE5.8 compile and visual checks pass.


## Repository cleanup and final audit update

The candidate branch also fixes misleading V212/V213 root pointers without deleting historical records, adds the current-build candidate manifest, ignores Python bytecode caches, and removes 14 tracked generated .pyc files. The original V214.5 baseline and main branch remain unchanged.

Additional changed metadata files:
- README_FIRST_RU.txt and README_RU.txt: current baseline/candidate guidance and historical labeling.
- IronOath.uproject: candidate description.
- PART2_INTEGRATION_MANIFEST.json, 00_Project/CURRENT_BUILD_COMPACT_LIBRARY_MANIFEST.json, and 00_Project/CURRENT_BUILD_WEAPON_JIAN_01.json: legacy/current status pointers.
- .gitignore: ignores Python-generated cache files.
- 14 generated .pyc files removed; no source assets were deleted.
- 00_Project/CURRENT_BUILD_V214_6_CANDIDATE_MANIFEST.json: new candidate status manifest.

The full repository lint covered syntax and CSV shape only. It does not prove semantic asset references, Unreal importability, animation playback, or visual quality. No UE5.8 compiler/editor or Blender executable was available; compile, PIE, Blender generation and visual animation fitting remain NOT RUN.
