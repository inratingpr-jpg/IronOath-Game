IRONOATH v212 — PART 4 / WORLD MAP — V204 TERRAIN RECOVERY

STATUS: BLENDER READY (static reconstruction)
SOURCE: uploaded 08_WebPreview.zip
SOURCE RUNTIME: webgl-v107-female-body-skeleton-final

CANONICAL WORLD
- Size: 16,000 x 9,000 m
- Bounds: X -8000..8000 m; Y -4500..4500 m
- Grid: 837 x 471
- Grid step: 19.138756 x 19.148936 m
- Final WebPreview terrain height: 2.500..2060.575 m
- Final surface: 394,227 vertices / 785,840 triangles
- Source base heightfield: 394,227 vertices / 785,840 triangles
- Roads: 43

BLENDER
Open Blender -> Scripting -> run Blender_Prep/OPEN_IRONOATH_PART4_V204_IN_BLENDER.py
The script loads the FINAL WebPreview terrain, water and final road centerlines in metre scale.

IMPORTANT
The file FINAL_WEB_RUNTIME_TERRAIN is the reconstructed FINAL browser surface, not the old 10x10 collider.
The legacy collider stats 64,626/127,650 remain in old metadata, but the current world_data base heightfield has no INVALID samples and is a complete 837x471 rectangle.
The old 10 km collider is not used.
No claim of UE5 compile/PIE validation is made in V204.
