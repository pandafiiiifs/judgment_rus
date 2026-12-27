"""Initial glossary of names and terms for the Russian Judgment translation.

The spelling variants below were found in the current translation
(review/qa_names.tsv lists the automatically detected candidates). For each
term the script counts every variant in lines whose English text contains the
term, and proposes the most frequent one as the preferred spelling.
If the runner-up is used at least 30% as often, the entry is marked
"нужно решение": the choice is the editor's, not the script's.

Output: review/glossary.tsv
Usage:  python -I tools/glossary.py
"""
import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qa  # noqa: E402

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(PROJECT, "review", "glossary.tsv")

# (english term, regex for the English text, kind, [(russian spelling, regex for the Russian text)], note)
SPEC = [
    ("Yagami", r"\bYagami", "имя", [("ягами", r"ягам")], ""),
    ("Kaito", r"\bKaito", "имя", [("кайто", r"кайт"), ("каито", r"каит")], ""),
    ("Hamura", r"\bHamura", "имя", [("хамура", r"хамур")], ""),
    ("Saori", r"\bSaori", "имя", [("саори", r"саори")], ""),
    ("Sugiura", r"\bSugiura", "имя", [("сугиура", r"сугиур")], ""),
    ("Tsukumo", r"\bTsukumo", "имя", [("цукумо", r"цукумо")], ""),
    ("Higashi", r"\bHigashi", "имя", [("хигаси", r"хигаси"), ("хигаши", r"хигаши")], ""),
    ("Genda", r"\bGenda", "имя", [("генда", r"генд"), ("гэнда", r"гэнд")], ""),
    ("Shintani", r"\bShintani", "имя", [("синтани", r"синтан"), ("шинтани", r"шинтан")], ""),
    ("Shono", r"\bShono", "имя", [("шоно", r"шоно"), ("сёно", r"сёно"), ("шёно", r"шёно")], ""),
    ("Kuroiwa", r"\bKuroiwa", "имя", [("куроива", r"куроив")], ""),
    ("Kume", r"\bKume\b", "имя", [("кумэ", r"кумэ"), ("куме", r"куме(?![а-яё])")], ""),
    ("Kido", r"\bKido", "имя", [("кидо", r"кидо")], ""),
    ("Okubo", r"\bOkubo", "имя", [("окубо", r"окубо")], ""),
    ("Ayabe", r"\bAyabe", "имя", [("аябэ", r"аябэ"), ("аябе", r"аябе(?![а-яё])"), ("айабе", r"айаб")], ""),
    ("Hashiki", r"\bHashiki", "имя", [("хашики", r"хашик"), ("хасики", r"хасик")], ""),
    ("Kajihira", r"\bKajihira", "имя", [("кадзихира", r"кадзихир"), ("каджихира", r"каджихир")], ""),
    ("Murase", r"\bMurase", "имя", [("мурасэ", r"мурасэ"), ("мурасе", r"мурасе(?![а-яё])")], ""),
    ("Ichinose", r"\bIchinose", "имя", [("ичиносэ", r"ичиносэ"), ("ичиносе", r"ичиносе(?![а-яё])"),
                                         ("итиносэ", r"итиносэ"), ("итиносе", r"итиносе(?![а-яё])")], ""),
    ("Hoshino", r"\bHoshino", "имя", [("хошино", r"хошин"), ("хосино", r"хосин")], ""),
    ("Terasawa", r"\bTerasawa", "имя", [("терасава", r"терасав"), ("тэрасава", r"тэрасав")], ""),
    ("Michio", r"\bMichio", "имя", [("мичио", r"мичио"), ("митио", r"митио")], ""),
    ("Shinpei", r"\bShinpei", "имя", [("синпэй", r"синпэ"), ("синпей", r"синпе"), ("шинпэй", r"шинпэ"),
                                       ("шинпей", r"шинпе"), ("симпэй", r"симпэ"), ("симпей", r"симпе")], ""),
    ("Amane", r"\bAmane", "имя", [("аманэ", r"аманэ"), ("амане", r"амане(?![а-яё])")], ""),
    ("Yosuke", r"\bYosuke", "имя", [("йосукэ", r"йосукэ"), ("йосуке", r"йосуке"), ("ёсукэ", r"ёсукэ"),
                                     ("ёсуке", r"ёсуке")], ""),
    ("Yusuke", r"\bYusuke", "имя", [("юсукэ", r"юсукэ"), ("юсуке", r"юсуке")], ""),
    ("Tashiro", r"\bTashiro", "имя", [("таширо", r"ташир"), ("тасиро", r"тасир")], ""),
    ("Ishimatsu", r"\bIshimatsu", "имя", [("ишимацу", r"ишимац"), ("исимацу", r"исимац")], ""),
    ("Oikawa", r"\bOikawa", "имя", [("оикава", r"оикав"), ("ойкава", r"ойкав")], ""),
    ("Hachitani", r"\bHachitani", "имя", [("хачитани", r"хачитан"), ("хатитани", r"хатитан")], ""),
    ("Hashimoto", r"\bHashimoto", "имя", [("хашимото", r"хашимот"), ("хасимото", r"хасимот")], ""),
    ("Meguro", r"\bMeguro", "имя", [("мегуро", r"мегур"), ("мэгуро", r"мэгур")], ""),
    ("Deguchi", r"\bDeguchi", "имя", [("дегучи", r"дегуч"), ("дэгути", r"дэгут")], ""),
    ("Ryuzenji", r"\bRyuzenji", "имя", [("рюдзэндзи", r"рюдзэндз"), ("рюдзендзи", r"рюдзендз"),
                                         ("рюзенджи", r"рюзендж")], ""),
    ("Izumida", r"\bIzumida", "имя", [("изумида", r"изумид"), ("идзумида", r"идзумид")], ""),
    ("Bram", r"\bBram", "имя", [("брэм", r"брэм"), ("брам", r"брам(?![а-яё]{3})")], ""),
    ("Matsugane", r"\bMatsugane", "имя/семья", [("мацуганэ", r"мацуганэ"), ("мацугане", r"мацугане")], ""),
    ("Kyorei", r"\bKyorei", "клан", [("кёрэй", r"кёрэ"), ("кёрей", r"кёре"), ("киорей", r"киоре")], ""),
    ("Tojo", r"\bTojo", "клан", [("тодзё", r"тодзё"), ("тодзе", r"тодзе"), ("тоджо", r"тоджо")], ""),
    ("Koro-nyan", r"Koro-nyan", "персонаж", [("коро-нян", r"коро-нян"), ("коронян", r"коронян")], ""),
    ("Kuro-nyan", r"Kuro-nyan", "персонаж", [("куро-нян", r"куро-нян")], ""),
    ("Mole", r"\bMole\b", "прозвище", [("крот", r"крот")], ""),
    ("Kamurocho", r"\bKamurocho", "место", [("камурочо", r"камурочо"), ("камуро-тё", r"камуро-тё"),
                                            ("камуротё", r"камуротё")], ""),
    ("Kamuro", r"\bKamuro\b", "место", [("камуро", r"камуро(?!-?[тч])")], ""),
    ("Goten", r"\bGoten", "место", [("готэн", r"готэн"), ("готен", r"готен")], ""),
    ("Tenkaichi", r"\bTenkaichi", "место", [("тенкаичи", r"тенкаичи"), ("тенкаити", r"тенкаити"),
                                            ("тенкайчи", r"тенкайчи"), ("тэнкаити", r"тэнкаити"),
                                            ("тэнкаичи", r"тэнкаичи"), ("тэнкайти", r"тэнкайти")], ""),
    ("Shichifuku", r"\bShichifuku", "место", [("ситифуку", r"ситифук"), ("шичифуку", r"шичифук"),
                                              ("сичифуку", r"сичифук")], ""),
    ("Nakamichi", r"\bNakamichi", "место", [("накамичи", r"накамич"), ("накамити", r"накамит")], ""),
    ("Senryo", r"\bSenryo", "место", [("сенрё", r"сенрё"), ("сэнрё", r"сэнрё")], ""),
    ("Taihei", r"\bTaihei", "место", [("тайхэй", r"тайхэ"), ("тайхей", r"тайхе")], ""),
    ("Keihin", r"\bKeihin", "место/компания", [("кейхин", r"кейхин"), ("кэйхин", r"кэйхин")], ""),
    ("Theater Square", r"Theater Square", "место", [("театральная площадь", r"театральн[а-яё]+ площад")], ""),
    ("Yagami Detective Agency", r"Detective Agency", "термин",
     [("детективное агентство", r"детективн[а-яё]+ агентств")], ""),
    ("Genda Law Office", r"Genda Law", "термин", [("юридическая фирма", r"юридическ[а-яё]+ (?:фирм|контор)"),
                                                   ("адвокатская контора", r"адвокатск[а-яё]+ (?:контор|бюро|фирм)")], ""),
    ("yakuza", r"\b[Yy]akuza\b", "термин", [("якудза", r"якудз")], ""),
    ("-sensei", r"-sensei", "обращение", [("-сенсей", r"-сенсе"), ("-сэнсэй", r"-сэнсэ"), ("-сенсэй", r"-сенсэ")], ""),
    ("-chan", r"-chan(?![a-z])", "обращение", [("-тян", r"-тян"), ("-чан", r"-чан")], ""),
    ("-kun", r"-kun(?![a-z])", "обращение", [("-кун", r"-кун")], ""),
    ("AD-9", r"AD-9", "термин", [("ad-9", r"ad-9"), ("ад-9", r"ад-9"), ("аб-9", r"аб-9")],
     "строчная латиница выводится латиницей; «ад-9» — кириллицей"),
    ("ADDC", r"ADDC", "термин", [("addc", r"addc")], "строчная латиница выводится латиницей"),
]


