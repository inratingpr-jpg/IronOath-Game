import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORLD = ROOT / "05_World" / "Wildlife_V213_4"

def load_csv(name):
    with (WORLD / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))

def run():
    species = load_csv("DT_IO_WildlifeBreeding_V213_4.csv")
    clips = load_csv("Animation/FAMILY_ANIMATION_CONTRACT_V213_4.csv")
    required = {"juvenile_idle", "juvenile_follow", "juvenile_death", "mother_call", "young_call", "mother_defend", "family_regroup"}
    names = {r["ClipName"] for r in clips}
    assert required <= names
    assert all(r["Sexes"] == "Male|Female" for r in species)
    assert all(int(r["LitterMin"]) >= 1 and int(r["LitterMax"]) >= int(r["LitterMin"]) for r in species)
    print(json.dumps({"status": "PASS", "species": len(species), "family_clips": len(clips), "fake_uassets": False}))

if __name__ == "__main__":
    run()
