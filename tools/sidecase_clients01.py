"""Translate client labels on the side case board."""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import qa

ROOT = os.path.dirname(os.path.dirname(__file__))
SOURCE = os.path.join(ROOT, "catalog", "strings.tsv")
OUT = os.path.join(ROOT, "edits", "sidecase_clients01.tsv")
NAMES = {
    "Noriko Taguchi": "норико тагучи",
    "Misaki Hayama": "мисаки хаяма",
    "Yosuke Saotome": "ёсукэ саотомэ",
    "Takeshi Akagawa": "такэши акагава",
    "Fumie Taniyama": "фумиэ танияма",
    "Rei Miyamoto": "рэй миямото",
    "Kawada": "кавада",
    "Hajime Obayashi": "хадзимэ обаяси",
    "Megumi Hashimoto": "мэгуми хасимото",
    "Shoji Ohata": "сёдзи охата",
    "Hiranuma": "хиранума",
    "Fuyuhiko Tanaka": "фуюхико танака",
    "Mamoru Shimazu": "мамору симадзу",
    "Anonymous": "аноним",
    "Owner of Koi Bride": "владелец koi bride",
    "Wang": "ван",
    "Shizue Kuwayama": "сидзуэ куваяма",
}


def main():
    out = []
    with open(SOURCE, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["file"] != "en/side_case_side_case_request.bin" or not r["id"].endswith(":client") or r["en"] not in NAMES:
                continue
            out.append({"category": "имя клиента", "file": r["file"],
                        "id": r["id"], "en": r["en"], "current_raw": r["ru_raw"],
                        "proposed_ru": qa.esc(NAMES[r["en"]]),
                        "explanation": "подпись клиента на доске побочных дел"})
    assert len(out) == 24, len(out)
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, delimiter="\t", fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(len(out), "side case client labels")


if __name__ == "__main__":
    main()
