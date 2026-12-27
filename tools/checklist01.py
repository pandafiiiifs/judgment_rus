"""Translate game completion tasks while retaining licensed fighter names."""
import collections
import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
import qa

ROOT = os.path.dirname(os.path.dirname(__file__))
SOURCE = os.path.join(ROOT, "catalog", "strings.tsv")
CANDIDATE = os.path.join(ROOT, "build-remaining11", "verify", "candidate", "strings.tsv")
TITLES = os.path.join(ROOT, "edits", "scenario_titles01.tsv")
OUT = os.path.join(ROOT, "edits", "checklist01.tsv")
SKIP_PREFIX = (
    "judge_vf5fs_win_character:", "judge_vf2_select_all_character:",
    "judge_puyo_win_rival:", "judge_mr_all_course_clear:",
    "judge_girl_friend:",
)
COURSE = {
    "King of Kamurocho": "король камуротё",
    "Titan of Tokyo": "титан токио",
    "Ace of Japan": "ас японии",
    "Global Goliath": "мировой гигант",
}
VENUE = {
    "Modern Mahjong": "«современный маджонг»",
    "Lullaby Mahjong": "«колыбельная»",
    "Tachibana Mahjong": "«тачибана»",
}
LEVEL = {"easy": "лёгкий", "medium": "средний", "hard": "сложный"}
SUGOROKU = {
    "Standard": "обычные правила", "Challenge": "правила испытания",
    "Short": "короткий", "Middle": "средний", "Long": "длинный",
}
OVERRIDE = {
    "Home Run Hell Course": "адский курс хоум-ранов",
    "Chaotic Challenge Course": "хаотичный курс испытаний",
}


def load(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def translate(en, known):
    if en in OVERRIDE:
        return OVERRIDE[en]
    m = re.fullmatch(r"(Home Run Course|Challenge Course): (King of Kamurocho|Titan of Tokyo|Ace of Japan|Global Goliath)(?: Lv\. ([1-3]))?", en)
    if m:
        prefix = "курс хоум-ранов" if m[1] == "Home Run Course" else "курс испытаний"
        return f"{prefix}: {COURSE[m[2]]}" + (f" ур. {m[3]}" if m[3] else "")
    m = re.fullmatch(r"Place 1st at (Modern Mahjong|Lullaby Mahjong|Tachibana Mahjong)'s (easy|medium|hard) table", en)
    if m:
        return f"1-е место: {LEVEL[m[2]]} стол {VENUE[m[1]]}"
    m = re.fullmatch(r"Puzzle Shogi (\d+)", en)
    if m:
        return f"задача по сёги {m[1]}"
    m = re.fullmatch(r"(Standard|Challenge) Rule: (Short|Middle|Long) Course", en)
    if m:
        return f"{SUGOROKU[m[1]]}: {SUGOROKU[m[2]]} курс"
    m = re.fullmatch(r"Stage (\d+)", en)
    if m:
        return f"этап {m[1]}"
    if en == "Final Stage":
        return "финальный этап"
    if en == "Bonus Stage":
        return "бонусный этап"
    return known.get(en)


def main():
    known = collections.defaultdict(collections.Counter)
    preferred = {}
    for r in load(CANDIDATE):
        if r["file"] == "en/complete_checklist.bin" or r["status"] != "translated":
            continue
        known[r["en"]][r["ru"]] += 1
        if r["file"] == "en/scene_scenario_explanation.bin" and r["id"].endswith(":title"):
            preferred[r["en"]] = r["ru"]
        if r["file"] == "en/character_friend_list.bin" and r["id"].endswith(":name"):
            preferred[r["en"]] = r["ru"]
    for r in load(TITLES):
        preferred[r["en"]] = qa.unesc(r["proposed_ru"])
    established = {en: preferred.get(en) or c.most_common(1)[0][0] for en, c in known.items()}
    out = []
    missing = []
    for r in load(SOURCE):
        if r["file"] != "en/complete_checklist.bin" or r["id"].startswith(SKIP_PREFIX):
            continue
        new = translate(r["en"], established)
        if not new:
            missing.append((r["id"], r["en"]))
            continue
        out.append({"category": "непереведённое", "file": r["file"],
                    "id": r["id"], "en": r["en"],
                    "current_raw": r["ru_raw"], "proposed_ru": qa.esc(new),
                    "explanation": "пункт списка завершения игры"})
    assert not missing, missing
    assert len(out) == 187, len(out)
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, delimiter="\t", fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(len(out), "completion tasks")


if __name__ == "__main__":
    main()
