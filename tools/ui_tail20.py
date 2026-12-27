"""Translate remaining small player-facing tables; keep technical keys intact."""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import qa

ROOT = os.path.dirname(os.path.dirname(__file__))
SOURCE = os.path.join(ROOT, "catalog", "strings.tsv")
OUT = os.path.join(ROOT, "edits", "ui_tail20.tsv")
TARGET = {
    "en/continue_info_root.bin": {
        "Retry": "повторить", "Return to Title Screen": "вернуться в главное меню",
    },
    "en/dialog_info.bin": {
        "New info has been added to your Case File.": "в файл дела добавлены новые сведения.",
        " <symbol=case_file_right_arrow> Evidence Updated":
            " <symbol=case_file_right_arrow> улики обновлены",
        " <symbol=case_file_right_arrow> Persons of Interest Updated":
            " <symbol=case_file_right_arrow> действующие лица обновлены",
        " <symbol=case_file_right_arrow> Case Synopsis Updated":
            " <symbol=case_file_right_arrow> описание дела обновлено",
    },
    "en/drone_enemy_etc.bin": {
        "Battle Drone": "боевой дрон", "Black Drone": "чёрный дрон",
        "Judge Creep 'n Peep": "подглядывающий судья",
    },
    "en/msg_unit.bin": {
        "${value} People": "${value} чел.",
        "Rank: ${value}": "ранг: ${value}",
    },
    "en/pause_trial_root.bin": {
        "View Controls": "управление", "Check Missions": "задания",
        "Return to Title": "в главное меню", "Settings": "настройки",
    },
    "en/player.bin": {
        "Yagami": "ягами", "Takayuki Yagami": "такаюки ягами",
    },
    "en/player_skill_category.bin": {
        "Battle": "боевые", "EX Action": "ex-действия",
        "Physical": "физические", "Special": "особые",
    },
}


def main():
    out = []
    seen = {name: set() for name in TARGET}
    with open(SOURCE, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            table = TARGET.get(r["file"])
            if not table or r["en"] not in table:
                continue
            seen[r["file"]].add(r["en"])
            out.append({"category": "непереведённый интерфейс", "file": r["file"],
                        "id": r["id"], "en": r["en"], "current_raw": r["ru_raw"],
                        "proposed_ru": qa.esc(table[r["en"]]),
                        "explanation": "короткая игровая подпись"})
    assert all(seen[k] == set(v) for k, v in TARGET.items())
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, delimiter="\t", fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(len(out), "remaining small UI labels")


if __name__ == "__main__":
    main()
