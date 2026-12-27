"""Fix a shop hint with a stray space and awkward wording."""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import qa

ROOT = os.path.dirname(os.path.dirname(__file__))
SOURCE = os.path.join(ROOT, "catalog", "strings.tsv")
OUT = os.path.join(ROOT, "edits", "msg_cleanup01.tsv")
NEW = ("ягами уже сыт. дальнейшая еда восстановит здоровье,\n"
       "но не даст\n"
       "<color=red>дополнительных эффектов, например получения sp</color>.")


def main():
    out = []
    with open(SOURCE, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["file"] == "en/msg.bin" and r["id"] == "shop:table/#13:#1":
                out.append({"category": "формат", "file": r["file"],
                            "id": r["id"], "en": r["en"],
                            "current_raw": r["ru_raw"], "proposed_ru": qa.esc(NEW),
                            "explanation": "исправлены перенос и формулировка"})
    assert len(out) == 1
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, delimiter="\t", fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print("1 shop hint")


if __name__ == "__main__":
    main()
