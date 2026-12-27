"""Shorten a drone rival label to fit the leaderboard."""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import qa

ROOT = os.path.dirname(os.path.dirname(__file__))
SRC = os.path.join(ROOT, "edits", "drone_rivals19.tsv")
OUT = os.path.join(ROOT, "edits", "drone_rivals19_final.tsv")


def main():
    with open(SRC, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        fields, rows = reader.fieldnames, list(reader)
    changed = 0
    for row in rows:
        if row["file"] == "en/drone_enemy_division5.bin" and row["id"] == "enemy02:text":
            assert row["en"] == "Apple Pie Rep"
            row["proposed_ru"] = qa.esc("агент эппл пай")
            changed += 1
    assert changed == 1
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, delimiter="\t", fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    print(len(rows), "drone labels; one shortened")


if __name__ == "__main__":
    main()
