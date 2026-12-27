"""Translate all outfit, hairstyle, accessory, and makeup strings."""
import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
import qa

ROOT = os.path.dirname(os.path.dirname(__file__))
SOURCE = os.path.join(ROOT, "catalog", "strings.tsv")
TEXT = os.path.join(ROOT, "review", "cabaret01.txt")
OUT = os.path.join(ROOT, "edits", "cabaret01.tsv")
PREFIX = "en/minigame_cabaret_island_coordinate_"


def main():
    mapping = {}
    with open(TEXT, encoding="utf-8-sig") as f:
        for line in f:
            suffix, ident, value = line.rstrip("\r\n").split("|", 2)
            key = (PREFIX + suffix, ident)
            assert key not in mapping, key
            assert not re.search(r"[а-яё][a-z]|[a-z][а-яё]", value), key
            mapping[key] = value
    out = []
    with open(SOURCE, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            key = (r["file"], r["id"])
            if key not in mapping:
                continue
            out.append({"category": "непереведённое", "file": r["file"],
                        "id": r["id"], "en": r["en"],
                        "current_raw": r["ru_raw"], "proposed_ru": qa.esc(mapping[key]),
                        "explanation": "название или описание элемента внешности"})
    assert len(out) == len(mapping) == 212, (len(out), len(mapping))
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, delimiter="\t", fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(len(out), "cabaret customization strings")


if __name__ == "__main__":
    main()
