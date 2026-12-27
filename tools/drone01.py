"""Translate drone component names and the complete frame descriptions.

Any unknown phrase fails before output.  `en/drone_parts.bin` is read from the
original catalog; no game file is opened for writing.
"""
import csv
import functools
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qa

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PREFIX = {"SMZ": "смз", "Mako Mods": "мако модс", "S-ONE": "с-уан"}
FRAME_STYLE = {
    "Milk": "молочный", "Charcoal": "угольный", "Marine": "морской",
    "Ketchup": "томатный", "Striped": "полосатый", "Checkered": "клетчатый",
    "Flower": "цветочный", "Colorful": "разноцветный", "Nature": "природный",
    "Cute": "милый", "Elegant": "изящный", "Digital Camo": "цифровой камуфляж",
    "Desert Camo": "пустынный камуфляж", "Wood Camo": "лесной камуфляж",
    "Anime": "аниме", "Legendary Dragon": "легендарный дракон",
    "Pearl White": "жемчужно-белый", "Matte Black": "матово-чёрный",
    "Sky Blue": "небесно-голубой", "Burning Red": "огненно-красный",
    "White": "белый", "Black": "чёрный", "Blue": "синий", "Red": "красный",
    "White Alloy": "белый сплав", "Black Alloy": "чёрный сплав",
    "Blue Alloy": "синий сплав", "Red Alloy": "красный сплав",
    "Striped Alloy": "полосатый сплав", "Checkered Alloy": "клетчатый сплав",
    "Flower Alloy": "цветочный сплав", "Colorful Alloy": "разноцветный сплав",
    "Nature Alloy": "природный сплав", "Adorable Alloy": "милый сплав",
    "Elegant Alloy": "изящный сплав", "Digital Camo Alloy": "цифровой камуфляж, сплав",
    "Desert Camo Alloy": "пустынный камуфляж, сплав",
    "Wood Camo Alloy": "лесной камуфляж, сплав",
    "Anime Alloy": "аниме, сплав", "Legend Alloy": "легендарный сплав",
    "Adamant White": "адамант: белый", "Adamant Black": "адамант: чёрный",
    "Adamant Blue": "адамант: синий", "Adamant Red": "адамант: красный",
    "Adamant Streak": "адамант: полоса", "Adamant Grid": "адамант: клетка",
    "Adamant Bloom": "адамант: цветы", "Adamant Kaleidoscope": "адамант: калейдоскоп",
    "Adamant Wilderness": "адамант: дикая природа", "Adamant Clover": "адамант: клевер",
    "Adamant Sparkle": "адамант: блеск", "Adamant Digital Camo": "адамант: цифровой камуфляж",
    "Adamant Desert Camo": "адамант: пустынный камуфляж",
    "Adamant Wood Camo": "адамант: лесной камуфляж",
    "Adamant Anime": "адамант: аниме", "Adamant Dragon": "адамант: дракон",
    "White Chariot": "белая колесница", "Black Chariot": "чёрная колесница",
    "Blue Chariot": "синяя колесница", "Red Chariot": "красная колесница",
    "Striped Chariot": "полосатая колесница", "Checkered Chariot": "клетчатая колесница",
    "Flowered Chariot": "цветочная колесница", "Resplendent Chariot": "сияющая колесница",
    "Natural Chariot": "природная колесница", "Cute Chariot": "милая колесница",
    "Elegant Chariot": "изящная колесница", "Digital Chariot": "цифровая колесница",
    "Desert Chariot": "пустынная колесница", "Wooden Chariot": "деревянная колесница",
    "Cartoon Chariot": "мультяшная колесница", "Legendary Chariot": "легендарная колесница",
}

SPECIAL_NAMES = {
    "Kaito's Cherished Pigeon": "любимый голубь кайто",
    "Decked-out Drone": "навороченный дрон", "Drone-nyan": "дрон-нян",
    "Kaito's Lifelike Pigeon": "реалистичный голубь кайто",
    "UFO Drone": "дрон-нло",
    "Super S Motor": "супермотор s", "Super Motor H": "супермотор h",
    "Thunder God Motor": "мотор бога грома",
    "Modded Thunder God Motor": "мотор бога грома+",
    "Hyper Propeller H": "гиперпропеллер h", "Hyper Propeller S": "гиперпропеллер s",
    "Wind God Propeller": "пропеллер бога ветра",
    "Modded Wind God Propeller": "пропеллер бога ветра+",
    "Low-Cost Turbo": "бюджетное турбо", "God Speed Turbo": "турбо божьей скорости",
    "Modded God Speed Turbo": "турбо божьей скорости+",
    "Low-Cost ESC": "бюджетный контроллер",
    "Lightspeed ESC": "контроллер скорости света",
    "Akashic ESC": "акашический контроллер",
    "Modded Akashic ESC": "акашический контроллер+",
}

