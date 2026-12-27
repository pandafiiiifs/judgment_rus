"""Pair reviewed social search translations with source catalog IDs."""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import qa

ROOT = os.path.dirname(os.path.dirname(__file__))
SOURCE = os.path.join(ROOT, "catalog", "strings.tsv")
TEXT = os.path.join(ROOT, "review", "qsearch_posts01.txt")
OUT = os.path.join(ROOT, "edits", "qsearch_posts01.tsv")


def main():
    lines = []
    with open(TEXT, encoding="utf-8") as f:
        for line in f:
            number, value = line.rstrip("\n").split("|", 1)
            assert int(number) == len(lines) + 1, number
            lines.append(qa.unesc(value))
    assert len(lines) == 77, len(lines)
    out = []
    with open(SOURCE, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["file"] != "en/qsearch_result.bin" or not r["id"].endswith(":contents"):
                continue
            text = lines[len(out)]
            out.append({"category": "непереведённое", "file": r["file"],
                        "id": r["id"], "en": r["en"],
                        "current_raw": r["ru_raw"], "proposed_ru": qa.esc(text),
                        "explanation": "перевод публикации в поисковой ленте"})
    assert len(out) == len(lines), len(out)
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, delimiter="\t", fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(len(out), "search posts")


if __name__ == "__main__":
    main()
