"""Quality checks over catalog/strings.tsv (output of tools/catalog.py).

Writes (review/):
  qa_tables.tsv   per-table counts of strings and problems
  qa_issues.tsv   every flagged string with category, detail and +-2 neighbours as context
  qa_names.tsv    spelling variants of recurring English names in the Russian text
  qa_report.md    human-readable summary

Heuristics only flag candidates for a human reader; nothing is changed.
Usage:  python -I tools/qa.py
"""
import collections
import csv
import difflib
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_markup  # noqa: E402
import glossary  # noqa: E402

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOG = os.path.join(PROJECT, "catalog", "strings.tsv")
OUT = os.path.join(PROJECT, "review")
DIALOGUE_FILES = {"en/talk.bin", "en/sound_auth.bin"}
csv.field_size_limit(1 << 30)

TAG_RE = re.compile(r"<[^<>]*>")
WORD_RE = re.compile(r"[а-яё]+(?:-[а-яё]+)*")

# Calques and stiff constructions frequent in literal translation from English.
CALQUES = [
    (r"\bя имею в виду\b", "калька «I mean»; часто лучше «то есть», «в смысле», «я к тому, что» или убрать"),
    (r"\b(я|мы|ты|вы|он|она|они) (собираюсь|собираемся|собираешься|собираетесь|собирается|собираются) [а-яё]+ть\b",
     "калька «going to»; по-русски обычно просто будущее время"),
    (r"\bдай(те)? мне (посмотреть|подумать|сказать|объяснить|проверить)\b", "калька «let me …»; естественнее «дай посмотрю», «сейчас объясню»"),
    (r"\bчто за чёрт\b|\bчто за черт\b", "калька «what the hell»; естественнее «какого чёрта», «что за…»"),
    (r"\bэто не (так|то), (как будто|что)\b", "калька «it's not like …»"),
    (r"\bты знаешь, \b|, ты знаешь[,.!?]", "вставное «you know»; в русском обычно лишнее"),
    (r"\bв любом случае\b", "«anyway»: часто естественнее «ладно», «короче», «так или иначе»"),
    (r"\bмистер\b|\bмиссис\b", "англоязычное обращение в японском сеттинге; проверить по оригиналу (-сан?)"),
    (r"\bмэм\b", "«ma'am»: в японском сеттинге звучит чуждо"),
    (r"\bделать смысл\b|\bделает смысл\b", "калька «make sense»; правильно «иметь смысл»"),
    (r"\bпройти через (это|всё это|все это)\b", "калька «go through»; лучше «пережить», «вытерпеть»"),
    (r"\bиметь (хорошее|отличное) время\b|\bхорошо провести время\b(?=.*!)", "калька «have a good time»"),
    (r"\bмедленн(ые|ых) дн(и|ей)\b", "калька «slow days»; лучше «дни без посетителей», «спокойные дни»"),
    (r"\bэто (было|будет) бы\b", "тяжеловесная конструкция, проверить"),
    (r"\bкак (это|оно) идёт\b|\bкак дела идут\b", "калька «how's it going»"),
    (r"\bвыглядит как\b", "калька «looks like»; часто лучше «похоже», «кажется»"),
    (r"\bне могу поверить\b", "калька «I can't believe»; часто лучше «поверить не могу», «не верится»"),
]
CALQUES = [(re.compile(p), why) for p, why in CALQUES]
INTERJ = {"да", "нет", "ну", "так", "ха", "хм", "ой", "эй", "ага", "ах", "ох", "э", "а", "о", "м", "хе",
          "хи", "тук", "бип", "кап", "давай", "стой", "быстрее", "нет-нет", "мяу", "гав", "ура", "ладно", "уф"}
EN_STOP = set("""I I'm I'll I've I'd OK Okay Oh Ah Mr Mrs Ms Miss Dr Yeah Yes No Hey Well So And But The A An
What Why Who Where When How This That It It's He She We You They My Your His Her Our Their Not Don't Can't
Let Let's Look Just Now Then There Here Sir Ma'am Huh Hmm Wait Come Go Sorry Thanks Thank Please Good Right
Is Are Was Were Do Did Does If Or In On At To For Of With All Some Any One Two Three Man Guy Lady Boss Uh Um""".split())


def unesc(s):
    out, i = [], 0
    while i < len(s):
        if s[i] == "\\" and i + 1 < len(s):
            out.append({"n": "\n", "t": "\t", "r": "\r", "\\": "\\"}.get(s[i + 1], s[i + 1]))
            i += 2
        else:
            out.append(s[i])
            i += 1
    return "".join(out)


