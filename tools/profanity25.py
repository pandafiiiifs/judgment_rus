"""Create a reviewed profanity batch from build-remaining24 and filtered edit lists."""

import csv
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EDITS = ROOT / "edits"
REVIEW = ROOT / "review" / "profanity"
SOURCE = ROOT / "catalog" / "strings.tsv"
CANDIDATE = ROOT / "build-remaining24" / "verify" / "candidate" / "strings.tsv"
RULES = REVIEW / "rule_candidates.tsv"
OLD_REPORT = ROOT / "build-remaining24" / "build_report.json"

a = lambda ident: ("en/auth.bin", ident)
s = lambda ident: ("en/sound_auth.bin", ident)
t = lambda ident: ("en/talk.bin", ident)

# Every rule suggestion was compared with its complete English/Russian pair.
REJECT_RULES = {11, 20, 43, 44}

# Overrides and additional lines whose intensity cannot be recovered by a word rule.
MANUAL = {
    a("a01_010:cinema_telop/#12:#4"): "весь день одна и та же хуйня.",
    a("a01_020:cinema_telop/#19:#5"): "пошёл нахуй отсюда!",
    a("a01_020:cinema_telop/#21:#5"): "какого хуя тебе надо!?",
    a("a01_030:cinema_telop/#14:#4"): "ты кем себя, блядь, возомнил!? а!?",
    a("a01_030:cinema_telop/#24:#4"): "ты видел!? он мне, блядь,\nнос сломал!",
    a("a01_030:cinema_telop/#24:#5"): "я серьёзно. ты мне, блядь,\nнос сломал.",
    a("a01_100:cinema_telop/#11:#4"): "не лезь, блядь, в это дело!",
    a("a02_020:cinema_telop/#23:#5"): "так что не неси мне эту\nхуйню!",
    a("a02_030:cinema_telop/#2:#5"): "это полный пиздец.",
    a("a02_030:cinema_telop/#20:#5"): "какого хуя ты творишь, тупица!?",
    a("a02_035:cinema_telop/#7:#4"): "соберись, блядь, кэнго!",
    a("a02_035:cinema_telop/#7:#5"): "соберись, блядь, кэнго!",
    a("a03_015:cinema_telop/#2:#4"): "открывай ёбаный сейф.",
    a("a03_020:cinema_telop/#32:#5"): "тебе пиздец!",
    a("a03_020:cinema_telop/#36:#4"): "заебись!",
    a("a04_020:cinema_telop/#31:#5"): "жми, блядь, на курок!",
    a("a06_020:cinema_telop/#26:#5"): "давайте, разъебите их, парни!",
    a("a08_030:cinema_telop/#13:#4"): "я сегодня, блядь, в ударе!",
    a("a08_030:cinema_telop/#17:#4"): "смотри, блядь, под ноги!",
    a("a09_050:cinema_telop/#9:#4"): "ты ведь всё равно, блядь, пырнул её\nв живот, мелкий засранец!",
    a("a10_020:cinema_telop/#26:#4"): "ты совсем охуел!?",
    a("a11_005:cinema_telop/#20:#4"): "хватит, блядь, ломать комедию, мудак!",
    a("a11_010:cinema_telop/#32:#5"): "отлично! разъебите их!",
    a("a11_020:cinema_telop/#4:#4"): "о, блядь...",
    a("a13_080:cinema_telop/#26:#4"): "пиздец, да?\nон ни в чём не виноват.",
    a("a13_082:cinema_telop/#26:#4"): "пиздец, да?\nон ни в чём не виноват.",
    a("a13_150:cinema_telop/#6:#4"): "у меня нет времени на эту\nхуйню!",
    s("speech_list_judge_main_c01:table/#122:#4"): "не лезь, блядь, в чужие дела!\nты вообще кто такой!?",
    s("speech_list_judge_main_c01:table/#122:#6"): "не лезь, блядь, в чужие дела!\nты вообще кто такой!?",
    s("speech_list_judge_main_c01:table/#324:#4"): "пиздёж! ты же и серийного убийцу\nотмазал, да!?",
    s("speech_list_judge_main_c01:table/#324:#6"): "это пиздёж! ты из кожи вон лез,\nчтобы освободить серийного убийцу!",
    s("speech_list_judge_main_c01:table/#1502:#4"): "но синяк, блядь, остался здоровенный!\nи пломбу мне выбил.",
    s("speech_list_judge_main_c01:table/#1502:#6"): "но синяк, блядь, остался здоровенный!\nпломбу мне выбил.",
    s("speech_list_judge_main_c01:table/#1606:#4"): "тебе пиздец... придурок!",
    s("speech_list_judge_main_c02:table/#171:#6"): "смелости тебе не занимать.\nмы тебя разъебём!",
    s("speech_list_judge_main_c03:table/#0:#4"): "не показывайся, пока не найдёшь его!\nхоть весь ёбаный город обыщи!",
    s("speech_list_judge_main_c03:table/#0:#6"): "не показывайся, пока не найдёшь така!\nхоть весь ёбаный город обыщи!",
    s("speech_list_judge_main_c03:table/#73:#6"): "да отъебись уже!",
    s("speech_list_judge_main_c03:table/#91:#4"): "кого это, блядь, волнует?\nтак живут якудза.",
    s("speech_list_judge_main_c03:table/#91:#6"): "кого это, блядь, волнует?\nя теперь якудза.",
    s("speech_list_judge_main_c03:table/#332:#4"): "никогда его не видел. а теперь\nотъебись.",
    s("speech_list_judge_main_c03:table/#332:#6"): "никогда его не видел.\nа теперь отъебись.",
    s("speech_list_judge_main_c05:table/#214:#4"): "лучше бы ты, блядь, забыл обо мне.\nзачем твоя банда встречается здесь?",
    s("speech_list_judge_main_c05:table/#214:#6"): "забудь ты уже, блядь, обо мне.\nпочему вы встречаетесь именно здесь?",
    s("speech_list_judge_main_c06:table/#501:#6"): "заткнись нахуй! ладно.\nхотите драться — давайте!",
    s("speech_list_judge_main_c07:table/#842:#4"): "а вот и ты, всезнающий мудак!",
    s("speech_list_judge_main_c07:table/#842:#6"): "а вот и ты, всезнающий мудак!",
    s("speech_list_judge_main_c08:table/#109:#6"): "я же сказал, босса тут, блядь,\nнет!",
    s("speech_list_judge_main_c08:table/#330:#4"): "слушай, старый уёбок. знака не видел?\nсмотреть можно, трогать нельзя!",
    s("speech_list_judge_main_c08:table/#330:#6"): "слушай, старый уёбок. знака не видел?\nруки прочь от товара!",
    s("speech_list_judge_main_c08:table/#344:#4"): "а? да что ты, блядь, знаешь!?",
    s("speech_list_judge_main_c08:table/#344:#6"): "а? да что ты, блядь, знаешь!?",
    s("speech_list_judge_main_c08:table/#483:#4"): "ебать! ну и задница у неё!",
    s("speech_list_judge_main_c08:table/#483:#6"): "ебать, ну и задница!\nты только посмотри!",
    s("speech_list_judge_main_c08:table/#541:#4"): "блядь! я же почти всё\nотыграл!",
    s("speech_list_judge_main_c08:table/#541:#6"): "блядь! я же почти всё\nотыграл!",
    s("speech_list_judge_main_c09:table/#364:#6"): "хватит, сугиура!\nзакрой, блядь, рот!",
    s("speech_list_judge_main_c10:table/#67:#4"): "хигаси... ах ты, блядь...",
    s("speech_list_judge_main_c10:table/#67:#6"): "хигаси... ах ты, блядь...",
    s("speech_list_judge_main_c10:table/#155:#4"): "ты что, не слышал нас на прошлой неделе?\nмне нужен ответ сегодня, блядь!",
    s("speech_list_judge_main_c10:table/#155:#6"): "мы тебе ещё на прошлой неделе сказали!\nмне нужен ответ сегодня, блядь!",
    s("speech_list_judge_main_c10:table/#170:#4"): "не твоё, блядь, дело!",
    s("speech_list_judge_main_c10:table/#170:#6"): "не твоё, блядь, дело!",
    s("speech_list_judge_main_c11:table/#35:#6"): "чёрта с два. ты пиздишь.\nтри года назад? это точно были не мы.",
    s("speech_list_judge_main_c11:table/#303:#4"): "ну наконец-то, блядь.",
    s("speech_list_judge_main_c11:table/#303:#6"): "ну наконец-то, блядь.",
    s("speech_list_judge_main_c12:table/#608:#4"): "да ну нахуй!",
    s("speech_list_judge_main_c12:table/#732:#4"): "не проеби это, мужик.",
    s("speech_list_judge_main_c12:table/#732:#6"): "не проеби это, мужик.",
    s("speech_list_judge_main_c13:table/#69:#4"): "какой смысл в такой борьбе, а!?\nэто же пиздец!",
    s("speech_list_judge_main_c13:table/#69:#6"): "и что теперь!? нам их не одолеть!\nэто же пиздец!",
    s("speech_list_judge_main_c13:table/#247:#4"): "и всё ради того, чтобы этот ёбаный препарат\nпобыстрее пустили в производство!?",
    s("speech_list_judge_main_c13:table/#247:#6"): "и всё ради этого\nодного ёбаного препарата!",
    s("speech_list_judge_main_c13:table/#506:#4"): "что ты, блядь, сказал!?",
    s("speech_list_judge_main_c13:table/#506:#6"): "что ты, блядь, сказал!?",
    s("speech_list_judge_tailing:table/#12:#4"): "ты кто, блядь, такой?",
    t("judge_friend_a07:0168"): "если я соглашусь, ты закончишь со всей своей ниндзя-анимешной хуйнёй?",
    t("judge_side_a05:0018"): "(ух, что за хуйня!?)",
    t("judge_side_a07:0071"): "эти мудаки палец о палец не ударят, пока не случится что-то серьёзное!",
    t("judge_side_a07:0103"): "заткнись, мудак, или я сейчас всё взорву!",
    t("judge_side_a19:0057"): "блядь!",
    t("judge_side_a40:0071"): "думаешь, я позволю вам устроить обыск из-за такой хуйни!?",
    t("judge_friend_a15:0102"): "ты издеваешься? охуеть... что за хуёвое обслуживание!?",
    t("judge_side_a47:0082"): "т-ты, блядь, издеваешься над нами!",
    t("judge_side_a47:0094"): "да, чувак, эта штука была пиздец уродливая. тигры и всё такое... полная безвкусица.",
    t("judge_side_a48:0235"): "ты что, блядь, издеваешься!? я тебя убью!",
    t("judge_friend_a18:0068"): "а мне нужно, чтобы ты отъебался от меня!",
    t("judge_btl:0028"): "готовься жрать асфальт, уёбок!",
    t("judge_side_a28:0178"): "блядь! всё п-п-пошло по пизде! *ик*",
    t("judge_side_a28:0189"): "ёбаный алкаш! вырубите его, парни!",
    t("judge_side_a32:0016"): "мы завалим его и разделим приз! разъебите его, парни!",
    t("judge_friend_g04:1141"): "простить тебя? да пошёл ты нахуй!",
    t("judge_friend_a49:0141"): "...ты, долбоёб. думаешь, можно постоянно говорить «сиськи» и не звучать как полный идиот!?",
    t("judge_smoker_talk03:0048"): "ты прав. но, блядь, я же заплатил за это кучу денег...",
}


