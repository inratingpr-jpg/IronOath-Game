"""V213.4 import contract; binds future real animal FBX clips to V213.2 states.
No Unreal assets are synthesized. Run only after real rigs and FBX files exist.
"""
from pathlib import Path
import csv

CONTRACT = Path(__file__).resolve().parents[2] / "05_World" / "Wildlife_V213_4" / "Animation" / "FAMILY_ANIMATION_CONTRACT_V213_4.csv"

def read_contract():
    with CONTRACT.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))

def build_import_plan(fbx_root: str):
    root = Path(fbx_root)
    return [{"clip": row["ClipName"], "source": str(root / f"{row['ClipName']}.fbx"), "state": row["State"]}
            for row in read_contract()]

if __name__ == "__main__":
    print("V213.4 import plan only; no fake .uasset or AnimSequence is created.")