def esc(s):
    return s.replace("\\", "\\\\").replace("\t", "\\t").replace("\n", "\\n")


def plain(s):
    return TAG_RE.sub(" ", s)


def norm_tags(s):
    """The original uses <color=ｍonologue> (full-width m); treat it as a normal tag."""
    return s.replace("ｍ", "m")


def skeleton(word):
    """Rough phonetic key so that variant spellings of a Japanese name collide."""
    w = word.lower()
    for a, b in (("дж", "дз"), ("щ", "с"), ("ш", "с"), ("ч", "т"), ("э", "е"), ("ё", "ио"), ("й", "и"),
                 ("ы", "и"), ("ь", ""), ("ъ", ""), ("я", "иа"), ("ю", "иу"), ("ц", "тс")):
        w = w.replace(a, b)
    return w


ROMAJI = [("sh", "с"), ("ch", "т"), ("ts", "тс"), ("j", "дз"), ("y", "и"), ("a", "а"), ("b", "б"), ("c", "к"),
          ("d", "д"), ("e", "е"), ("f", "ф"), ("g", "г"), ("h", "х"), ("i", "и"), ("k", "к"), ("l", "л"),
          ("m", "м"), ("n", "н"), ("o", "о"), ("p", "п"), ("q", "к"), ("r", "р"), ("s", "с"), ("t", "т"),
          ("u", "у"), ("v", "в"), ("w", "в"), ("x", "кс"), ("z", "дз"), ("-", "-")]


def romaji_skeleton(name):
    w, out = name.lower(), ""
    i = 0
    while i < len(w):
        for a, b in ROMAJI:
            if w.startswith(a, i):
                out += b
                i += len(a)
                break
        else:
            i += 1
    return skeleton(out)


