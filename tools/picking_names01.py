"""Transcribe the randomly combined Japanese lockpicking client names."""
import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
import qa

ROOT = os.path.dirname(os.path.dirname(__file__))
SOURCE = os.path.join(ROOT, "catalog", "strings.tsv")
OUT = os.path.join(ROOT, "edits", "picking_names01.tsv")
REVIEW = os.path.join(ROOT, "review", "picking_names01.tsv")

SPECIAL = {
    "shi": "ши", "sha": "ша", "shu": "шу", "sho": "шо",
    "chi": "ти", "cha": "тя", "chu": "тю", "cho": "тё",
    "tsu": "цу", "fu": "фу", "ji": "дзи", "ja": "дзя",
    "ju": "дзю", "jo": "дзё",
    "kya": "кя", "kyu": "кю", "kyo": "кё",
    "rya": "ря", "ryu": "рю", "ryo": "рё",
    "nya": "ня", "nyu": "ню", "nyo": "нё",
    "hya": "хя", "hyu": "хю", "hyo": "хё",
    "mya": "мя", "myu": "мю", "myo": "мё",
    "gya": "гя", "gyu": "гю", "gyo": "гё",
    "bya": "бя", "byu": "бю", "byo": "бё",
    "pya": "пя", "pyu": "пю", "pyo": "пё",
}
INITIAL = {"a": "а", "i": "и", "u": "у", "e": "э", "o": "о",
           "y": "й", "w": "в", "k": "к", "g": "г", "s": "с", "z": "дз",
           "t": "т", "d": "д", "n": "н", "h": "х", "b": "б", "p": "п",
           "m": "м", "r": "р", "f": "ф", "j": "дз"}
VOWEL = {"a": "а", "i": "и", "u": "у", "e": "э", "o": "о"}
OVERRIDES = {
    "Youta": "ёта", "Yuki": "юки", "Yoshiki": "ёшики",
    "Reimi": "рэйми", "Reiko": "рэйко", "Keisuke": "кэйсукэ",
    "Taiki": "тайки", "Ai": "ай", "Eisuke": "эйсукэ",
    "Kei": "кэй", "Seiko": "сэйко", "Seishi": "сэйши",
    "Seina": "сэйна", "Aimoto": "аймото", "Kodaira": "кодайра",
    "Yoshiya": "ёшия", "Yoshiaki": "ёшиаки", "Yoshihisa": "ёшихиса",
    "Yuuka": "юка", "Yurie": "юриэ", "Yukihiro": "юкихиро",
    "Kouta": "кота", "Kouki": "коки", "Toma": "тома",
    "Shimojo": "шимодзё", "Toshiya": "тошия", "Shunichiro": "шуничиро",
    "Kaneda": "канэда", "Oyamada": "оямада", "Tomioka": "томиока",
    "Kaede": "каэдэ", "Ryo": "рё", "Naoko": "наоко",
    "Minami": "минами", "Karin": "карин",
}


def transcribe(word):
    if word in OVERRIDES:
        return OVERRIDES[word]
    s = word.lower().replace("ou", "o").replace("uu", "u")
    out = []
    while s:
        if len(s) > 1 and s[0] == s[1] and s[0] not in VOWEL:
            s = s[1:]
            continue
        found = False
        for n in (3, 2):
            if s[:n] in SPECIAL:
                out.append(SPECIAL[s[:n]])
                s = s[n:]
                found = True
                break
        if found:
            continue
        if len(s) > 1 and s[0] == "y" and s[1] in VOWEL:
            out.append({"a": "я", "u": "ю", "o": "ё", "e": "е", "i": "и"}[s[1]])
            s = s[2:]
        elif len(s) > 1 and s[0] in INITIAL and s[1] in VOWEL:
            out.append(INITIAL[s[0]] + VOWEL[s[1]])
            s = s[2:]
        elif s[0] in INITIAL:
            out.append(INITIAL[s[0]])
            s = s[1:]
        else:
            raise ValueError(f"Неожиданная латиница в {word!r}: {s!r}")
    value = "".join(out)
    assert re.fullmatch("[а-яё]+", value), (word, value)
    return value


def main():
    out, pairs = [], []
    with open(SOURCE, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["file"] != "en/minigame_picking_job_picking_job.bin" or not r["id"].startswith(("first_name:", "last_name:")):
                continue
            new = transcribe(r["en"])
            pairs.append({"id": r["id"], "en": r["en"], "ru": new})
            out.append({"category": "случайное имя клиента", "file": r["file"],
                        "id": r["id"], "en": r["en"], "current_raw": r["ru_raw"],
                        "proposed_ru": qa.esc(new),
                        "explanation": "отображаемое имя клиента в заданиях на замки"})
    assert len(out) == 152, len(out)
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, delimiter="\t", fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    with open(REVIEW, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, delimiter="\t", fieldnames=list(pairs[0]))
        w.writeheader()
        w.writerows(pairs)
    print(len(out), "client name labels")


if __name__ == "__main__":
    main()
