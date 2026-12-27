"""Translate relative timestamps in the in-game search results."""
import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
import qa

ROOT = os.path.dirname(os.path.dirname(__file__))
SOURCE = os.path.join(ROOT, "catalog", "strings.tsv")
OUT = os.path.join(ROOT, "edits", "qsearch_time01.tsv")
UNIT = {"s": "сек.", "m": "мин.", "h": "ч.", "d": "дн."}


def main():
    out = []
    with open(SOURCE, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["file"] != "en/qsearch_result.bin" or not r["id"].endswith(":time"):
                continue
            m = re.fullmatch(r"(\d+)([smhd]) ago", r["en"])
            assert m, (r["id"], r["en"])
            value, unit = m.groups()
            new = f"{value} {UNIT[unit]}"
            out.append({"category": "непереведённое", "file": r["file"],
                        "id": r["id"], "en": r["en"],
                        "current_raw": r["ru_raw"], "proposed_ru": qa.esc(new),
                        "explanation": "время публикации"})
    assert len(out) == 77, len(out)
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, delimiter="\t", fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(len(out), "search timestamps")


if __name__ == "__main__":
    main()