FRAME_SENTENCES = {
    "A typical drone frame.": "обычная рама дрона.",
    "Kaito attempted to make the front end look like a pigeon, and this is the result.": "кайто попытался придать передней части вид голубя. вот что получилось.",
    "Part of a drone frame series developed by the SMZ corporation.": "рама из серии, разработанной компанией смз.",
    "Part of a drone frame series developed by Makoto Models, which rivals SMZ.": "рама от макото моделс, конкурента смз.",
    "Popular for their high performance and wide variety of colors to choose from.": "эти рамы ценят за высокие характеристики и широкий выбор цветов.",
    "Both its durability and cost limit are higher than that of typical models.": "прочность и предел стоимости выше, чем у обычных моделей.",
    "One of one of the latest products from S-ONE, a world-class drone parts manufacturer.": "одна из новинок с-уан, всемирно известного производителя деталей для дронов.",
    "One of the latest products from S-ONE, a world-class drone parts manufacturer.": "одна из новинок с-уан, всемирно известного производителя деталей для дронов.",
    "Guards have been installed on the propellers for increased durability.": "защитные кожухи пропеллеров повышают прочность.",
    "These models have higher durability since the propeller comes attached with large guards.": "большие кожухи пропеллеров повышают прочность этих моделей.",
    "Durability and cost limit have been increased significantly by adding protectors to the entire frame.": "защита всей рамы значительно повысила прочность и предел стоимости.",
    "A versatile yet fragile model that minimizes durability for an ultra-high cost limit.": "универсальная, но хрупкая модель: прочность принесена в жертву очень высокому пределу стоимости.",
    "This model is colored a refreshing milky white.": "модель свежего молочно-белого цвета.",
    "This model is colored a rich charcoal black.": "модель глубокого угольно-чёрного цвета.",
    "This model is colored as blue as the ocean.": "модель цвета синего океана.",
    "This model is colored a bright ketchup red.": "модель яркого томатно-красного цвета.",
    "This model features a sleek striped design.": "модель со стильным полосатым узором.",
    "This model features a quaint checkered design.": "модель с необычным клетчатым узором.",
    "This model features a charming floral design.": "модель с очаровательным цветочным узором.",
    "This model features a distinctive rainbow of hues.": "модель с ярким радужным узором.",
    "This model features a calming natural design.": "модель с умиротворяющим природным узором.",
    "This model features a cute, heartful design.": "модель с милым узором из сердечек.",
    "This model features a cute, memorable design.": "модель с милым, запоминающимся узором.",
    "This model features an elegant design that gives off a mature vibe.": "модель со сдержанным изящным узором.",
    "This model features an elegant, eye-catching design.": "модель с изящным, заметным узором.",
    "This model features a digital camouflage pattern.": "модель с цифровым камуфляжем.",
    "This model features a digital camouflage design.": "модель с цифровым камуфляжем.",
    "This model features a desert camouflage pattern.": "модель с пустынным камуфляжем.",
    "This model features a desert camouflage design.": "модель с пустынным камуфляжем.",
    "This model has a desert camouflage design.": "модель с пустынным камуфляжем.",
    "This model features a wood camouflage pattern.": "модель с лесным камуфляжем.",
    "This model features a wood camouflage design.": "модель с лесным камуфляжем.",
    "This model features an illustration of Asuka Momokaze, a mainstream anime character.": "модель с изображением аски момокадзе, популярной героини аниме.",
    "Supposedly, the design pays homage to a local legend known throughout Kamurocho...": "говорят, этот узор посвящён местной легенде, известной всему камуротё...",
    "This model is colored a pearlescent white.": "модель жемчужно-белого цвета.",
    "This model is colored matte black.": "модель матово-чёрного цвета.",
    "The color of this model is bluer than the sky on a sunny day.": "модель синее ясного неба.",
    "This model is colored fiery red.": "модель огненно-красного цвета.",
    "This model features a striking polychromatic display.": "модель с ярким многоцветным узором.",
    "This model is colored a simple white.": "модель простого белого цвета.",
    "The color of this model is a simple white.": "модель простого белого цвета.",
    "This model is colored a simple black.": "модель простого чёрного цвета.",
    "This model is colored a simple blue.": "модель простого синего цвета.",
    "This model is colored a simple red.": "модель простого красного цвета.",
    "This model features an array of colorful hues.": "модель с разноцветным узором.",
    "This model boasts a brilliant array of colors.": "модель с ярким многоцветным узором.",
    "This model features a majestic array of colors.": "модель с великолепным многоцветным узором.",
    "This model has a bold streak incorporated into its design.": "модель с выразительной полосой в узоре.",
    "This model features a classic grid pattern.": "модель с классическим узором в клетку.",
    "This model features a lush floral design.": "модель с пышным цветочным узором.",
    "This model features an intricate kaleidoscopic design.": "модель со сложным узором калейдоскопа.",
    "This model features a wild, untamed design.": "модель с диким, необузданным узором.",
    "This model features a rather familiar dragon design...": "модель с подозрительно знакомым изображением дракона...",
    "Supposedly, there's someone out there who has this exact tattoo on their back...": "говорят, кто-то носит точно такую же татуировку на спине...",
}

