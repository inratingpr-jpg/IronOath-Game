IronOath V213.8 PRE-BLENDER SYNC

AUTHORITIES
- Terrain: V212.9.1 TRANSITION_FIXED heightfield, 4033x2269 U16, 16x9 km.
- Roads: V212.9.2, 43/43 PASS.
- POI XY: preserved.
- POI/vegetation Z: repinned to V212.9.1 terrain.

WHAT THIS STAGE FIXES
- CURRENT_WORLD_BUILD and CURRENT_BUILD_PART4_WORLD now point to the actual final pre-Blender world line.
- Six legacy vegetation sets are repinned to final terrain.
- Permanent-water conflicts are removed for ordinary vegetation.
- Oasis aquatic plants phragmites/typha may remain in water; non-aquatic oasis vegetation inside permanent water is removed.
- 22 mines and 5 natural caves get final terrain Z/slope and final-road nearest metadata.
- One Blender loader assembles terrain preview, final roads, river/oasis references, POIs and vegetation markers.

NOT CLAIMED
- No UE5.8 Compile/PIE.
- No .uasset/.umap generation.
- No UE runtime 16x9 rectangular migration.
- No final F7 character export.
