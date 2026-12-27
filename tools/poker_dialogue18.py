"""Pair reviewed poker opponent lines with the fixed English source order."""
import csv
import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import qa

ROOT = os.path.dirname(os.path.dirname(__file__))
SOURCE = os.path.join(ROOT, "catalog", "strings.tsv")
TEXT = os.path.join(ROOT, "review", "poker_dialogue18.txt")
OUT = os.path.join(ROOT, "edits", "poker_dialogue18.tsv")
PAIRS = os.path.join(ROOT, "review", "poker_dialogue18_pairs.tsv")
SOURCE_SHA256 = "06477645cab00aa6c31c0866ca7a7a975d92fd3f8492e88202cb2d13c8187b86"


def main():
    with open(SOURCE, encoding="utf-8-sig", newline="") as f:
        source = [r for r in csv.DictReader(f, delimiter="\t")
                  if r["file"].startswith("en/minigame_poker_com")]
    digest = hashlib.sha256("\n".join("\t".join((r["file"], r["id"], r["en"]))
                                      for r in source).encode("utf8")).hexdigest()
    assert digest == SOURCE_SHA256, "poker source order changed; review translations before pairing"
    translations = []
    with open(TEXT, encoding="utf-8-sig") as f:
        for line in f:
            number, value = line.rstrip("\r\n").split("|", 1)
            assert int(number) == len(translations) + 1
            translations.append(value)
    assert len(source) == len(translations) == 144
    out, pairs = [], []
    for r, new in zip(source, translations):
        out.append({"category": "покер", "file": r["file"], "id": r["id"],
                    "en": r["en"], "current_raw": r["ru_raw"],
                    "proposed_ru": qa.esc(new),
                    "explanation": "реплика или имя соперника в покере"})
        pairs.append({"file": r["file"], "id": r["id"], "en": r["en"], "ru": new})
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, delimiter="\t", fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    with open(PAIRS, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, delimiter="\t", fieldnames=list(pairs[0]))
        w.writeheader()
        w.writerows(pairs)
    print(len(out), "poker opponent labels and lines")


if __name__ == "__main__":
    main()