COMPONENT_DETAILS = {
    "motor01": "мотор серии смз.\nобычная модель для высокой скорости. подойдёт тем, кому скорость важнее управляемости.",
    "motor02": "мотор серии смз.\nобычная модель для высокой управляемости. подойдёт тем, кому управляемость важнее скорости.",
    "motor03": "мотор серии смз.\nповышает скорость.",
    "motor04": "мотор серии смз.\nповышает управляемость.",
    "motor05": "мотор серии смз.\nзначительно повышает скорость.",
    "motor06": "мотор серии смз.\nзначительно повышает управляемость.",
    "motor07": "создан косимидзу, бывшим офисным работником, ставшим разработчиком дронов.\nпревосходит обычные моторы. подойдёт тем, кому скорость важнее управляемости.",
    "motor08": "создан косимидзу, бывшим офисным работником, ставшим разработчиком дронов.\nпревосходит обычные моторы. подойдёт тем, кому управляемость важнее скорости.",
    "motor09": "мотор серии макото моделс, конкурента смз.\nповышает скорость за счёт управляемости.",
    "motor10": "мотор серии макото моделс, конкурента смз.\nповышает управляемость за счёт скорости.",
    "motor11": "мотор серии макото моделс, конкурента смз.\nзначительно повышает скорость за счёт управляемости.",
    "motor12": "мотор серии макото моделс, конкурента смз.\nзначительно повышает управляемость за счёт скорости.",
    "motor13": "новый мотор с-уан, всемирно известного производителя деталей для дронов.\nпозволяет летать быстрее.",
    "motor14": "новый мотор с-уан, всемирно известного производителя деталей для дронов.\nзаметно повышает управляемость.",
    "motor15": "мощный мотор с-уан, всемирно известного производителя деталей для дронов.\nпозволяет развивать невероятную скорость.",
    "motor16": "мощный мотор с-уан, всемирно известного производителя деталей для дронов.\nсущественно повышает управляемость.",
    "motor17": "первоклассный мотор с-уан, всемирно известного производителя деталей для дронов.\nпозволяет летать с головокружительной скоростью.",
    "motor18": "первоклассный мотор с-уан, всемирно известного производителя деталей для дронов.\nрезко повышает управляемость.",
    "motor19": "мотор, позволяющий двигаться с божественной скоростью.\nуправляемость невысока, поэтому он подойдёт опытным пилотам на длинных прямых трассах.",
    "motor20": "мотор, делающий дрон быстрейшим на планете.\nиз-за слабой управляемости требует большого мастерства, зато соперничает по скорости с самим богом грома.",
    "propeller01": "пропеллер серии смз.\nобычная модель для высокой управляемости. подойдёт тем, кому управляемость важнее скорости.",
    "propeller02": "пропеллер серии смз.\nобычная модель для высокой скорости. подойдёт тем, кому скорость важнее управляемости.",
    "propeller03": "пропеллер серии смз с улучшенной управляемостью.\nподойдёт тем, кому управляемость важнее скорости.",
    "propeller04": "пропеллер серии смз с улучшенной скоростью.\nподойдёт тем, кому скорость важнее управляемости.",
    "propeller05": "пропеллер серии смз с максимально улучшенной управляемостью.\nподойдёт тем, кому управляемость важнее скорости.",
    "propeller06": "пропеллер серии смз с максимально улучшенной скоростью.\nподойдёт тем, кому скорость важнее управляемости.",
    "propeller07": "пропеллер серии макото моделс, конкурента смз.\nнемного превосходит обычные модели. подойдёт тем, кому управляемость важнее скорости.",
    "propeller08": "пропеллер серии макото моделс, конкурента смз.\nнемного превосходит обычные модели. подойдёт тем, кому скорость важнее управляемости.",
    "propeller09": "пропеллер серии макото моделс, конкурента смз.\nзначительно повышает управляемость за счёт скорости.",
    "propeller10": "пропеллер серии макото моделс, конкурента смз.\nзначительно повышает скорость за счёт управляемости.",
    "propeller11": "пропеллер серии макото моделс, конкурента смз.\nрезко повышает управляемость за счёт скорости.",
    "propeller12": "пропеллер серии макото моделс, конкурента смз.\nрезко повышает скорость за счёт управляемости.",
    "propeller13": "создан косимидзу, бывшим офисным работником, ставшим разработчиком дронов.\nнамного превосходит обычные пропеллеры. подойдёт тем, кому управляемость важнее скорости.",
    "propeller14": "создан косимидзу, бывшим офисным работником, ставшим разработчиком дронов.\nнамного превосходит обычные пропеллеры. подойдёт тем, кому скорость важнее управляемости.",
    "propeller15": "мощный пропеллер с-уан, всемирно известного производителя деталей для дронов.\nобеспечивает отличную управляемость.",
    "propeller16": "мощный пропеллер с-уан, всемирно известного производителя деталей для дронов.\nпозволяет летать с поразительной скоростью.",
    "propeller17": "первоклассный пропеллер с-уан, всемирно известного производителя деталей для дронов.\nобеспечивает превосходную управляемость.",
    "propeller18": "первоклассный пропеллер с-уан, всемирно известного производителя деталей для дронов.\nразгоняет дрон почти до скорости будущего.",
    "propeller19": "пропеллер для максимальной управляемости и манёвренности.\nпри невысокой скорости отлично проходит крутые повороты.",
    "propeller20": "пропеллер с почти телепатически точным управлением.\nневысокую скорость компенсирует исключительная манёвренность.",
    "turbo01": "турбо серии смз.\nусиливает ускорение дрона. недорогая модель с невысокими характеристиками.",
    "turbo02": "турбо серии смз.\nпохоже на обычную модель, но гораздо мощнее.",
    "turbo03": "турбо серии смз.\nулучшенная версия супертурбо.",
    "turbo04": "турбо серии смз.\nполностью доработанная версия супертурбо.",
    "turbo05": "турбо серии макото моделс, конкурента смз.\nпревосходит обычное турбо смз.",
    "turbo06": "турбо серии макото моделс, конкурента смз.\nулучшенная версия собственной модели.",
    "turbo07": "турбо серии макото моделс, конкурента смз.\nзначительно улучшенная версия гипертурбо.",
    "turbo08": "турбо серии макото моделс, конкурента смз.\nполностью доработанная версия гипертурбо.",
    "turbo09": "создано косимидзу, бывшим офисным работником, ставшим разработчиком дронов.\nнедорогое турбо с вполне достойными характеристиками.",
    "turbo10": "новое турбо с-уан, всемирно известного производителя деталей для дронов.\nмощная модель, необходимая для обычной лиги и выше.",
    "turbo11": "мощное турбо с-уан, всемирно известного производителя деталей для дронов.\nулучшенная версия мегатурбо.",
    "turbo12": "первоклассное турбо с-уан, всемирно известного производителя деталей для дронов.\nещё более совершенная версия мегатурбо.",
    "turbo13": "турбо будущего от с-уан, всемирно известного производителя деталей для дронов.\nэтот прорыв значительно превосходит серию мегатурбо.",
    "turbo14": "предел возможностей турбо.\nего взрывное ускорение похоже на божественное чудо.",
    "turbo15": "лучшее турбо для дронов во всём мире.\nсекретная технология поставит в тупик даже инженеров-ракетостроителей.",
    "ESC01": "электронный регулятор скорости от смз.\nне предназначен для гонок, поэтому характеристики скромные.",
    "ESC02": "электронный регулятор скорости от смз.\nобычная модель, которая всё же повышает скорость дрона.",
    "ESC03": "электронный регулятор скорости от смз.\nнеплохая модель с высокой управляемостью и мощным турбо.",
    "ESC04": "электронный регулятор скорости от смз.\nпочти обычная модель, но она усиливает турбо дрона.",
    "ESC05": "электронный регулятор скорости от макото моделс, конкурента смз.\nнемного превосходит модели других компаний. сбалансированы скорость, управляемость и мощность турбо.",
    "ESC06": "электронный регулятор скорости от макото моделс, конкурента смз.\nнемного превосходит модели других компаний. обеспечивает высокую скорость.",
    "ESC07": "электронный регулятор скорости от макото моделс, конкурента смз.\nнемного превосходит модели других компаний. повышает управляемость и мощность турбо.",
    "ESC08": "электронный регулятор скорости от макото моделс, конкурента смз.\nнемного превосходит модели других компаний. повышает мощность турбо.",
    "ESC09": "регулятор скорости от косимидзу, бывшего офисного работника, ставшего разработчиком дронов.\nнедорогая модель с достойными характеристиками.",
    "ESC10": "электронный регулятор скорости от с-уан, всемирно известного производителя деталей для дронов.\nсоздан для мощных дронов. сбалансированы скорость, управляемость и мощность турбо.",
    "ESC11": "электронный регулятор скорости от с-уан, всемирно известного производителя деталей для дронов.\nсоздан для мощных дронов. обеспечивает невероятную скорость.",
    "ESC12": "электронный регулятор скорости от с-уан, всемирно известного производителя деталей для дронов.\nсоздан для мощных дронов. обеспечивает невероятно мощное турбо.",
    "ESC13": "первоклассный регулятор скорости: жертвует мощностью турбо ради максимальной скорости.",
    "ESC14": "первоклассный регулятор скорости: жертвует скоростью ради управляемости и мощного турбо.\nманёвренность и ускорение особенно полезны на извилистых трассах.",
    "ESC15": "регулятор высшего класса с предельной скоростью, управляемостью и мощностью турбо.\nстоит дорого, но выдающиеся характеристики оправдывают цену.",
}


