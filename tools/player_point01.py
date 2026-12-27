"""Translate visible counters and resource names; preserve pure format placeholders."""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import qa

ROOT = os.path.dirname(os.path.dirname(__file__))
SOURCE = os.path.join(ROOT, "catalog", "strings.tsv")
OUT = os.path.join(ROOT, "edits", "player_point01.tsv")
LABEL = {
    "money:title": "деньги", "stomach:title": "сытость",
    "ten_mahjong:title": "очки маджонга", "ten_mahjong:format": "${value} очк.",
    "ability_hit_point:title": "здоровье", "ability_attack:title": "атака",
    "ability_defense:title": "защита", "ability_agility:title": "уклонение",
    "ability_heat_gauge:title": "шкала ex", "ability_resist_sword:title": "защита от клинков",
    "ability_resist_gun:title": "защита от пуль", "ability_stamina:title": "выносливость",
    "toba_kifuda:format": "${value} очк.",
    "toba_kifuda:have_title": "ваши очки", "toba_kifuda:bet_title": "ставка",
    "casino_chip:have_title": "фишек осталось:", "casino_chip:bet_title": "фишек поставлено:",
    "exp_sp:title": "sp",
}


def main():
    out = []
    with open(SOURCE, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["file"] != "en/player_point.bin" or r["id"] not in LABEL:
                continue
            out.append({"category": "непереведённое", "file": r["file"],
                        "id": r["id"], "en": r["en"],
                        "current_raw": r["ru_raw"], "proposed_ru": qa.esc(LABEL[r["id"]]),
                        "explanation": "видимое название или формат счётчика"})
    assert len(out) == len(LABEL), len(out)
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, delimiter="\t", fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(len(out), "resource labels")


if __name__ == "__main__":
    main()
