IRONOATH V213 — RUNTIME CANON FIX 01 SAFE

Purpose:
1. Fix current UE5 compile blocker C4458 in IONameWidget.cpp.
2. Remove invalid mineable Bronze ore and restore Tin as the mineable resource.

HOW TO APPLY
------------
Recommended:
1. Copy this entire folder into the ROOT of your IronOath project,
   where the Source folder is visible.
2. Run APPLY_FIX_01_FROM_PROJECT_ROOT.bat
3. The script creates a timestamped backup in Backups/.
4. Rebuild IronOathEditor.

This patch does NOT yet convert the runtime world from 10x10 km to 16x9 km.
That conversion is reserved for FIX_02 so it can be done atomically across
all dependent world-generation files.

Source basis:
- Library IOResourceActor.cpp, version 1
- Compile logs showing C4458 at IONameWidget.cpp lines 57 and 62
