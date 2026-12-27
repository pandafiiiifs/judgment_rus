"""Translate short lockpicking job prompts and darts rival labels."""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import qa

ROOT = os.path.dirname(os.path.dirname(__file__))
SOURCE = os.path.join(ROOT, "catalog", "strings.tsv")
OUT = os.path.join(ROOT, "edits", "picking_darts01.tsv")

PROMPTS = {
    "${first} ${last} (${pattern}): ${money} yen": "${first} ${last} (${pattern}): ${money} иен",
    "You have a job request.": "поступил заказ.",
    "Thumb turn bypass": "поворотная защёлка",
    "Lock Picking": "вскрытие замка",
    "Gained ${money} yen ": "получено ${money} иен ",
    "Here's your payment for today.": "вот плата за сегодня.",
    "Close": "закрыть",
}
DARTS = {
    "Solo": "соло", "Ryan": "райан", "Sana Mihama": "сана михама",
    "Tsukino Saotome": "цукино саотомэ", "Amane": "аманэ",
    "Nanami Matsuoka": "нанами мацуока", "Daichi Ryuzenji": "дайти рюдзэндзи",
    "Yukiko Tonegawa": "юкико тонэгава",
}


def main():
    out = []
    with open(SOURCE, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["file"] == "en/minigame_picking_job_picking_job.bin" and r["id"].startswith("message:"):
                new = PROMPTS[r["en"]]
            elif r["file"] == "en/minigame_darts_rival_info_judge.bin" and r["en"] in DARTS:
                new = DARTS[r["en"]]
            else:
                continue
            out.append({"category": "задания и соперники", "file": r["file"],
                        "id": r["id"], "en": r["en"], "current_raw": r["ru_raw"],
                        "proposed_ru": qa.esc(new),
                        "explanation": "игровая подпись или короткая подсказка"})
    assert len(out) == 19, len(out)
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, delimiter="\t", fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(len(out), "lockpicking and darts labels")


if __name__ == "__main__":
    main()