def read_tsv(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file, delimiter="\t")
        return reader.fieldnames, list(reader)


def write_tsv(path, fields, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    _, rule_rows = read_tsv(RULES)
    selected = {}
    for index, row in enumerate(rule_rows):
        if index not in REJECT_RULES:
            selected[(row["file"], row["id"])] = (row["proposed_ru"], row["rules"])
    for key, value in MANUAL.items():
        selected[key] = (value, "проверено по исходной реплике")

    _, candidate_rows = read_tsv(CANDIDATE)
    candidate = {(r["file"], r["id"]): r for r in candidate_rows if (r["file"], r["id"]) in selected}
    _, source_rows = read_tsv(SOURCE)
    source = {(r["file"], r["id"]): r for r in source_rows if (r["file"], r["id"]) in selected}
    if selected.keys() != candidate.keys() or selected.keys() != source.keys():
        raise ValueError("Selected rows do not match source and candidate catalogs")

    fields = ["category", "file", "id", "en", "current_raw", "proposed_ru", "explanation"]
    batch = []
    review = []
    for key, (proposed, explanation) in selected.items():
        current = candidate[key]
        if proposed == current["ru"]:
            continue
        original = source[key]
        batch.append(dict(zip(fields, ["естественный мат", *key, original["en"], original["ru_raw"], proposed, explanation])))
        review.append({"file": key[0], "id": key[1], "en": current["en"], "previous_ru": current["ru"], "proposed_ru": proposed, "explanation": explanation})
    write_tsv(EDITS / "profanity25.tsv", fields, batch)
    write_tsv(REVIEW / "selected25.tsv", ["file", "id", "en", "previous_ru", "proposed_ru", "explanation"], review)

    affected = {(r["file"], r["id"]) for r in batch}
    old_paths = json.loads(OLD_REPORT.read_text(encoding="utf-8"))["edit_lists"]
    new_paths = []
    replacements = {}
    for old in old_paths:
        old_path = ROOT / old
        old_fields, old_rows = read_tsv(old_path)
        keep = [r for r in old_rows if (r.get("file") or "en/talk.bin", r["id"]) not in affected]
        if len(keep) == len(old_rows):
            new_paths.append(old)
        elif keep:
            replacement = EDITS / "profanity25_base" / old_path.name
            write_tsv(replacement, old_fields, keep)
            new_paths.append(replacement.relative_to(ROOT).as_posix())
            replacements[old] = len(old_rows) - len(keep)
        else:
            replacements[old] = len(old_rows)
    new_paths.append("edits/profanity25.tsv")
    manifest = {"edit_lists": new_paths, "superseded": replacements, "new_rows": len(batch)}
    (REVIEW / "build_manifest25.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Prepared {len(batch)} edits; superseded {sum(replacements.values())} earlier edits in {len(replacements)} lists")


if __name__ == "__main__":
    main()
