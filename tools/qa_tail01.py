"""Repair a device tag's case and two subtitle line breaks."""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import qa

ROOT = os.path.dirname(os.path.dirname(__file__))
SOURCE = os.path.join(ROOT, "catalog", "strings.tsv")
OUT = os.path.join(ROOT, "edits", "qa_tail01.tsv")
TARGET = {
    ("en/pause_tutorial.bin", "change_cloth:explanation"): None,
    ("en/sound_auth.bin", "speech_list_judge_main_c12:table/#389:#4"):
        "хех. да, пожалуй, самое интересное\nможет подождать.",
    ("en/sound_auth.bin", "speech_list_judge_main_c12:table/#389:#6"):
        "хех. да, пожалуй, самое интересное\nможет подождать.",
}


def main():
    out = []
    with open(SOURCE, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            key = (r["file"], r["id"])
            if key not in TARGET:
                continue
            new = TARGET[key]
            if new is None:
                new = r["ru"].replace("keyboard_and_mouse", "KEYBOARD_AND_MOUSE").replace("нее", "неё")
                assert new.count("KEYBOARD_AND_MOUSE") == 2
            out.append({"category": "финальная проверка", "file": r["file"],
                        "id": r["id"], "en": r["en"], "current_raw": r["ru_raw"],
                        "proposed_ru": qa.esc(new),
                        "explanation": "исправление регистра служебного тега или пробела у переноса"})
    assert len(out) == 3, len(out)
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, delimiter="\t", fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(len(out), "QA fixes")


if __name__ == "__main__":
    main()