def title(en):
    if en in SPECIAL_NAMES:
        return SPECIAL_NAMES[en]
    brand, sep, rest = en.partition(": ")
    if sep and rest in FRAME_STYLE:
        return PREFIX[brand] + ": " + FRAME_STYLE[rest]
    if sep:
        rest = re.sub(r"\bMotor\b", "мотор", rest)
        rest = re.sub(r"\bPropeller\b", "пропеллер", rest)
        rest = re.sub(r"\bTurbo\b", "турбо", rest)
        rest = re.sub(r"\bESC\b", "контроллер", rest)
        for eng, rus in {"Standard": "обычное", "Super": "супер", "Hyper": "гипер",
                         "Mega": "мега", "Giga": "гига", "Swift": "быстрый",
                         "Mobile": "манёвренный", "Booster": "усиленный", "Express": "скоростной",
                         "Agile": "ловкий", "Power": "мощный", "Supersonic": "сверхзвуковой",
                         "Rocket": "ракетный"}.items():
            rest = re.sub(r"\b" + eng + r"\b", rus, rest)
        rest = re.sub(r"\bMk([23])\b", r"мк\1", rest)
        rest = rest.lower()
        assert not re.search("[A-Z]", rest), en
        return PREFIX[brand] + ": " + rest
    raise KeyError(en)


