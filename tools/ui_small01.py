"""Translate the remaining short batting and help labels."""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qa

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LABELS = {
"en/minigame_batting_center_message.bin": {
"button_info_hitting:text": "удар",
"residue_num_1:text": "осталось мячей: ${residue_num}",
"residue_num_2:text": "осталось мячей: ${residue_num}",
"lock_information:text": "закрыто", "course:text": "курс",
"score_title_challenge:text": "счёт:", "score_title_homerun:text": "счёт:",
"score_unit_homerun:text": "хоум-раны", "course_name_challenge:text": "курс испытаний",
"course_name_homerun:text": "курс хоум-ранов",
"course_name_competition:text": "соревнование по хоум-ранам",
"clear:text": "пройдено", "failed:text": "не пройдено",
"set:text": " этапов", "point:text": " очков", "bat:text": "бита",
"normal_bat:text": "обычная бита", "large_bat:text": "спокойная бита",
"small_bat:text": "бита эксперта", "ratio:text": " раз",
"opened_homerun_competition:text": "вы прошли все курсы эксперта!\nпоговорите с ёсидой, чтобы испытать себя\nв соревновании по хоум-ранам!",
},
"en/minigame_batting_center_type_of_pitch.bin": {
"judge_fastball:name": "фастбол", "judge_twoseam:name": "двухшовный фастбол",
"judge_oneseam:name": "одношовный фастбол", "judge_slider:name": "слайдер",
"judge_cutball:name": "каттер", "judge_curve:name": "кёрвбол",
"judge_fork:name": "форкбол", "judge_splitter:name": "сплиттер",
"judge_changeup:name": "чейнджап", "judge_sinker:name": "синкер",
"judge_sinker:name_left": "скрюбол", "judge_shuuto:name": "шут",
"judge_gyro:name": "гиробол", "judge_Hfastball:name": "фастбол",
"judge_hop:name": "парящий орёл", "judge_Drop:name": "дроп",
"judge_HSlider:name": "жёсткий слайдер", "judge_Hfork:name": "сплиттер",
"judge_PowerSlider:name": "мощный слайдер", "judge_165fastball:name": "фастбол",
"judge_breakingball:name": "наклбол",
},
"en/help_category.bin": {
"battle:name": "бой", "playspot:name": "мини-игры", "skill:name": "навыки",
"survey:name": "расследование", "city:name": "заведения",
"system:name": "система", "base:name": "основы",
"hact:name": "ex-действия", "subevent:name": "побочные дела",
},
"en/pause_crowdfunding_message.bin": {"fund_unit:text": "минимум ${value}"},
}


def main():
    out = []
    seen = set()
    with open(os.path.join(ROOT, "catalog", "strings.tsv"), encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            key = (row["file"], row["id"])
            if key[0] not in LABELS or key[1] not in LABELS[key[0]]:
                continue
            seen.add(key)
            out.append({"category": "непереведённое", "file": key[0], "id": key[1],
                        "en": row["en"], "current_raw": row["ru_raw"],
                        "proposed_ru": qa.esc(LABELS[key[0]][key[1]]),
                        "explanation": "короткая игровая подпись"})
    assert seen == {(file, ident) for file, labels in LABELS.items() for ident in labels}, seen
    with open(os.path.join(ROOT, "edits", "ui_small01.tsv"), "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, delimiter="\t", fieldnames=list(out[0]))
        writer.writeheader()
        writer.writerows(out)
    print(f"{len(out)} short UI edits")


if __name__ == "__main__":
    main()
