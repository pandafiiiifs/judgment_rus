"""Generate the final23 editorial batch and filtered predecessor lists."""

import csv
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "edits"
CATALOG = ROOT / "catalog" / "strings.tsv"

# Replacement strings are deliberately reviewed individually against the English source.
CHANGES = {
    ("en/character_npc_popup_text.bin", "kamuro_night_man_middle_solo_06:text"): ("поем дома карри, и никто меня не остановит!", "убрана калька going to"),
    ("en/pause_message.bin", "friend_g01_01_010:table/#17:#4"): ("ладно. надеюсь, ты заглянешь послушать, как я пою, когда будет время.", "естественная формулировка приглашения"),
    ("en/pause_message.bin", "friend_g04_03_080:table/#33:#4"): ("у нанами был ужасный парень — настоящий мерзавец — и он ей изменил.", "убрана калька I'm talking"),
    ("en/talk_select_select.bin", "M05_02100_select_01:option2"): ("нет, продолжу поиски.", "короткий вариант пункта выбора"),
    ("en/sound_auth.bin", "speech_list_judge_main_c06:table/#248:#4"): ("а им, как ты знаешь, управляет\nсамо министерство здравоохранения.", "исправлена грамматика none other than"),
    ("en/sound_auth.bin", "speech_list_judge_main_c06:table/#248:#6"): ("а им управляет само\nминистерство здравоохранения.", "исправлена грамматика none other than"),
    ("en/talk.bin", "judge_side_a11:0014"): ("то есть у него и раньше бывали дни без клиентов, когда он уходил играть в пачинко или смотреть кино.", "slow days ошибочно названы медленными днями"),
    ("en/talk.bin", "judge_friend_a39:0031"): ("и с кем, по-твоему, ты разговариваешь, столичный задавака? мной не покомандуешь!", "Mr. Bigshot Tokyo Boy не буквальное имя"),
    ("en/talk.bin", "judge_side_a39:0045"): ("извините, извините, опаздываю на встречу! но всё равно огромное спасибо!", "late for a meeting передано в неверном времени"),
    ("en/talk.bin", "judge_side_a16:0138"): ("ягами-сан... если встанешь у меня на пути, я без колебаний тебя смету!", "go through you означает угрозу, а не буквальное движение сквозь человека"),
    ("en/talk.bin", "judge_side_a34:0174"): ("но если встанешь у меня на пути, я тебя смету. и тебе будет больно.", "go through you означает угрозу"),
    ("en/talk.bin", "judge_side_a49:0079"): ("ладно. кстати, я бы сейчас и сама не отказалась от сладкого.", "anyway не требует оборота в любом случае"),
    ("en/talk.bin", "judge_side_a29:0102"): ("боюсь, в суде ложь вам не поможет, мэм.", "исправлена калька don't hold much weight"),
    ("en/talk.bin", "judge_friend_tamariba:0410"): ("полагаю, это было бы проблемой, особенно если от этого зависит твой заработок.", "livelihood означает заработок, не жизнь"),
    ("en/character_friend_list.bin", "#25:description"): ("его прозвали мистер «попробуй ударь меня»: благодаря молниеносным движениям по нему трудно попасть.", "единое прозвище персонажа"),
    ("en/talk.bin", "judge_side_a32:0284"): ("меня называют мистер «попробуй ударь меня», но кто сказал, что я сам не могу бить людей?", "единое прозвище персонажа"),
    ("en/talk.bin", "judge_side_a32:0327"): ("помнишь, с кем говоришь? я мистер «попробуй ударь меня»!", "единое прозвище персонажа"),
    ("en/talk.bin", "judge_friend_a30:0004"): ("что, не знаешь? тогда позволь представиться. меня зовут танаго, но ты можешь звать меня... мистер «попробуй ударь меня»!", "единое прозвище персонажа"),
    ("en/talk.bin", "judge_friend_a30:0106"): ("ещё как. до меня мистером «попробуй ударь меня» был он. мне нравился его взгляд на жизнь...", "единое прозвище и устранение кальки took up his mantle"),
    ("en/talk.bin", "judge_friend_a30:0165"): ("ха, пусть попробуют, но меня не зря называют мистер «попробуй ударь меня»! посмотрим, на что они способны!", "единое прозвище персонажа"),
    ("en/talk.bin", "judge_friend_a49:0129"): ("да ладно тебе, чувак. я же мистер «попробуй ударь меня», помнишь? мне нужно поддерживать репутацию!", "единое прозвище персонажа"),
    ("en/talk.bin", "judge_friend_a49:0132"): ("ладно! пышная ты или худая, с большой грудью или с маленькой, мистер «попробуй ударь меня» уважает твоё тело... и это факт!", "единое прозвище персонажа"),
}

FILTERED = {
    "story01r": "story01r_final23",
    "friends01": "friends01_final23",
    "global01_fixes_final": "global01_fixes_final23",
}


def read_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file, delimiter="\t")
        return reader.fieldnames, list(reader)


def write_rows(path, fields, rows):
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fields, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    _, source = read_rows(CATALOG)
    matched = {}
    for row in source:
        key = row["file"], row["id"]
        if key in CHANGES:
            if key in matched:
                raise ValueError(f"Repeated catalog ID: {key}")
            matched[key] = row
    if matched.keys() != CHANGES.keys():
        raise ValueError(f"Missing catalog IDs: {CHANGES.keys() - matched.keys()}")

    fields = ["category", "file", "id", "en", "current_raw", "proposed_ru", "explanation"]
    batch = []
    for key, (translation, reason) in CHANGES.items():
        row = matched[key]
        batch.append(dict(zip(fields, ["финальная вычитка", *key, row["en"], row["ru_raw"], translation, reason])))
    write_rows(OUT / "final23.tsv", fields, batch)

    removed = set()
    for old, new in FILTERED.items():
        old_fields, rows = read_rows(OUT / f"{old}.tsv")
        keep = []
        for row in rows:
            key = row.get("file") or "en/talk.bin", row["id"]
            if key in CHANGES:
                removed.add(key)
            else:
                keep.append(row)
        write_rows(OUT / f"{new}.tsv", old_fields, keep)
        print(f"{old}: {len(rows)} -> {len(keep)}")
    print(f"Wrote {len(batch)} changes, removed {len(removed)} superseded edits")


if __name__ == "__main__":
    main()
