"""Final report for the story subtitle pass (en/sound_auth.bin).

  python -I tools/story_report.py

Reads review/story/log.tsv and review/story/proposals.tsv (run `story_pass.py export` first),
applies the proposals to the current text and checks the result:
  * remaining warnings per cell -> review/story/warnings.tsv
  * disputed names/terms (glossary status "нужно решение" + ADDC/AD-9 spellings) per scene
    -> review/story/disputed.tsv
  * summary -> review/story/story01_report.md
Nothing outside review/story is written.
"""
import collections
import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_markup  # noqa: E402
import qa  # noqa: E402
import story_pass as sp  # noqa: E402

D = sp.D
LONG_ABS, LONG_REL = 50, 10      # a line is "long" if > 50 chars and > longest English line + 10
csv.field_size_limit(1 << 30)

ADDC_VARIANTS = ["addc", "цпрл", "цзл", "ддц", "црпл", "црму", "цисс", "ациз", "цимп", "циал", "циоз",
                 "ацдз", "аирц", "ацри", "циан", "црлд", "центр разработки лекарств", "центр по разработке лекарств"]
AD9_VARIANTS = ["ad-9", "ад-9", "аб-9", "ал-9"]
EXTRA_TERMS = {
    "Champion District": ["район чемпиона", "района чемпиона", "районе чемпиона", "район чемпион", "района чемпион",
                          "квартал чемпионов", "квартале чемпионов", "районе чемпионов", "район чемпионов"],
    "Millennium Tower": ["миллениум тауэр", "башн"],
    "Tak (обращение)": ["так,", ", так", "так?", "так!", "так."],
}


