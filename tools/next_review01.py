"""Repair device tags and a reviewed set of awkward cutscene subtitles."""
import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
import qa

ROOT = os.path.dirname(os.path.dirname(__file__))
SOURCE = os.path.join(ROOT, "catalog", "strings.tsv")
OUT = os.path.join(ROOT, "edits", "next_review01.tsv")

AUTH = {
    "a01_010:cinema_telop/#38:#4": "нет, он не выиграл ни одного\nдела. представляешь, насколько это редко?",
    "a01_030:cinema_telop/#16:#5": "какого чёрта!?",
    "a01_030:cinema_telop/#18:#4": "ах да? тогда ты понимаешь, что\nбудет, если не заплатишь!",
    "a01_090:cinema_telop/#40:#5": "впрочем, у них есть офис kj art\nна проспекте сенрё.",
    "a02_035:cinema_telop/#8:#5": "какого чёрта!?",
    "a07_010:cinema_telop/#10:#5": "арестуем не тебя.",
    "a08_010:cinema_telop/#43:#4": "ладно, ты поговоришь с аябе,\nверно? я пошлю с тобой хошино-куна.",
    "a11_030:cinema_telop/#18:#5": "будешь отрицать?",
    "a11_040:cinema_telop/#15:#4": "что будешь делать?",
    "a13_030:cinema_telop/#15:#5": "или сбежишь!?",
    "a13_090:cinema_telop/#52:#4": "погоди... они убьют куроиву.",
    "a13_120:cinema_telop/#13:#4": "он уничтожит ад-9...",
    "a13_160:cinema_telop/#36:#5": "я про ад-9!",
    "a13_170:cinema_telop/#67:#4": "если бы это заметили... это стало бы\nявным доказательством экспериментов.",
    "a13_170:cinema_telop/#67:#5": "и это стало бы явным\nпризнаком опытов над людьми.",
    "a13_190:cinema_telop/#2:#4": "я о том, что снова стал\nадвокатом.",
}
TAG_FILES = {"en/manual.bin", "en/option.bin", "en/pause_tutorial.bin"}
TAG = re.compile(r"<input_device(?:_not)?=keyboard_and_mouse>")


def main():
    out = []
    with open(SOURCE, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["file"] == "en/auth.bin" and r["id"] in AUTH:
                new = AUTH[r["id"]]
                reason = "вычитка сюжетных субтитров по английскому оригиналу"
            elif (r["file"] in TAG_FILES and r["id"] != "change_cloth:explanation"
                  and TAG.search(r["ru_raw"])):
                new = TAG.sub(lambda m: m.group().replace("keyboard_and_mouse", "KEYBOARD_AND_MOUSE"),
                              qa.unesc(r["ru"]))
                reason = "возвращён точный регистр имени устройства в служебном теге"
                assert TAG.search(r["en"].lower())
            else:
                continue
            out.append({"category": "субтитры" if r["file"] == "en/auth.bin" else "разметка",
                        "file": r["file"], "id": r["id"], "en": r["en"],
                        "current_raw": r["ru_raw"], "proposed_ru": qa.esc(new),
                        "explanation": reason})
    assert len(out) == 23, len(out)
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, delimiter="\t", fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(len(out), "subtitles and device tags")


if __name__ == "__main__":
    main()
