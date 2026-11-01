IRONOATH PART 4 V212.1 — UE5 LANDSCAPE IMPORT

Authoritative terrain: IronOath_V212_1_SCULPTED_ELEVATION_4033x2269_F32.raw
PNG preview/import helper: IronOath_V212_1_SCULPTED_HEIGHTMAP_4033x2269_U16.png
World bounds: X -8000..8000 m, Y -4500..4500 m.
Grid: 4033 x 2269 vertices.
Raster rows are SOUTH -> NORTH. If a UE import path expects top-left/north-up, vertically flip first.

IMPORTANT:
- Existing water XY is preserved.
- Existing mine/cave XY is preserved.
- Road XY is preserved in this sculpt pass, but roads flagged REROUTE_REQUIRED need future switchbacks/route redesign rather than extreme terrain cuts.
- Do not import the cartography north-up PNG as the Landscape unless your import path explicitly expects north-up.
