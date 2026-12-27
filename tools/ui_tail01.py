"""Translate remaining short camera, inspection, and mahjong labels."""
import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
import qa

ROOT = os.path.dirname(os.path.dirname(__file__))
SOURCE = os.path.join(ROOT, "catalog", "strings.tsv")
OUT = os.path.join(ROOT, "edits", "ui_tail01.tsv")

CAMERA = {
    "Monochrome": "чёрно-белый", "Toy": "игрушка", "Sepia": "сепия",
    "Noir": "нуар", "Cheery": "весёлый", "Hellscape": "адский пейзаж",
    "Red Blues": "красный блюз", "Verdant": "зелень", "Ruby": "рубин",
    "Peridot": "перидот", "Sapphire": "сапфир", "Nostalgic": "ностальгия",
    "Dawn": "рассвет", "Sunset": "закат", "Smokey": "дымка",
    "Moody": "настроение", "Emotional": "эмоции", "Ice Cold": "ледяной",
    "Scorching": "пекло", "Lemon": "лимон", "2bit Retro": "ретро 2 бита",
}

INSPECT = {
    "The Corpse's Eyes": "глаза погибшего",
    "Trash Bag": "мусорный пакет",
    "Ground with No Traces of Blood": "земля без следов крови",
    "Pants Pockets": "карманы брюк",
    "Punk": "хулиган",
    "Current Area": "текущая зона",
    "Around the Hospital Wing": "у больничного корпуса",
    "Around the Underground Parking Lot": "у подземной парковки",
    "Around Kido's Office": "у кабинета кидо",
    "Around the Research Wing": "у исследовательского корпуса",
    "Around the Research Wing Entrance": "у входа в исследовательский корпус",
    "Around the Hospital Wing Entrance": "у входа в больничный корпус",
    "Panty Professor's Turf": "территория профессора в трусиках",
    "Ass Catchem's Turf": "территория ловца задниц",
    "Judge Creep 'n Peep's Turf": "территория судьи-подглядыша",
    "Locked Window": "запертое окно",
    "Wet Sink": "мокрая мойка",
    "Locked Front Door": "запертая входная дверь",
    "Woman's Earring": "женская серьга",
    "Time of Day": "время суток",
    "Azusa Otaki": "азуса отаки",
    "Azusa Otaki?": "азуса отаки?",
    "Shuttered Window": "окно со ставнями",
}

DIRECTION = {"East": "восток", "South": "юг", "West": "запад", "North": "север"}


def main():
    out = []
    with open(SOURCE, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            file = r["file"]
            if file == "en/pause_camera_filter.bin" and r["id"].endswith(":name"):
                new = CAMERA[r["en"]]
            elif file == "en/minigame_mahjong_string_kyoku.bin":
                m = re.fullmatch(r"(East|South|West|North) ([1-4])", r["en"])
                assert m, r["id"]
                new = f"{DIRECTION[m[1]]} {m[2]}"
            elif file == "en/verification_survey.bin" and not r["id"].startswith("test_"):
                new = INSPECT[r["en"]]
            else:
                continue
            out.append({"category": "непереведённое", "file": file,
                        "id": r["id"], "en": r["en"],
                        "current_raw": r["ru_raw"], "proposed_ru": qa.esc(new),
                        "explanation": "короткая видимая подпись интерфейса"})
    assert len(out) == 21 + 16 + 37, len(out)
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, delimiter="\t", fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(len(out), "remaining UI labels")


if __name__ == "__main__":
    main()