def ru_regex(rx):
    """Variants match at a word start; honorifics ("-сенсей") follow a name directly."""
    return re.compile(rx if rx.startswith("-") else r"(?<![а-яё])" + rx)


def main():
    rows = [r for r in qa.load() if r["status"] == "translated"]
    out_rows = []
    for en, en_rx, kind, variants, note in SPEC:
        erx = re.compile(en_rx)
        sel = [r for r in rows if erx.search(r["en"])]
        counts = []
        for ru, rrx in variants:
            rx = ru_regex(rrx)
            counts.append((ru, sum(1 for r in sel if rx.search(r["ru"]))))
        ranked = sorted(counts, key=lambda x: -x[1])
        pref, pc = ranked[0]
        second = ranked[1][1] if len(ranked) > 1 else 0
        if pc == 0:
            status = "не найдено в переводе"
        elif second == 0:
            status = "единообразно"
        elif second >= 0.3 * pc:
            status = "нужно решение"
        else:
            status = "есть отклонения"
        out_rows.append([en, en_rx, kind, pref, status, len(sel),
                         "; ".join(f"{ru}: {c}" for ru, c in ranked),
                         "|".join(rrx for _, rrx in variants), note])
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["en", "en_regex", "kind", "preferred_ru", "status", "en_lines", "variants_counts", "variant_regexes", "note"])
        w.writerows(out_rows)
    out = open(sys.stdout.fileno(), "w", encoding="utf-8", closefd=False)
    for r in out_rows:
        print(f"{r[0]:24} {r[4]:22} {r[3]:22} {r[6]}", file=out)
    out.flush()


if __name__ == "__main__":
    main()
