IRONOATH FOUNDATION PHYSICS V157 / UE 5.8

Алгоритм для BP/С++ реализации:
- Box footprint: 300x300 cm; bottom plane Z is authoritative.
- 25 downward Landscape traces in a 5x5 grid across ±147 cm.
- Connected snap center = neighbor transform * (±300,0)/(0,±300).
- Connected Z = neighbor foundation bottom Z. Do not conform/tilt the slab to Landscape.
- Reject if HighestLandscapeZ - FoundationBottomZ > 3 cm.
- Reject if FoundationBottomZ - LowestLandscapeZ > 45 cm.
- Reject if any landscape normal implies slope > 18 degrees.
- Reject Water/WorldStatic obstacles (trees, rocks, ore) inside the 3x3 footprint.
- Foundations remain level; terrain never pushes them upward while connected.
- Use a separate stair/step foundation later for intentional elevation changes.
