"""Reviewed Russian labels for the 80 baked-in Judgment caption textures."""

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

CHAR_ROLES = {
    "ayabe": "ДЕТЕКТИВ ОТДЕЛА ОРГПРЕСТУПНОСТИ ТОКИЙСКОЙ ПОЛИЦИИ",
    "genda": "ГЛАВА ЮРИДИЧЕСКОЙ КОНТОРЫ ГЭНДЫ",
    "hamura": "КАПИТАН СЕМЬИ МАЦУГАНЭ КЛАНА ТОДЗЁ",
    "hattori": "ВНЕШТАТНЫЙ ЖУРНАЛИСТ",
    "higashi": "ЧЛЕН СЕМЬИ МАЦУГАНЭ КЛАНА ТОДЗЁ",
    "hoshino": "ЮРИСТ В КОНТОРЕ ГЭНДЫ",
    "ichinose": "ЗАМЕСТИТЕЛЬ МИНИСТРА ЗДРАВООХРАНЕНИЯ",
    "izumida": "ПРОКУРОР",
    "kaitou": "ДЕТЕКТИВ АГЕНТСТВА ЯГАМИ",
    "kajihira": "ГЛАВА ХОЛДИНГА КАДЖИХИРА",
    "kido": "ДИРЕКТОР ЦЕНТРА РАЗРАБОТКИ ЛЕКАРСТВ",
    "kuroiwa": "ДЕТЕКТИВ ОТДЕЛА ОРГПРЕСТУПНОСТИ ТОКИЙСКОЙ ПОЛИЦИИ",
    "mafuyu": "ПРОКУРОР",
    "matsukane": "ГЛАВА СЕМЬИ МАЦУГАНЭ КЛАНА ТОДЗЁ",
    "morita": "ГЛАВНЫЙ ПРОКУРОР",
    "murase": "ЛЕЙТЕНАНТ КЛАНА КЁРЕЙ",
    "ookubo": "ОБВИНЯЕМЫЙ ПО ДЕЛУ ОБ УБИЙСТВЕ В ЦПРЛ",
    "saori": "ЮРИСТ В КОНТОРЕ ГЭНДЫ",
    "shintani": "ЮРИСТ В КОНТОРЕ ГЭНДЫ",
    "shioya": "КАПИТАН КЛАНА КЁРЕЙ",
    "shouno": "ИССЛЕДОВАТЕЛЬ ЦЕНТРА РАЗРАБОТКИ ЛЕКАРСТВ",
    "sugiura": "БЫВШИЙ ВОР",
    "yagami": "ЮРИСТ В КОНТОРЕ ГЭНДЫ",
}

CHAR_NAMES = {
    "hamura": "КЁХЕЙ ХАМУРА",  # visually approved in screen01
    "matsukane": "МИЦУГУ МАЦУГАНЭ",
    "shouno": "ЁДЗИ ШОНО",
}

SB = {
    "adtec9": ("ИССЛЕДОВАТЕЛИ AD-9", ""),
    "amon": ("ШИН АМОН", ""),
    "chinpira": ("УЛИЧНЫЕ БАНДИТЫ", ""),  # visually approved in screen01
    "hamura": ("КАПИТАН СЕМЬИ МАЦУГАНЭ", "КЁХЕЙ ХАМУРА"),
    "higashi": ("СЕМЬЯ МАЦУГАНЭ, КЛАН ТОДЗЁ", "ТОРУ ХИГАСИ"),
    "homeless": ("БЕЗДОМНЫЕ", ""),
    "honda": ("ГЛАВАРЬ БАНДЫ КЭЙХИН", "РЕНДЗИ ХОНДА"),
    "kasai": ("ГЛАВАРЬ БАНДЫ КЭЙХИН", "КЭНТА КАСАИ"),
    "kido": ("ДИРЕКТОР ЦЕНТРА РАЗРАБОТКИ ЛЕКАРСТВ", "РЮСУКЭ КИДО"),
    "koga": ("ГЛАВАРЬ БАНДЫ КЭЙХИН", "МАЦУХИСА КОГА"),
    "kousei": ("НАЁМНЫЕ УБИЙЦЫ МИНЗДРАВА", ""),
    "kuroiwa": ("ОТДЕЛ ОРГПРЕСТУПНОСТИ ТОКИЙСКОЙ ПОЛИЦИИ", "МИЦУРУ КУРОИВА"),
    "kyourei": ("КЛАН КЁРЕЙ", ""),
    "mashiko": ("ОХРАННИК ЦЕНТРА РАЗРАБОТКИ ЛЕКАРСТВ", "МАШИКО"),
    "matsukane": ("СЕМЬЯ МАЦУГАНЭ", ""),
    "murase": ("ЛЕЙТЕНАНТ КЛАНА КЁРЕЙ", "АКИРА МУРАСЭ"),
    "nazo": ("ТАИНСТВЕННЫЙ НАПАДАВШИЙ", ""),
    "nazos": ("ТАИНСТВЕННЫЕ НАПАДАВШИЕ", ""),
    "ozaki": ("ЛЕЙТЕНАНТ СЕМЬИ МАЦУГАНЭ", "КОДЗИРО ОДЗАКИ"),
    "police": ("ПОЛИЦИЯ", ""),
    "sakakiba": ("ГЛАВАРЬ БАНДЫ КЭЙХИН", "КАЙТО САКАКИБА"),
    "sharuru": ("СОТРУДНИК «ЧАРЛЬЗА»", ""),
    "shioya": ("КАПИТАН КЛАНА КЁРЕЙ", "САТОСИ СИОЯ"),
    "tashiro": ("СЕМЬЯ МАЦУГАНЭ, КЛАН ТОДЗЁ", "ТАСИРО"),
    "umazuki": ("ДЕТЕКТИВ-ИГРОК", ""),
}

