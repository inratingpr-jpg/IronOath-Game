IRONOATH — TEST FOUNDATION 3x3 (UE5.8) — v155

Purpose: test building placement, simple collision, snap points and structural support before using final art.

TECHNICAL SIZE
- 300 x 300 cm footprint
- 20 cm thickness
- Pivot: center of footprint, bottom surface at Z=0
- One simple BOX collision
- 8 perimeter snap sockets + CenterTop

FILES
- 01_Visual_Source/ — detailed Chinese wooden 3x3 foundation made earlier (art source)
- 02_PhysicsProxy/SM_IO_Foundation_PhysicsTest_3x3.obj — minimal game test mesh
- 02_PhysicsProxy/SM_IO_Foundation_PhysicsTest_3x3.glb — alternate import format
- 04_Collision/COL_IO_Foundation_PhysicsTest_3x3_BOX.obj — collision reference mesh
- 05_UE5_Setup/IMPORT_FOUNDATION_PHYSICS_TEST_UE58.py — editor setup automation

FAST TEST IN UE5.8
1. Enable Python Editor Script Plugin if you want automatic setup.
2. Run IMPORT_FOUNDATION_PHYSICS_TEST_UE58.py from Unreal Editor.
3. Open imported Static Mesh and verify Show > Simple Collision: one 3x3x0.2 m box.
4. Place one foundation on Landscape.
5. Attach walls/pillars to Snap.N/S/E/W first, then test corners.
6. Delete/disable foundation support in your structural test logic and check that children transition to unsupported state.

IMPORTANT
The foundation itself should normally be static (Simulate Physics OFF). "Building physics" should be tested through your structural-support logic and collisions; do not let the whole root foundation free-fall during normal placement.
