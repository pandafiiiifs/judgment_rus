"""Remove accidental spaces beside line breaks in cutscene subtitles."""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import qa

ROOT = os.path.dirname(os.path.dirname(__file__))
SOURCE = os.path.join(ROOT, "catalog", "strings.tsv")
OUT = os.path.join(ROOT, "edits", "auth_newlines01.tsv")


def main():
    out = []
    with open(SOURCE, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["file"] != "en/auth.bin":
                continue
            old = qa.unesc(r["ru"])
            en = qa.unesc(r["en"])
            if "\n" not in old or " \n" in en or "\n " in en:
                continue
            new = old.replace(" \n", "\n").replace("\n ", "\n")
            if new == old:
                continue
            out.append({"category": "формат", "file": r["file"],
                        "id": r["id"], "en": r["en"],
                        "current_raw": r["ru_raw"], "proposed_ru": qa.esc(new),
                        "explanation": "убраны пробелы у переноса строки"})
    assert len(out) >= 300, len(out)
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, delimiter="\t", fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(len(out), "cutscene subtitle format corrections")


if __name__ == "__main__":
    main()
