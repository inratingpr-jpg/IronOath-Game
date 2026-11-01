# IronOath V214.7 — Female B Face Polish Candidate

## Branch and scope

- Branch: `feature/v214-7-female-b-face-final-polish`
- Base: `main` at `af944196041fd7ed0848b117b5973b2cafce12b6` (V214.5)
- `main`, Weapon Grip, world, mines, caves, NPC, roads, animation runtime, and gameplay were not changed.

## Current Female B source selection

The V214.5 Jian Blender generator directly reads the `v212.1P Production Ready` Female B source from:

`02_Animation/43_Jian_1H_Animation_Blockout_V204/GeneratorPackage/CharacterSource/FemaleB/IronOath_Female_B_v212_1P_FULL_CHARACTER_PRODUCTION_READY.fbx`

It is 12,314,903 bytes with Git blob SHA-1 `80907a004ade8c72ceb518b9b00dd08b307efd12`. The copies under `SourceAssets/Character/Female_B/` and the V205 physical-map generator have the same Git blob SHA, so they are byte-identical copies. No distinct newer Female B FBX or BLEND was found in the V214.5 `main` tree.

The `FEMALE_B_ACTIVE_ASSET_V212_1F7_TEMPLATE.json` is explicitly marked `PENDING_FINAL_EXPORT`; its referenced F7 output is absent. It is not an active production asset and was not used as a base. Historical face-cleanup scripts were inspected only as provenance and were not run or treated as the source model.

The Git blob SHA is available from the repository tree. A SHA-256 of the binary was not computed because this execution environment did not expose the FBX bytes for local hashing. The included Blender pipeline computes both hashes after reading the project file.

## Изменено

- No FBX geometry or character content was changed.
- Added a Blender 5.2.x non-destructive audit and candidate-builder script under `06_Tools/Blender/Female_B_V214_7/`.
- Added the V214.7 QA record and this report.
- Created this feature branch from the exact current `main` commit. No merge was made.

The pipeline imports the selected production source into a clean background Blender session, backs up both the FBX and the pre-correction `.blend`, records mesh/topology/material/texture/skeleton/shape-key data, and writes QA JSON. It defaults to audit-only. Candidate `.blend` and `.fbx` names are emitted only if explicit correction records have visual approval. Those corrections preserve topology and apply the same local vertex delta to Basis and every shape key, preserving each key's relative displacement. The script does not perform remesh, decimation, vertex reordering, automatic smoothing, or morph deletion.

## Не изменено

- Female B mesh, identity, proportions, UVs, materials, texture assignments, skeleton hierarchy, skin weights, and morph targets.
- Source FBX and all V214.5 project files.
- No V212/V213 face patch was used as a model source.

## Проверено

- Repository inventory confirms the FBX exists and the three production-source copies share the same Git blob SHA.
- V214.5 manifest points to the v212.1P production-ready Female B source.
- The F7 active-asset template is pending and its output file is absent.
- `blender`/`Blender` is not installed in this execution environment.
- Source selection, branch base, script safety gates, and requested file naming were reviewed statically.

## Не проверено

- Blender FBX import, actual vertex/bone/morph/material counts, source SHA-256, and all topology metrics.
- Eye placement, eyelids, blink closure, lips, ears, nose, cheek/jawline, head/neck seam, or facial intersections.
- Morph behavior under facial expressions and material/eye-mask correctness.
- Blender renders/screenshots and UE5.8 import/PIE.

Prior repository documentation lists 38,012 vertices, 61 bones and 87 morphs as expectations for an earlier Female B pipeline. These numbers are not presented as verified measurements of this FBX; the new pipeline will measure them directly.

## Остались проблемы

- No geometry polish can be safely applied until the current FBX is imported and inspected. The source bytes were not available to Blender here.
- Morph names and eye/head component names have not yet been read from the active FBX.
- Actual texture resolution and material slot integrity remain unverified.

## Visual QA required

In Blender 5.2.x inspect FRONT, LEFT/RIGHT 3/4, LEFT/RIGHT PROFILE, eye close-up, lip close-up, and both ears. Check eyes open, blink, neutral closed mouth, mouth open, smile and jaw movement. Verify no eyelid/eyeball, lip, ear/head, or head/neck intersections. Review morph preservation and material appearance before enabling a correction record or naming output a candidate.

## Status

- Static source/provenance review: **PASS**.
- Blender geometry audit: **NOT RUN**.
- Face geometry changed: **NO**.
- Blender visual QA: **NOT RUN**.
- UE5.8 import: **NOT RUN**.
- PIE: **NOT RUN**.

The candidate must not be called FINAL until Blender visual review and UE5.8 import validation are complete.
