"""Pair reviewed speaker labels with the 490 talk_talker rows."""
import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
import qa
import rufont

ROOT = os.path.dirname(os.path.dirname(__file__))
SOURCE = os.path.join(ROOT, "catalog", "strings.tsv")
TEXT = os.path.join(ROOT, "review", "talker_names01.txt")
OUT = os.path.join(ROOT, "edits", "talker_names01.tsv")


def main():
    unique = []
    with open(TEXT, encoding="utf-8-sig") as f:
        for line in f:
            number, value = line.rstrip("\r\n").split("|", 1)
            assert int(number) == len(unique) + 1, number
            assert not re.search(r"[а-яё][a-z]|[a-z][а-яё]", value), number
            unique.append(value)
    assert len(unique) == 440, len(unique)
    rows = []
    with open(SOURCE, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["file"] == "en/talk_talker.bin":
                rows.append(r)
    assert len(rows) == 490, len(rows)
    english = list(dict.fromkeys(r["en"] for r in rows))
    assert len(english) == len(unique)
    mapping = dict(zip(english, unique))
    out = []
    for r in rows:
        new = mapping[r["en"]]
        if new == rufont.decode(qa.unesc(r["ru_raw"])):
            continue
        out.append({"category": "имя говорящего", "file": r["file"],
                    "id": r["id"], "en": r["en"],
                    "current_raw": r["ru_raw"], "proposed_ru": qa.esc(new),
                    "explanation": "подпись говорящего над репликой"})
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, delimiter="\t", fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(len(out), "speaker labels")


if __name__ == "__main__":
    main()
