"""Markup and encoding checks for the Russian talk.bin text.

1. Tag check: finds malformed tags (e.g. "</font_kind!?"), unclosed or
   unmatched paired tags, and tags whose count differs from the English line.
2. Round-trip check for proposed edits: readable Russian -> game encoding ->
   readable Russian must give back the same string, and the encoded string must
   only use characters that the modified font can draw.

Reads out/talk_pairs.json and edits/review.tsv; never modifies them.

Usage:
    python -I tools/check_markup.py            # scan corpus + check review.tsv
    python -I tools/check_markup.py --corpus   # only scan the corpus
    python -I tools/check_markup.py --review   # only check edits/review.tsv
"""
import argparse
import collections
import csv
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rufont  # noqa: E402

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAIRS = os.path.join(PROJECT, "out", "talk_pairs.json")
REVIEW = os.path.join(PROJECT, "edits", "review.tsv")

PAIRED = {"font_kind", "color"}                 # <name=value> ... </name>
SINGLE = {"symbol", "t:get_poppo_point", "t:now_poppo_point",
          "t:select_random", "t:item_have_num", "t:prg_set"}
# Tags whose contents the Russian font cannot draw: the italic fonts
# (meta_ot_cond_book_italic.dds, yakuza_italic.dds) are not modified by the mod.
NO_CYRILLIC_FONT = {("font_kind", "yakuza_italic")}

TAG_RE = re.compile(r"<(/?)([A-Za-z_][A-Za-z0-9_:]*)(?:=([#A-Za-z0-9_]+))?>")
SIGN_RE = re.compile(r"Sign:\d+")        # button glyphs in the original, e.g. <Sign:2>


def is_single(name):
    return name in SINGLE or bool(SIGN_RE.fullmatch(name))

# Characters the game encoding may contain: printable ASCII, newline, the
# encoded Cyrillic letters, and punctuation the translation already uses.
FONT_EXTRA = set("—«»…’“”№")
ALLOWED_ENCODED = (set(chr(c) for c in range(0x20, 0x7F)) | {"\n"}
                   | set(rufont.ENCODED_TO_CYR) | FONT_EXTRA)


def parse_tags(text):
    """Return (tags, problems). tags = list of (closing, name, value, pos)."""
    problems, tags = [], []
    i = 0
    while True:
        j = text.find("<", i)
        k = text.find(">", i)
        if j < 0:
            if k >= 0:
                problems.append(f"лишний '>' в позиции {k}")
            break
        if 0 <= k < j:
            problems.append(f"лишний '>' в позиции {k}")
        m = TAG_RE.match(text, j)
        if not m:
            end = text.find(">", j)
            nxt = text.find("<", j + 1)
            frag = text[j:end + 1] if end >= 0 and (nxt < 0 or end < nxt) else text[j:j + 20]
            problems.append(f"повреждённый тег {frag!r} в позиции {j}")
            i = j + 1
            continue
        closing, name, value = m.group(1) == "/", m.group(2), m.group(3)
        if name not in PAIRED and not is_single(name):
            problems.append(f"неизвестный тег <{m.group(0)[1:-1]}> в позиции {j}")
        tags.append((closing, name, value, j))
        i = m.end()

    stack = []
    for closing, name, value, pos in tags:
        if is_single(name):
            if closing:
                problems.append(f"закрывающий тег у одиночного </{name}> в позиции {pos}")
            continue
        if not closing:
            stack.append((name, value, pos))
        elif not stack:
            problems.append(f"</{name}> без открывающего тега, позиция {pos}")
        elif stack[-1][0] != name:
            problems.append(f"</{name}> закрывает <{stack[-1][0]}> (позиция {stack[-1][2]})")
            stack.pop()
        else:
            stack.pop()
    for name, value, pos in stack:
        problems.append(f"незакрытый тег <{name}={value}> в позиции {pos}")
    return tags, problems


