"""Translate the last English-only batting rules page."""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import qa

ROOT = os.path.dirname(os.path.dirname(__file__))
SOURCE = os.path.join(ROOT, "catalog", "strings.tsv")
OUT = os.path.join(ROOT, "edits", "manual_batting01.tsv")
TEXT = """<symbol=case_file_head>курс хоум-ранов


<symbol=case_file_lower_than>управление<symbol=case_file_greater_than>
<symbol=case_file_subhead>двигайте <symbol=button_l_stick>, чтобы навести биту на траекторию мяча.
<symbol=case_file_subhead>нажмите <symbol=button_decide> в нужный момент, чтобы отбить мяч.



<symbol=case_file_lower_than>прохождение курса<symbol=case_file_greater_than>
<symbol=case_file_subhead>сделайте не меньше семи хоум-ранов за десять подач, чтобы получить ранг a и пройти курс."""


def main():
    out = []
    with open(SOURCE, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["file"] == "en/manual.bin" and r["id"] == "batting0:table/#1:#6":
                out.append({"category": "непереведённое", "file": r["file"],
                            "id": r["id"], "en": r["en"],
                            "current_raw": r["ru_raw"], "proposed_ru": qa.esc(TEXT),
                            "explanation": "правила курса хоум-ранов"})
    assert len(out) == 1
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, delimiter="\t", fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print("1 batting rules page")


if __name__ == "__main__":
    main()
