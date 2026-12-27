"""Translate five remaining weapon labels in an otherwise translated table."""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import qa

ROOT = os.path.dirname(os.path.dirname(__file__))
SOURCE = os.path.join(ROOT, "catalog", "strings.tsv")
OUT = os.path.join(ROOT, "edits", "weapon_names21.tsv")
NAMES = {
    "Golden Shaft Club": "золотая дубинка",
    "Yinglong Tonfa": "тонфа инлун",
    "VR Sword": "vr-меч",
    "VR Dual Canes": "парные vr-трости",
    "VR Rail Gun": "vr-рельсотрон",
}


def main():
    out = []
    with open(SOURCE, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["file"] != "en/asset_asset_name_judge.bin" or r["en"] not in NAMES:
                continue
            out.append({"category": "оружие", "file": r["file"],
                        "id": r["id"], "en": r["en"], "current_raw": r["ru_raw"],
                        "proposed_ru": qa.esc(NAMES[r["en"]]),
                        "explanation": "название оружия в игровом каталоге"})
    assert len(out) == len(NAMES)
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, delimiter="\t", fieldnames=list(out[0]))
        writer.writeheader()
        writer.writerows(out)
    print(len(out), "weapon labels")


if __name__ == "__main__":
    main()
