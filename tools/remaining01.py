"""Prepare a reviewed batch for the batting courses and object names.

Reads the immutable catalog; writes only edits/remaining01.tsv.  Any English
string without an explicit translation is deliberately left untouched.
"""
import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qa

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOG = os.path.join(ROOT, "catalog", "strings.tsv")
OUTPUT = os.path.join(ROOT, "edits", "remaining01.tsv")

OBJECTS = {
    "Amp": "усилитель", "Bunny Plush": "плюшевый кролик",
    "Espresso Maker": "кофемашина", "Towel Warmer": "подогреватель полотенец",
    "Gas Stove": "газовая плита", "Gas Canister": "газовый баллон",
    "Capsule Toy": "игрушка в капсуле", "Crash Cushion": "защитная подушка",
    "Teddy Bear": "плюшевый медведь", "Coffee Pot": "кофейник",
    "Coffee Maker": "кофеварка", "Traffic Cone": "дорожный конус",
    "Trash Can": "мусорный бак", "Concrete Block": "бетонный блок",
    "Signpost": "указатель", "Soccer Ball": "футбольный мяч",
    "Submachine Gun": "пистолет-пулемёт", "Cocktail Shaker": "шейкер",
    "Watering Can": "лейка", "Stool": "табурет", "Speaker": "колонка",
    "Sofa": "диван", "Tire": "покрышка", "Cardboard Box": "картонная коробка",
    "Cooler": "холодильник", "Table": "стол", "TV": "телевизор",
    "Steel Drum": "металлическая бочка", "Drink Dispenser": "автомат с напитками",
    "Crowbar": "лом", "Basket": "корзина", "Computer": "компьютер",
    "Hammer": "молоток", "Beer Keg": "пивной кег", "Bottle": "бутылка",
    "Plastic Case": "пластиковый ящик", "Plate": "тарелка", "Buoy": "буй",
    "Plastic Bottle": "пластиковая бутылка", "Bench": "скамейка",
    "Monitor": "монитор", "Lamp": "лампа", "Lamp Stand": "торшер",
    "Record Player": "проигрыватель", "Rocket Launcher": "гранатомёт",
    "Wagon": "тележка", "Chair": "стул", "Medical Equipment": "медицинское оборудование",
    "18 Liter Drum": "канистра на 18 литров", "Ashtray": "пепельница",
    "Signboard": "вывеска", "Can": "банка", "Plant": "растение",
    "Giant Cone": "огромный конус", "Metal Bat": "металлическая бита",
    "Construction Sign": "строительный знак", "Baseball": "бейсбольный мяч",
    "Umbrella Stand": "подставка для зонтов", "Child Seat": "детское кресло",
    "Office Supplies": "канцелярские принадлежности", "Bicycle": "велосипед",
    "Wheelchair": "инвалидная коляска", "Cask": "бочка",
    "Sand Weight": "мешок с песком", "Crutches": "костыли",
    "Rice Cooker": "рисоварка", "Large Pot": "большая кастрюля",
    "Ice Machine": "льдогенератор", "Desk": "письменный стол",
    "Cart": "тележка", "Shelf": "полка", "Wok": "вок",
    "Iron Pipe": "железная труба", "Steel Plate": "стальная плита",
    "Electric Pot": "электрочайник", "Generator": "генератор",
    "Ice Bucket": "ведёрко со льдом", "Wooden Bucket": "деревянное ведро",
    "Powder Bag": "мешок с порошком", "Directional Signboard": "указатель направления",
    "Wooden Katana": "деревянная катана", "Infusion Pump": "инфузионный насос",
    "Traffic Wand": "сигнальный жезл", "Vase": "ваза", "Chopsticks": "палочки для еды",
    "Kali Sticks": "палки кали", "Shotgun": "дробовик", "Tonfa": "тонфа",
    "Steel Knuckles": "стальные кастеты", "Gun": "пистолет", "Pole": "шест",
    "Nunchaku": "нунчаки", "Golf Club": "клюшка для гольфа",
    "Cane": "трость", "Tankard": "пивная кружка",
    "Massage Machine": "массажёр", "Lumber": "деревянный брус",
    "Special Police Baton": "полицейская дубинка", "Burning Lumber": "горящий брус",
    "Daruma": "дарума", "Bucket": "ведро", "Candle": "свеча",
    "Cow Statue": "статуя коровы", "Air Purifier": "очиститель воздуха",
    "Dish": "блюдо", "Lighting": "светильник", "Screen": "ширма",
    "Desk Lamp": "настольная лампа", "Special Chair": "особый стул",
    "Styrofoam Case": "пенопластовый ящик", "Bonsai": "бонсай",
    "Bat": "бита", "Blackjack": "дубинка", "Bike": "мотоцикл",
    "Mahjong Table": "стол для маджонга", "Stun Grenade": "светошумовая граната",
    "Decorative Spear": "декоративное копьё", "Stun Gun": "электрошокер",
    "Flash Bang": "светошумовая граната", "Long Iron Pipe": "длинная железная труба",
    "Scooter": "скутер", "Partition": "перегородка", "Scaffolding": "строительные леса",
    "Lantern": "фонарь", "Salt Shaker": "солонка", "War Fan": "боевой веер",
    "Camera": "камера", "Super Baseball": "супермяч для бейсбола",
    "Plunger": "вантуз", "Bowling Ball": "шар для боулинга",
}

