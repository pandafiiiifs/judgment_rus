"""Translate rival names shown in the five drone racing divisions."""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import qa

ROOT = os.path.dirname(os.path.dirname(__file__))
SOURCE = os.path.join(ROOT, "catalog", "strings.tsv")
OUT = os.path.join(ROOT, "edits", "drone_rivals19.tsv")
NAMES = {
    "Jack B. Nimble": "ловкий джек", "Sauna Goten CEO": "директор сауны готэн",
    "Tamotti": "тамотти", "Kamuro Pioneer": "пионер камуро",
    "King Koji": "король кодзи", "Ryosuke Iwama": "рёсукэ ивама",
    "Mushroom Freak": "грибной фанат", "Thunder Tiger": "грозовой тигр",
    "TSUBASA": "цубаса", "Takayuki Yagami": "такаюки ягами",
    "Jack B. Quick": "быстрый джек", "Melon Soda": "дынная газировка",
    "One-stringed Kubo": "кубо с одной струной",
    "The Lovely Kanae": "очаровательная канаэ", "KAKERU": "какэру",
    "Anon": "аноним", "Yao": "яо", "Sauna Fauna": "сауна фауна",
    "Macaulay": "маколей", "Drunken Dad": "пьяный папаша",
    "Taro Tanaka": "таро танака", "Captain Asia": "капитан азия",
    "HIBARI": "хибари", "Supersonic Masa": "сверхзвуковой маса",
    "Stingy Ginji": "скупой гиндзи", "Jack B. Swift": "стремительный джек",
    "Ricardo": "рикардо", "Koi Groom": "жених кой",
    "Meatman": "мясник", "Akaushimaru Fan": "фанат акаусимару",
    "Jack B. Lithe": "гибкий джек", "Hamilton": "гамильтон",
    "Shoeshine Joe": "чистильщик обуви джо",
    "The North Wind": "северный ветер", "Kenta Yamaguchi": "кэнта ямагути",
    "Tomoki": "томоки", "Aloha Mola": "алоха мола",
    "Kirara Kisaragi": "кирара кисараги",
    "Apple Pie Rep": "представитель «эппл пай»",
    "Popcorn Frog": "попкорновая лягушка",
    "Little Boy Tetsu": "малыш тэцу", "Taishi Kawaguchi": "тайси кавагути",
    "Fernando": "фернандо", "JIN": "дзин", "Anonymous": "аноним",
    "Jack B. Gone": "исчезнувший джек",
}


def main():
    out = []
    seen = set()
    with open(SOURCE, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if not r["file"].startswith("en/drone_enemy_division"):
                continue
            new = NAMES[r["en"]]
            seen.add(r["en"])
            out.append({"category": "гонки дронов", "file": r["file"],
                        "id": r["id"], "en": r["en"], "current_raw": r["ru_raw"],
                        "proposed_ru": qa.esc(new),
                        "explanation": "имя соперника на экране гонки"})
    assert len(out) == 50 and seen == set(NAMES)
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, delimiter="\t", fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(len(out), "drone racing names")


if __name__ == "__main__":
    main()