EB = {
    "ayashii_man": "ПОДОЗРИТЕЛЬНЫЙ МУЖЧИНА",
    "bomber": "ПОДРЫВНИК",
    "chinpira": "УЛИЧНЫЕ БАНДИТЫ",
    "chinpira_solo": "УЛИЧНЫЙ БАНДИТ",
    "crow": "ВОРОН",
    "debagame": "ПОДГЛЯДЫВАЮЩИЙ СУДЬЯ",
    "gamo": "ТАЦУЯ ГАМО",
    "garawaru_man": "УГРОЖАЮЩИЙ МУЖЧИНА",
    "garawaru_men": "УГРОЖАЮЩИЕ МУЖЧИНЫ",
    "honda": "БАНДА ХОНДЫ",
    "ishikawa": "СИНДЗАБУРО ИСИКАВА",
    "kaito": "МАСАХАРУ КАЙТО",
    "kamuro_people": "МЕСТНЫЕ ЖИТЕЛИ",
    "kasai": "БАНДА КАСАИ",
    "keihin_chinpira": "БАНДА КЭЙХИН",
    "koga": "БАНДА КОГИ",
    "kyourei": "КЛАН КЁРЕЙ",
    "matsukane": "СЕМЬЯ МАЦУГАНЭ",
    "nazo_men": "ТАИНСТВЕННЫЕ ЛЮДИ",
    "oshiri": "ЛОВЕЦ ЗАДНИЦ",
    "panty": "ПРОФЕССОР ТРУСИКОВ",
    "ryan": "РАЙАН АКОСТА",
    "ryuzenji": "ДАИЧИ РЮЗЕНДЗИ",
    "sakakiba": "БАНДА САКАКИБЫ",
    "settodan": "ГРАБИТЕЛИ",
    "sugoroku01": "БОЕВАЯ МИССИЯ",
    "sugoroku02": "БОНУСНАЯ МИССИЯ",
    "sugoroku03": "ОСОБАЯ МИССИЯ",
    "tachiwaru_man": "АГРЕССИВНЫЙ МУЖЧИНА",
    "tachiwaru_men": "АГРЕССИВНЫЕ МУЖЧИНЫ",
    "tanago": "КЭНДЗИ ТАНАГО",
    "yakuza": "ЯКУДЗА",
}


def main():
    source = ROOT / "review/ui_caption/inventory.tsv"
    with source.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    output = []
    used = {"character": set(), "battle_start": set(), "battle_end": set()}
    for row in rows:
        file = Path(row["entry"]).stem
        group = row["group"]
        if group == "character":
            key = file.removeprefix("caption_character_")
            name = CHAR_NAMES.get(key, row["ru"].upper())
            text = (name, CHAR_ROLES[key])
        elif group == "battle_start":
            key = file.removeprefix("bc_sb_")
            text = SB[key]
        else:
            key = file.removeprefix("bc_eb_")
            text = (EB[key], "")
        used[group].add(key)
        if not text[0] or (group == "character" and not text[1]):
            raise ValueError(file)
        output.append({**row, "line1": text[0], "line2": text[1]})
    for group, mapping in (("character", CHAR_ROLES), ("battle_start", SB), ("battle_end", EB)):
        if used[group] != set(mapping):
            raise ValueError(f"{group}: missing {set(mapping)-used[group]}, extra {used[group]-set(mapping)}")
    out = ROOT / "review/ui_caption/translation_manifest.tsv"
    with out.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(output[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(output)
    print(out, len(output), "character", len(used["character"]),
          "battle_start", len(used["battle_start"]), "battle_end", len(used["battle_end"]))


if __name__ == "__main__":
    main()
