"""Translate names and short profile lines in the phone messaging UI."""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import qa

ROOT = os.path.dirname(os.path.dirname(__file__))
SOURCE = os.path.join(ROOT, "catalog", "strings.tsv")
OUT = os.path.join(ROOT, "edits", "phone_names01.tsv")
NAMES = {
    "Rie Tomioka": "риэ томиока", "Makoto Tsukumo": "макото цукумо",
    "Tatsuro": "тацуро", "Mafuyu Fujii": "мафую фудзии",
    "Nanami Matsuoka": "нанами мацуока", "Ohata": "охата",
    "Sakura Amamiya": "сакура амамия", "Jo Masuda": "дзё масуда",
    "Mari": "мари", "Sana Mihama": "сана михама",
    "Masaharu Kaito": "масахару кайто", "Yosuke Saotome": "йоске саотоме",
    "Tsukino Saotome": "цукино саотоме", "Yukko": "юкко",
    "Amane": "аманэ", "Nasugawa": "насугава", "Kim": "ким",
    "Hiroto Nasugawa": "хирото насугава",
}
INTRO = {
    "Learning how to cook ♪": "учусь готовить ♪",
    "So sleepy... ^^;": "так спать хочется... ^^;",
    "Massage out all your knots!": "разомну все ваши мышцы!",
    "Mind over matter": "сила духа важнее тела",
    "World Peace": "мир во всём мире",
    "Full throttle 24/7": "всегда на полной скорости",
    "I look forward to your next visit.": "буду рад вашему следующему визиту.",
    "Let's drink together ♪": "давай выпьем вместе ♪",
    "I'm the girl": "та самая девушка",
    "What color is your calamity?": "какого цвета ваша беда?",
    "I want a drone!": "хочу дрон!",
    "Always thinking up songs": "вечно сочиняю песни",
    "Awright!": "отлично!",
    "I'm the guy": "тот самый парень",
    "Please check out Akaushimaru": "загляните в «акаусимару»",
    "Delicious yakiniku": "вкусное якинику",
    "I love studs!": "обожаю красавчиков!",
}


def main():
    out = []
    with open(SOURCE, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            file = r["file"]
            if file == "en/pause_message.bin" and r["id"].endswith(":name") and r["en"] in NAMES:
                new = NAMES[r["en"]]
            elif file == "en/pause_message_person.bin":
                new = (NAMES if r["id"].endswith(":name") else INTRO)[r["en"]]
            else:
                continue
            out.append({"category": "имя и профиль", "file": file,
                        "id": r["id"], "en": r["en"],
                        "current_raw": r["ru_raw"], "proposed_ru": qa.esc(new),
                        "explanation": "контакт или подпись в телефоне"})
    assert len(out) == 153 + 34, len(out)
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, delimiter="\t", fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(len(out), "phone labels")


if __name__ == "__main__":
    main()