def lev(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


ENDINGS = sorted("ами ями ого его ому ему ыми ими ой ей ом ем ах ях ам ям ов ев ую юю ая яя ые ие ым им а я у ю е и ы о".split(),
                 key=len, reverse=True)


def stem(w):
    for e in ENDINGS:
        if w.endswith(e) and len(w) - len(e) >= 3:
            return w[:-len(e)]
    return w


def load():
    rows = []
    with open(CATALOG, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            r["en"], r["ru"], r["ru_raw"] = unesc(r["en"]), unesc(r["ru"]), unesc(r["ru_raw"])
            rows.append(r)
    return rows


def neighbours(rows):
    """Group strings into sequences (same parent table + column) for context."""
    seq = collections.defaultdict(list)
    for i, r in enumerate(rows):
        p = r["path"].split(".")
        key = (r["file"], ".".join(p[:-2]), p[-1])
        seq[key].append((int(p[-2]), i))
    ctx = {}
    for key, items in seq.items():
        items.sort()
        idxs = [i for _, i in items]
        for k, i in enumerate(idxs):
            ctx[i] = idxs[max(0, k - 2):k] + idxs[k + 1:k + 3]
    return ctx


def find_names(rows):
    """Recurring capitalised words in English text (likely names) and their Russian spellings."""
    stem_rows = collections.Counter()
    for r in rows:
        if r["status"] == "translated":
            for w in set(WORD_RE.findall(r["ru"])):
                stem_rows[stem(w.split("-")[0])] += 1
    cnt = collections.Counter()
    for r in rows:
        for m in re.finditer(r"(?<=[a-z,] )([A-Z][a-z]+(?:-[a-z]+)?)\b", plain(r["en"])):
            cnt[m.group(1)] += 1
    names = [n for n, c in cnt.items() if c >= 15 and n not in EN_STOP]
    result = []
    for n in names:
        key = romaji_skeleton(n.split("-")[0])
        if len(key) < 3:
            continue
        variants = collections.Counter()
        where = collections.defaultdict(list)
        pat = re.compile(rf"\b{re.escape(n)}\b")
        for i, r in enumerate(rows):
            if r["status"] != "translated" or not pat.search(r["en"]):
                continue
            for w in set(WORD_RE.findall(r["ru"])):
                base = w.split("-")[0]
                sk = skeleton(stem(base))
                if abs(len(sk) - len(key)) <= 2 and lev(sk[:len(key)], key) <= max(1, len(key) // 4):
                    variants[stem(base)] += 1
                    where[stem(base)].append(i)
        total = cnt[n]
        hits = sum(1 for r in rows if r["status"] == "translated" and pat.search(r["en"]))
        # a "variant" used far more often than the name itself is an ordinary word (так, как ...)
        variants = collections.Counter({v: c for v, c in variants.items() if stem_rows[v] <= 3 * max(hits, 1)})
        if variants:
            result.append((n, total, variants, where))
    return result


def main():
    rows = load()
    ctx = neighbours(rows)
    issues = []
    add = lambda i, cat, detail: issues.append((i, cat, detail))

    per_table = collections.defaultdict(collections.Counter)
    for r in rows:
        per_table[r["file"]]["text"] += 1
        per_table[r["file"]][r["status"]] += 1
    untranslated_tables = {f for f, c in per_table.items() if c["translated"] == 0}
    visible = collections.Counter()
    for r in rows:
        if r["file"] in untranslated_tables and re.search(r"[A-Za-z]{2,}[^_]* [A-Za-z]", plain(r["en"]))                 and "_" not in r["en"] and re.search(r"[A-Z]", r["en"]):
            visible[r["file"]] += 1

    ru_by_text = collections.defaultdict(dict)   # ru -> {row key: normalised en}
    for i, r in enumerate(rows):
        if r["file"] in DIALOGUE_FILES and r["status"] == "translated" and len(r["ru"]) >= 25:
            rowkey = (r["file"], r["path"].rsplit(".", 1)[0])
            ru_by_text[r["ru"]][rowkey] = re.sub(r"\W+", " ", plain(r["en"]).lower()).strip()
    dup_ru = set()
    for ru_t, d in ru_by_text.items():
        ens = list(set(d.values()))
        if len(d) > 1 and any(difflib.SequenceMatcher(None, a, b).ratio() < 0.6
                              for k, a in enumerate(ens) for b in ens[k + 1:]):
            dup_ru.add(ru_t)

    for i, r in enumerate(rows):
        en, ru, raw, st, f = r["en"], r["ru"], r["ru_raw"], r["status"], r["file"]
        en_p, ru_p = plain(en), plain(ru)
        # 1. untranslated (inside tables that are otherwise translated)
        if st == "identical" and f not in untranslated_tables:
            words = re.findall(r"[A-Za-z']{2,}", en_p)
            if len(words) >= 2 or (words and re.search(r"[a-z]{3,}", en_p)):
                upper = bool(re.search(r"[A-Z]", en_p))
                add(i, "непереведено", "строка совпадает с английской"
                    + ("; заглавные латинские буквы в игре покажутся кириллицей" if upper else ""))
        if st == "translated":
            m = re.search(r"\b[a-z']{2,}(?: [a-z']{2,}){3,}\b", plain(raw))
            if m:
                add(i, "непереведено", f"английский фрагмент в переводе: «{m.group(0)[:60]}»")
        # 2. tags
        if st != "identical":
            ru_probs = check_markup.parse_tags(norm_tags(raw))[1]
            en_probs = check_markup.parse_tags(norm_tags(en))[1]
            if ru_probs and len(ru_probs) > len(en_probs):
                add(i, "теги", "; ".join(ru_probs))
            else:
                w = [x for x in check_markup.tag_warnings(norm_tags(raw), norm_tags(en))
                     if not x.startswith("<font_kind")]
                if w:
                    add(i, "теги-расхождение", "; ".join(w))
            bad = sorted(set(ch for ch in raw if ch not in check_markup.ALLOWED_ENCODED
                             and ch not in en and ch != "ｍ"))
            if bad:
                add(i, "символы", f"символы, которых может не быть в шрифте: {bad}")
        if st != "translated":
            continue
        if re.search(r" \n|\n ", raw) and not re.search(r" \n|\n ", en):
            add(i, "формат", "пробел у переноса строки (в оригинале его нет)")
        # 3. repeats
        m = re.search(r"(?<![а-яё-])([а-яё]+) \1(?![а-яё-])", ru_p)
        # skip if the English line repeats a word too (names like "Nyan Nyan")
        if m and m.group(1) not in INTERJ and not re.search(r"\b(\w+)[ -]\1\b", en_p, re.I):
            add(i, "повтор", f"удвоенное слово «{m.group(0)}»")
        if f in DIALOGUE_FILES and ru in dup_ru:
            add(i, "повтор", "одинаковый перевод у заметно разных английских реплик")
        # 4. unnatural phrasing
        for rx, why in CALQUES:
            m = rx.search(ru_p)
            if m:
                add(i, "стиль", f"«{m.group(0)}»: {why}")
        if f in DIALOGUE_FILES and len(en_p) >= 40:
            ratio = len(ru_p) / max(1, len(en_p))
            if ratio < 0.4:
                add(i, "длина", f"перевод заметно короче оригинала ({ratio:.2f}); возможна потеря смысла")
            elif ratio > 2.2:
                add(i, "длина", f"перевод заметно длиннее оригинала ({ratio:.2f})")
        if f in DIALOGUE_FILES:
            ee, rr = en_p.rstrip(" )\"'»”"), ru_p.rstrip(" )\"'»”")
            if ee and rr and ee[-1] in "?!" and rr[-1] not in "?!…." and rr[-1].isalpha():
                add(i, "пунктуация", f"в оригинале «{ee[-1]}» в конце, в переводе знака нет")

    # 5. names: automatic candidates (qa_names.tsv) + checks against the curated glossary
    names = find_names(rows)
    name_rows = [(n, total, variants.most_common(1)[0][0], variants)
                 for n, total, variants, where in sorted(names, key=lambda x: -x[1])
                 if variants.most_common(1)[0][1] >= 5]
    gpath = os.path.join(OUT, "glossary.tsv")
    if os.path.exists(gpath):
        with open(gpath, encoding="utf-8-sig", newline="") as fh:
            gloss = list(csv.DictReader(fh, delimiter="	"))
        for g in gloss:
            spec = next((x for x in glossary.SPEC if x[0] == g["en"]), None)
            if spec is None or len(spec[3]) < 2:
                continue
            pref_rx = dict(spec[3])[g["preferred_ru"]]
            others = [(ru, rx) for ru, rx in spec[3] if ru != g["preferred_ru"]]
            erx = re.compile(g["en_regex"])
            orx = [(ru, glossary.ru_regex(rx)) for ru, rx in others]
            for i, r in enumerate(rows):
                if r["status"] != "translated" or not erx.search(r["en"]):
                    continue
                for ru, rx in orx:
                    if rx.search(r["ru"]):
                        add(i, "имена", f"«{g['en']}»: написано «{ru}», в словаре «{g['preferred_ru']}» ({g['status']})")
                        break

    os.makedirs(OUT, exist_ok=True)
    cat_count = collections.Counter(c for _, c, _ in issues)
    tab_issue = collections.defaultdict(collections.Counter)
    for i, c, _ in issues:
        tab_issue[rows[i]["file"]][c] += 1
    cats = ["непереведено", "теги", "теги-расхождение", "символы", "имена", "повтор", "стиль", "длина",
            "пунктуация", "формат"]

    with open(os.path.join(OUT, "qa_issues.tsv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["file", "id", "category", "detail", "en", "ru", "ru_raw", "context"])
        order = {c: k for k, c in enumerate(cats)}
        for i, c, d in sorted(issues, key=lambda x: (order[x[1]], rows[x[0]]["file"], x[0])):
            r = rows[i]
            context = " || ".join(f"[{rows[j]['id']}] EN: {rows[j]['en']} | RU: {rows[j]['ru']}" for j in ctx.get(i, []))
            w.writerow([r["file"], r["id"], c, d, esc(r["en"]), esc(r["ru"]), esc(r["ru_raw"]), esc(context)])

    with open(os.path.join(OUT, "qa_tables.tsv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["file", "text", "translated", "identical", "fully_untranslated",
                    "looks_player_facing"] + cats)
        for f, c in sorted(per_table.items(), key=lambda x: -x[1]["text"]):
            w.writerow([f, c["text"], c["translated"], c["identical"], int(f in untranslated_tables),
                        visible[f]]
                       + [tab_issue[f][k] for k in cats])

    with open(os.path.join(OUT, "qa_names.tsv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["en_name", "en_occurrences", "main_ru_stem", "variants"])
        for n, total, main_v, variants in name_rows:
            w.writerow([n, total, main_v, "; ".join(f"{v}:{c}" for v, c in variants.most_common())])

    out = open(sys.stdout.fileno(), "w", encoding="utf-8", closefd=False)
    print(f"строк: {len(rows)}, таблиц с текстом: {len(per_table)}, целиком непереведённых: {len(untranslated_tables)}", file=out)
    for c in cats:
        print(f"  {c:18} {cat_count[c]}", file=out)
    print(f"имён найдено: {len(name_rows)}", file=out)
    out.flush()


if __name__ == "__main__":
    main()
