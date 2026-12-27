"""Translate target labels shown during chases and tailing missions."""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import qa

ROOT = os.path.dirname(os.path.dirname(__file__))
SOURCE = os.path.join(ROOT, "catalog", "strings.tsv")
OUT = os.path.join(ROOT, "edits", "target_names01.tsv")
TARGET = {
    "Sega Taro": "сега таро", "Quickfoot Kobayashi": "быстроногий кобаяси",
    "Horseplayer Detective": "детектив-ставочник",
    "Hashimoto the Hustler": "ловкач хасимото", "Hat": "шляпа",
    "Wig": "парик", "Mysterious Person": "загадочный человек",
    "Masked Man": "человек в маске", "Child": "ребёнок",
    "Hat?": "шляпа?", "Higashi": "хигаши",
    "Matsugane Family Member": "член семьи мацуганэ",
    "Dine-and-Dasher": "сбежавший без оплаты", "Shun": "сюн",
    "Ass Catchem": "ловец задниц", "Ghost?": "призрак?",
    "G.I.": "гигант", "Wakahara": "вакахара",
    "Suspicious Detective": "подозрительный детектив",
    "Toru Higashi": "тору хигаши", "Ishimatsu": "ишимацу",
    "Noriko's Husband": "муж норико", "Takefumi Hashimoto": "такэфуми хасимото",
    "Meguro": "мегуро", "Deguchi": "дегучи",
    "Large Yakuza": "здоровяк-якудза", "Homewrecker": "разлучница",
    "Aoi": "аои", "Saito": "сайто", "Hiyama": "хияма",
    "Mari": "мари", "Suspicious Tiny Man": "подозрительный коротышка",
    "Maki": "маки", "Asuka Hachitani": "асука хачитани",
    "Suspicious Man": "подозрительный мужчина", "Yukko": "юкко",
}


def main():
    out = []
    with open(SOURCE, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["file"] not in ("en/minigame_chase_mission.bin", "en/minigame_stalking_mission.bin"):
                continue
            new = TARGET[r["en"]]
            out.append({"category": "имя цели", "file": r["file"],
                        "id": r["id"], "en": r["en"],
                        "current_raw": r["ru_raw"], "proposed_ru": qa.esc(new),
                        "explanation": "подпись цели во время погони или слежки"})
    assert len(out) == 52, len(out)
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, delimiter="\t", fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(len(out), "chase and tailing labels")


if __name__ == "__main__":
    main()
