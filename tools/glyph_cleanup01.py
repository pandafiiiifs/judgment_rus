"""Replace unsupported punctuation in translated evidence, manual and subtitles."""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import qa

ROOT = os.path.dirname(os.path.dirname(__file__))
SOURCE = os.path.join(ROOT, "catalog", "strings.tsv")
OUT = os.path.join(ROOT, "edits", "glyph_cleanup01.tsv")
IDS = {
    ("en/evidence_item_to_update.bin", "#0:table/#0:#5"),
    ("en/evidence_item_to_update.bin", "#2:table/#0:#5"),
    ("en/evidence_item_to_update.bin", "#66:table/#0:#5"),
    ("en/evidence_item_to_update.bin", "#66:table/#2:#5"),
    ("en/manual.bin", "kabu:table/#6:#6"),
    ("en/manual.bin", "poker:table/#6:#8"),
    ("en/manual.bin", "mahjong0:table/#3:#8"),
    ("en/sound_auth.bin", "speech_list_judge_main_c04:table/#69:#6"),
}


def main():
    out = []
    with open(SOURCE, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if (r["file"], r["id"]) not in IDS:
                continue
            old = qa.unesc(r["ru"])
            new = old.replace("–", "—").replace("\u00a0", " ")
            assert new != old, r["id"]
            out.append({"category": "символы", "file": r["file"],
                        "id": r["id"], "en": r["en"],
                        "current_raw": r["ru_raw"], "proposed_ru": qa.esc(new),
                        "explanation": "замена символа вне русского шрифта"})
    assert len(out) == len(IDS), len(out)
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, delimiter="\t", fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(len(out), "glyph corrections")


if __name__ == "__main__":
    main()