def tag_warnings(ru_text, en_text):
    """Non-fatal differences against the English line and font limitations."""
    warns = []
    ru_tags, _ = parse_tags(ru_text)
    en_tags, _ = parse_tags(en_text)
    for _, name, value, pos in ru_tags:
        if (name, value) in NO_CYRILLIC_FONT:
            warns.append(f"<{name}={value}>: у этого шрифта нет русских глифов")
    key = lambda t: (t[0], t[1], t[2])
    skip_italic = lambda ts: [key(t) for t in ts if t[1] != "font_kind"]
    ru_c, en_c = collections.Counter(skip_italic(ru_tags)), collections.Counter(skip_italic(en_tags))
    if ru_c != en_c:
        warns.append(f"теги отличаются от EN: нет в RU {dict(en_c - ru_c)}, лишние в RU {dict(ru_c - en_c)}")
    return warns


def roundtrip(readable):
    """Encode readable Russian to game format; return (encoded, problems)."""
    enc = rufont.encode(readable)
    problems = []
    back = rufont.decode(enc)
    if back != readable:
        diff = next(i for i, (a, b) in enumerate(zip(back + "\0", readable + "\0")) if a != b)
        problems.append(f"потеря при обратном декодировании в позиции {diff}: "
                        f"{readable[diff:diff + 10]!r} -> {back[diff:diff + 10]!r}")
    bad = sorted(set(ch for ch in enc if ch not in ALLOWED_ENCODED))
    if bad:
        problems.append(f"символы, которых нет в шрифте/кодировке: {bad}")
    # Tags must stay byte-identical after encoding (encoding only touches Cyrillic).
    if TAG_RE.findall(enc) != TAG_RE.findall(readable):
        problems.append("теги изменились при кодировании")
    return enc, problems


def scan_corpus(out):
    pairs = json.load(open(PAIRS, encoding="utf-8"))
    errors = 0
    for p in pairs:
        _, probs = parse_tags(p["ru_raw"])
        if probs:
            errors += 1
            print(f"[{p['id']}]", file=out)
            for pr in probs:
                print(f"  ОШИБКА: {pr}", file=out)
            print(f"  EN: {p['en']!r}\n  RU: {p['ru']!r}", file=out)
        # Encoding sanity: decoding and re-encoding the existing text is lossless.
        if rufont.encode(p["ru"]) != p["ru_raw"]:
            print(f"[{p['id']}] ВНИМАНИЕ: текущий текст не кодируется обратно без потерь", file=out)
    print(f"Корпус: проверено {len(pairs)} реплик, с ошибками разметки: {errors}", file=out)
    return errors


def check_review(out):
    pairs = {p["id"]: p for p in json.load(open(PAIRS, encoding="utf-8"))}
    unesc = lambda s: s.replace("\\n", "\n")
    failed = 0
    with open(REVIEW, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    for r in rows:
        pid, cur, prop = r["id"], unesc(r["current_ru"]), unesc(r["proposed_ru"])
        src = pairs.get(pid)
        probs = []
        if src is None:
            probs.append("ID не найден в out/talk_pairs.json")
        elif src["ru"] != cur:
            probs.append("current_ru не совпадает с текстом из talk.bin")
        enc, rt = roundtrip(prop)
        probs += rt
        probs += parse_tags(prop)[1]
        warns = tag_warnings(prop, src["en"]) if src else []
        failed += bool(probs)
        print(f"[{pid}] {'ОК' if not probs else 'ОШИБКА'}", file=out)
        for pr in probs:
            print(f"  ОШИБКА: {pr}", file=out)
        for w in warns:
            print(f"  предупреждение: {w}", file=out)
        print(f"  предложение: {prop!r}\n  в кодировке игры: {enc!r}", file=out)
    print(f"review.tsv: {len(rows)} правок, не прошли проверку: {failed}", file=out)
    return failed


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--corpus", action="store_true")
    ap.add_argument("--review", action="store_true")
    a = ap.parse_args()
    both = not (a.corpus or a.review)
    out = open(sys.stdout.fileno(), "w", encoding="utf-8", closefd=False)
    review_failed = 0
    if a.corpus or both:
        scan_corpus(out)  # reports known translation bugs; informational
        print(file=out)
    if a.review or both:
        review_failed = check_review(out)
    out.flush()
    sys.exit(1 if review_failed else 0)


if __name__ == "__main__":
    main()
