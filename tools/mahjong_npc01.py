"""Build a full mahjong opponent translation from indexed editorial lines."""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qa

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TRANSLATIONS = os.path.join(ROOT, "review", "mahjong_npc01.txt")
OUTPUT = os.path.join(ROOT, "edits", "mahjong_npc01.tsv")


def main():
    source = []
    with open(os.path.join(ROOT, "catalog", "strings.tsv"), encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            if row["file"] == "en/minigame_mahjong_string_npc.bin":
                source.append(row)
    translated = {}
    with open(TRANSLATIONS, encoding="utf-8") as f:
        for lineno, line in enumerate(f, 1):
            line = line.rstrip("\n")
            if not line or line.startswith("#"):
                continue
            index, sep, text = line.partition("\t")
            assert sep and index.isdecimal() and text, (lineno, line)
            index = int(index)
            assert index not in translated and 0 <= index < len(source), (lineno, index)
            translated[index] = text
    assert len(source) == 286 and len(translated) == 286, (len(source), len(translated))
    out = []
    for i, row in enumerate(source):
        out.append({"category": "непереведённое", "file": row["file"], "id": row["id"],
                    "en": row["en"], "current_raw": row["ru_raw"],
                    "proposed_ru": qa.esc(translated[i]), "explanation": "реплика или имя соперника в маджонге"})
    with open(OUTPUT, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, delimiter="\t", fieldnames=list(out[0]))
        writer.writeheader()
        writer.writerows(out)
    print(len(out), "mahjong NPC edits")


if __name__ == "__main__":
    main()