def balance_lines(text, count):
    """Keep the original number of UI lines while limiting their width."""
    words = text.replace("\n", " ").split()

    @functools.lru_cache(None)
    def solve(start, remaining):
        if remaining == 0:
            return (0, ()) if start == len(words) else (10**9, ())
        best = (10**9, ())
        for end in range(start + 1, len(words) - remaining + 2):
            line = " ".join(words[start:end])
            sub, lines = solve(end, remaining - 1)
            score = max(len(line), sub)
            if score < best[0]:
                best = (score, (line,) + lines)
        return best

    result = solve(0, count)[1]
    assert len(result) == count
    return "\n".join(result)


def main():
    out = []
    with open(os.path.join(ROOT, "catalog", "strings.tsv"), encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            if row["file"] != "en/drone_parts.bin":
                continue
            if row["id"].endswith(":text"):
                translated = title(row["en"])
            elif row["id"].startswith("frame") and row["id"].endswith(":detail"):
                translated = "\n".join(FRAME_SENTENCES[s.strip()] for s in qa.unesc(row["en"]).split("\n"))
            elif row["id"].endswith(":detail"):
                translated = balance_lines(COMPONENT_DETAILS[row["id"].split(":")[0]],
                                           qa.unesc(row["en"]).count("\n") + 1)
            else:
                continue
            out.append({"category": "непереведённое", "file": row["file"], "id": row["id"],
                        "en": row["en"], "current_raw": row["ru_raw"],
                        "proposed_ru": qa.esc(translated), "explanation": "детали дрона"})
    with open(os.path.join(ROOT, "edits", "drone01.tsv"), "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, delimiter="\t", fieldnames=list(out[0]))
        writer.writeheader()
        writer.writerows(out)
    print(f"{len(out)} drone edits")


if __name__ == "__main__":
    main()