def read_tsv(p):
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def warnings_for(ru, en):
    w = []
    pr, pe = qa.plain(ru), qa.plain(en)
    if any(re.search("[a-z]", x) and re.search("[а-яё]", x) for x in re.findall(r"[a-zа-яё]+", pr.lower())):
        w.append("латиница внутри русского слова")
    if sp.ARTIFACT.search(ru):
        w.append("знак препинания после переноса строки")
    if sp.SPACE_NL.search(ru) and not sp.SPACE_NL.search(en):
        w.append("пробел у переноса строки")
    if (ru.endswith("\n") and not en.endswith("\n")) or (ru.startswith("\n") and not en.startswith("\n")):
        w.append("лишний перенос в начале/конце")
    if " - " in ru and " - " not in en:
        w.append("дефис вместо тире")
    if "  " in ru and "  " not in en:
        w.append("двойной пробел")
    if "\n\n" in ru and "\n\n" not in en:
        w.append("двойной перенос строки")
    tp = check_markup.parse_tags(qa.norm_tags(ru))[1]
    if tp and len(tp) > len(check_markup.parse_tags(qa.norm_tags(en))[1]):
        w.append("ошибка тегов: " + "; ".join(tp))
    en_max = max((len(x) for x in pe.split("\n")), default=0)
    longest = max((len(x) for x in pr.split("\n")), default=0)
    if longest > LONG_ABS and longest > en_max + LONG_REL:
        w.append(f"длинная строка: {longest} знаков (в оригинале до {en_max})")
    if ru.count("\n") > en.count("\n") + 1:
        w.append("больше переносов, чем в оригинале")
    if any(rx.search(pr) for rx, _ in qa.CALQUES):
        w.append("калька из списка qa")
    return w


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    cs = {c["id"]: c for c in sp.cells()}
    log = read_tsv(os.path.join(D, "log.tsv"))
    props = {r["id"]: r for r in read_tsv(os.path.join(D, "proposals.tsv"))}
    final = {}
    for i, c in cs.items():
        final[i] = qa.unesc(props[i]["proposed_ru"]) if i in props else c["ru"]

    dec = collections.Counter(r["decision"] for r in log)
    cats = collections.Counter(props[i]["category"] for i in props)
    real = sum(1 for i in props if final[i] != cs[i]["ru"])

    wrows, wcount, wcells_scene = [], collections.Counter(), collections.Counter()
    for i, c in cs.items():
        if c["status"] != "translated" and not final[i].strip():
            continue
        for w in warnings_for(final[i], c["en"]):
            key = w.split(":")[0]
            wcount[key] += 1
            wcells_scene[(c["scene"], key)] += 1
            wrows.append([i, key, w, qa.esc(c["en"]), qa.esc(final[i])])
    sp.write_tsv(os.path.join(D, "warnings.tsv"), ["id", "kind", "detail", "en", "final_ru"], wrows)

    # disputed spellings in the final text, per scene
    gl = [g for g in read_tsv(os.path.join(sp.PROJECT, "review", "glossary.tsv")) if g["status"] == "нужно решение"]
    disputed = collections.defaultdict(collections.Counter)   # term -> variant@scene -> count
    for i, c in cs.items():
        t = final[i].lower()
        for g in gl:
            for rx in (g["variant_regexes"] or "").split("|"):
                if rx and re.search(rx, t):
                    disputed[g["en"]][(rx, c["scene"])] += 1
        for v in ADDC_VARIANTS:
            if v in t:
                disputed["ADDC"][(v, c["scene"])] += 1
        for v in AD9_VARIANTS:
            if v in t:
                disputed["AD-9"][(v, c["scene"])] += 1
        for term, vs in EXTRA_TERMS.items():
            for v in vs:
                if v in t and (term != "Tak (обращение)" or "Tak" in c["en"]):
                    disputed[term][(v, c["scene"])] += 1
    drows = []
    summary_terms = []
    for term, cnt in disputed.items():
        variants = collections.Counter()
        scenes = collections.defaultdict(set)
        for (v, scene), n in cnt.items():
            variants[v] += n
            scenes[v].add(scene.replace("speech_list_judge_", ""))
            drows.append([term, v, scene, n])
        if len(variants) > 1 or term in EXTRA_TERMS:
            summary_terms.append((term, variants, scenes))
    sp.write_tsv(os.path.join(D, "disputed.tsv"), ["term", "variant", "scene", "cells"], sorted(drows))

    total = len(cs)
    reviewed = sum(n for k, n in dec.items() if k != "не проверено")
    L = []
    L.append("# Вычитка сюжетных субтитров — en/sound_auth.bin (story01)\n")
    L.append(f"- ячеек в каталоге: **{total}**; проверено: **{reviewed}**; не проверено: {dec.get('не проверено', 0)}")
    L.append(f"- решения: оставить — {dec.get('оставить', 0)}, исправить — {dec.get('исправить', 0)}, "
             f"оставить (исправлено ранее, build-global01) — {dec.get('оставить (исправлено ранее)', 0)}")
    L.append(f"- реально изменено ячеек: **{real}**\n")
    L.append("## Исправления по категориям\n")
    L.append("| категория | ячеек |\n|---|---|")
    for k, n in cats.most_common():
        L.append(f"| {k} | {n} |")
    L.append("\n## Оставшиеся предупреждения (после правок)\n")
    L.append("| вид | ячеек |\n|---|---|")
    for k, n in wcount.most_common():
        L.append(f"| {k} | {n} |")
    L.append(f"\nВсего предупреждений: {sum(wcount.values())} (подробно — review/story/warnings.tsv).\n")
    L.append("## Спорные имена и термины (нужно ручное решение)\n")
    for term, variants, scenes in sorted(summary_terms, key=lambda x: -sum(x[1].values())):
        vs = "; ".join(f"«{v}» {n}" for v, n in variants.most_common())
        L.append(f"- **{term}**: {vs}")
        for v, _ in variants.most_common():
            sc = sorted(scenes[v])
            L.append(f"  - «{v}»: " + ", ".join(sc[:12]) + (" …" if len(sc) > 12 else ""))
    L.append("\nПо сценам — review/story/disputed.tsv.")
    with open(os.path.join(D, "story01_report.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L[:12]))
    print("warnings:", dict(wcount))


if __name__ == "__main__":
    main()
