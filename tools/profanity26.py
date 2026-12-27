"""Final context review after the first profanity build."""

import csv
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EDIT_DIR = ROOT / "edits"
REVIEW = ROOT / "review" / "profanity"

a = lambda x: ("en/auth.bin", x)
s = lambda x: ("en/sound_auth.bin", x)
t = lambda x: ("en/talk.bin", x)
n = lambda x: ("en/character_npc_popup_text.bin", x)

CHANGES = {
    a("a03_015:cinema_telop/#1:#5"): "кто это, блядь...?",
    a("a03_020:cinema_telop/#19:#4"): "может, тебя бы не вышвырнули\nиз этой ёбаной семьи.",
    a("a08_030:cinema_telop/#18:#4"): "ты что, охуел?\nпошёл нахуй отсюда!",
    a("a12_070:cinema_telop/#5:#4"): "хуй вам. я вас остановлю.",
    a("a12_070:cinema_telop/#5:#5"): "хуйня. я вас остановлю.",
    s("speech_list_judge_main_c01:table/#1161:#6"): "тупица!\nты о чём, блядь, думал!?",
    s("speech_list_judge_main_c03:table/#83:#4"): "ягами!\nты следил за мной, мудак!?",
    s("speech_list_judge_main_c04:table/#187:#4"): "да пошёл ты нахуй! твои игры в детектива\nуже натворили достаточно бед!",
    s("speech_list_judge_main_c04:table/#187:#6"): "отъебись уже!\nтвои игры в детектива никому не помогают!",
    t("judge_side_a15:0191"): "ещё бы, блядь. сколько ей лет?",
    t("judge_side_a19:0026"): "да пошло оно нахуй. в следующий раз смотри, куда идёшь, тупица!",
    t("judge_friend_a23:0051"): "...ну, мне пиздец.",
    t("judge_side_a48:0099"): "успокойся, блядь. нам тут копы не нужны.",
    t("judge_friend_a12:0214"): "...ты что, блядь, издеваешься? а!? почему в «кафе альпы» не могут хотя бы налить правильный кофе!?",
    t("judge_side_a32:0538"): "ты чё, блядь, издеваешься?",
    t("judge_friend_a51:0151"): "думаешь, ты меня раскусил, а... а что, если я скажу «да ну нахуй» и не верну деньги?",
    t("judge_side_a29:0280"): "да пошло всё нахуй! я не собираюсь тут стоять и слушать твои лекции!",
    n("kamuro_daytime_woman_young_solo_03:text"): "назойливый мудак... надо просто сказать ему «нет».",
    n("gesuido_man_11:text"): "пять лет назад я махнул на жизнь рукой и сказал: «да пошло всё нахуй».",
}


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file, delimiter="\t")
        return reader.fieldnames, list(reader)


def write(path, fields, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    _, source_rows = read(ROOT / "catalog" / "strings.tsv")
    source = {(r["file"], r["id"]): r for r in source_rows if (r["file"], r["id"]) in CHANGES}
    _, candidate_rows = read(ROOT / "build-profanity25" / "verify" / "candidate" / "strings.tsv")
    candidate = {(r["file"], r["id"]): r for r in candidate_rows if (r["file"], r["id"]) in CHANGES}
    if source.keys() != CHANGES.keys() or candidate.keys() != CHANGES.keys():
        raise ValueError("Missing text ID")
    fields = ["category", "file", "id", "en", "current_raw", "proposed_ru", "explanation"]
    batch = []
    review = []
    for key, proposed in CHANGES.items():
        if proposed == candidate[key]["ru"]:
            raise ValueError(f"No change: {key}")
        base, old = source[key], candidate[key]
        batch.append(dict(zip(fields, ["естественный мат", *key, base["en"], base["ru_raw"], proposed, "сверено с контекстом сцены"])))
        review.append({"file": key[0], "id": key[1], "en": old["en"], "previous_ru": old["ru"], "proposed_ru": proposed})
    write(EDIT_DIR / "profanity26.tsv", fields, batch)
    write(REVIEW / "selected26.tsv", ["file", "id", "en", "previous_ru", "proposed_ru"], review)

    report = json.loads((ROOT / "build-profanity25" / "build_report.json").read_text(encoding="utf-8"))
    old_paths = report["edit_lists"]
    new_paths = []
    superseded = {}
    for old_path in old_paths:
        fields, rows = read(ROOT / old_path)
        keep = [r for r in rows if (r.get("file") or "en/talk.bin", r["id"]) not in CHANGES]
        if len(keep) == len(rows):
            new_paths.append(old_path)
        elif keep:
            new_path = EDIT_DIR / "profanity26_base" / Path(old_path).name
            write(new_path, fields, keep)
            new_paths.append(new_path.relative_to(ROOT).as_posix())
            superseded[old_path] = len(rows) - len(keep)
        else:
            superseded[old_path] = len(rows)
    new_paths.append("edits/profanity26.tsv")
    manifest = {"edit_lists": new_paths, "new_rows": len(batch), "superseded": superseded}
    (REVIEW / "build_manifest26.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Prepared {len(batch)} edits; superseded {sum(superseded.values())} older edits")


if __name__ == "__main__":
    main()