COURSE_NAMES = {
    "King of Kamurocho": "король камуротё",
    "Titan of Tokyo": "титан токио",
    "Ace of Japan": "ас японии",
    "Global Goliath": "мировой гигант",
    "Home Run Hell": "адские хоум-раны",
    "Chaotic Challenge": "хаотичный вызов",
}

PITCHES = {
    "Fastball": "фастбол", "Two-seam": "двухшовный фастбол",
    "Curveball": "кёрвбол", "Drop": "дроп", "Change-up": "чейнджап",
    "Hard Slider": "жёсткий слайдер", "Slider": "слайдер",
    "Cutter": "каттер", "Shoot": "шут", "Splitter": "сплиттер",
    "Forkball": "форкбол",
}

COURSE_DESCRIPTIONS = {
    "The legend of the baseball world returns to strike you out!": "легенда бейсбола вернулась, чтобы выбить вас из игры!",
    "Face off against the ultimate pitcher of the modern era!": "сразитесь с лучшим питчером современности!",
    "Smash those pitches into the sky and change the history of baseball!": "отправьте мячи в небо и войдите в историю бейсбола!",
    "Stop a megalomaniac pitcher aiming to rule the baseball world!": "остановите питчера, мечтающего править миром бейсбола!",
    "A home run course so difficult, even the devil himself couldn't complete it!": "курс хоум-ранов, который не осилил бы и сам дьявол!",
    "A challenging course with fast and aggressive pitches.": "сложный курс с быстрыми, напористыми подачами.",
    "A challenging course with straight and curved pitches.": "сложный курс с прямыми и кручёными подачами.",
    "A challenging course with rapidly falling pitches.": "сложный курс с резко падающими мячами.",
    "A challenging course with a combination of tricky throws.": "сложный курс с сочетанием хитрых подач.",
    "A challenging course with three types of tricky throws.": "сложный курс с тремя видами хитрых подач.",
    "A challenging course with aggressive pitches and swift sliders.": "сложный курс с мощными подачами и быстрыми слайдерами.",
    "A challenging course with tricky throws at high velocity.": "сложный курс с быстрыми и хитрыми подачами.",
    "A challenging course with tricky throws coming from all angles.": "сложный курс с хитрыми подачами под разными углами.",
    "A challenging course with a variety of high-speed pitches.": "сложный курс с разными видами быстрых подач.",
    "A challenging course with omnidirectional pitching at ferocious velocity.": "сложный курс с быстрыми подачами во всех направлениях.",
    "A challenge course so difficult, even the devil himself couldn't complete it!": "курс испытаний, который не осилил бы и сам дьявол!",
}


def translate_batting(row):
    en = qa.unesc(row["en"])
    col = row["id"].rsplit(":", 1)[1]
    if col == "difficulty":
        match = re.fullmatch(r"(.+?)( Lv\. ([1-3]))?", en)
        return COURSE_NAMES[match[1]] + (f" ур. {match[3]}" if match[3] else "")
    if col == "text_1":
        match = re.fullmatch(r"(Hit|Score) (\d+) or more (home runs|runs) within 10 pitches to clear the course\.", en)
        assert match, en
        what = "хоум-ранов" if match[3] == "home runs" else "очков"
        return f"наберите не менее {match[2]} {what} за 10 подач, чтобы пройти курс."
    if col == "text_2":
        intro, details = en.split("\n", 1)
        assert details.startswith("[Pitch Type] "), en
        translated = COURSE_DESCRIPTIONS[intro] + "\n[тип подачи] "
        details = details[len("[Pitch Type] "):]
        if details == "Unknown":
            return translated + "неизвестно"
        for original, replacement in sorted(PITCHES.items(), key=lambda p: -len(p[0])):
            details = re.sub(r"(?<=>)" + re.escape(original) + r"(?=</color>)", replacement, details)
        assert not re.search(r">[A-Za-z][^<]*</color>", details), details
        return translated + details
    raise AssertionError(row["id"])


def main():
    rows = []
    with open(CATALOG, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            if row["file"] == "en/asset_asset_name_judge.bin" and row["en"] in OBJECTS:
                proposed = OBJECTS[row["en"]]
                reason = "название предмета"
            elif row["file"] == "en/minigame_batting_center_course.bin":
                proposed = translate_batting(row)
                reason = "название или описание курса"
            else:
                continue
            assert row["status"] == "identical", (row["id"], row["status"])
            rows.append({"category": "непереведённое", "file": row["file"], "id": row["id"],
                         "en": row["en"], "current_raw": row["ru_raw"],
                         "proposed_ru": qa.esc(proposed), "explanation": reason})
    assert len([r for r in rows if r["file"] == "en/minigame_batting_center_course.bin"]) == 54
    with open(OUTPUT, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, delimiter="\t", fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rows)} proposals -> {OUTPUT}")


if __name__ == "__main__":
    main()
