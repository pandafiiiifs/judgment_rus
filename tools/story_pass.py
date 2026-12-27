"""Editorial pass over story subtitles (en/sound_auth.bin), batch by batch.

  python -I tools/story_pass.py prepare           build batches (review/story/batches/NNN.txt + index.json)
  python -I tools/story_pass.py done N [N ...]    mark batches reviewed; validates review/story/fixes/NNN.tsv if present
  python -I tools/story_pass.py status            progress
  python -I tools/story_pass.py export            review/story/log.tsv (decision for every cell),
                                                  review/story/proposals.tsv, edits/story01.tsv

Current text = Russian base overlaid with the edit lists used by build-global01; cells
already changed there are marked "*" and are not edited again.

View: items are numbered inside a batch:   <n> r<row>[ *][ flags]
                                             E: english (E4:/E6: if the two variants differ)
                                             R: current russian
One item = cells of one row that share the same Russian text (usually columns #4 and #6).
Fix file review/story/fixes/NNN.tsv, header "key<TAB>ru<TAB>category<TAB>why":
key = item number, or "<n>.4"/"<n>.6" for one column; ru uses \\n for line breaks.
Categories: смысл, пропуск, грамматика, калька, формат, теги, стиль.
Export also: propagates a fix to every other cell with the same Russian AND English text,
and in reviewed cells removes spaces around line breaks and leading/trailing line breaks absent
in the English, and turns " - " into " — " ("формат").
ADDC: proposals keep the glossary form "addc" where the current cell has it
(`export --addc=цпрл` keeps the "цпрл" replacements made in batches 50-109 instead).
"""
import ast
import collections
import csv
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_markup  # noqa: E402
import qa  # noqa: E402
import rufont  # noqa: E402

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(PROJECT, "review", "story")
FILE = "en/sound_auth.bin"
PRIOR = ["edits/review.tsv", "edits/pause_others.tsv", "edits/batch01.tsv", "edits/global01_fixes.tsv",
         "edits/global01_ui.tsv"]
BATCH_CHARS = 14000
SPACE_NL = re.compile(r" +\n|\n +")
SPACE_NL_SUB = re.compile(r" *\n *")   # used for replacing: removes spaces on both sides of a break
HYPHEN_DASH = " - "
# ADDC: the glossary prefers "addc"; batches 50-109 replaced it with "цпрл" (used by the base in one
# chapter-5 scene only). export reverts that replacement unless run with --addc=цпрл.
ADDC_TERM = "addc"
ADDC_WHY = re.compile(r"[;,]? *(?:и )?«(?:addc|цзл|ддц|црпл)» → «цпрл»(?:, как в сцене)?(?: \([^)]*\))?"
                      r"|в сцене центр назван «цпрл», здесь латиницей «addc»")


def term_addc(new, cur):
    """Keep the ADDC spelling of the current cell when the glossary form is used."""
    if ADDC_TERM == "addc" and "цпрл" not in cur:
        return new.replace("цпрл", "addc")
    return new


def mech_format(new, en):
    """Mechanical format rules applied to every reviewed cell; returns (text, reasons)."""
    why = []
    if HYPHEN_DASH in new and HYPHEN_DASH not in en:
        new = new.replace(HYPHEN_DASH, " — ")
        why.append("дефис вместо тире")
    stripped = new
    if stripped.endswith("\n") and not en.endswith("\n"):
        stripped = stripped.rstrip("\n")
    if stripped.startswith("\n") and not en.startswith("\n"):
        stripped = stripped.lstrip("\n")
    if stripped != new:
        new = stripped
        why.append("лишний перенос строки в начале или конце (в оригинале его нет)")
    return new, why
# broken line breaks in the translation: "word \n, next" / "word. \n. next"
ARTIFACT = re.compile(r" *\n *([,.]) +")
SUBORD = {"что", "чтобы", "который", "которая", "которое", "которые", "которого", "которой", "которому",
          "которых", "где", "когда", "если", "как", "пока", "поэтому", "но", "куда", "откуда", "почему", "зачем"}


def fix_artifacts(ru, en=None):
    """Move or drop the stray comma/period that follows a line break.

    When the English has the same number of line breaks, the English character before
    the matching break decides: sentence end -> ".\\n", comma -> ",\\n", otherwise the
    stray mark is dropped. Without a usable English layout the older heuristic applies.
    """
    en_lines = en.split("\n") if en is not None else None
    same_layout = en_lines is not None and len(en_lines) == ru.count("\n") + 1

    def repl(m):
        before = ru[:m.start()].rstrip()
        after = ru[m.end():]
        word = re.match(r"[а-яё]+", after)
        prev = before[-1:] if before else ""
        if prev in ".,!?…:;—-" or not prev:
            return "\n"
        if same_layout:
            k = ru[:m.start()].count("\n")
            en_prev = qa.plain(en_lines[k]).rstrip()[-1:]
            if en_prev in ".!?…":
                return ".\n"
            if en_prev in ",;:":
                return ",\n"
            return "\n"
        if m.group(1) == "." or (word and word.group(0) in SUBORD):
            return m.group(1) + "\n"
        return "\n"
    return ARTIFACT.sub(repl, ru)
csv.field_size_limit(1 << 30)


def read_tsv(p):
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def write_tsv(p, header, rows):
    with open(p, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def cells():
    prior = {}
    for p in PRIOR:
        for r in read_tsv(os.path.join(PROJECT, p)):
            if (r.get("file") or "en/talk.bin") == FILE:
                prior[r["id"]] = check_markup.roundtrip(qa.unesc(r["proposed_ru"]))[0]
    out = []
    for r in qa.load():
        if r["file"] != FILE:
            continue
        m = re.match(r"(.+?):table/#(\d+):#(\d+)$", r["id"])
        raw = prior.get(r["id"], r["ru_raw"])
        out.append({"id": r["id"], "scene": m.group(1), "row": int(m.group(2)), "col": int(m.group(3)),
                    "en": r["en"], "raw": raw, "ru": rufont.decode(raw), "prior": r["id"] in prior,
                    "status": r["status"]})
    return out


def flags(c):
    f = []
    ru, en = qa.plain(c["ru"]), qa.plain(c["en"])
    if c["status"] != "translated":
        f.append("как EN")
    if any(rx.search(ru) for rx, _ in qa.CALQUES):
        f.append("кальк")
    if len(en) >= 40 and len(ru) / max(1, len(en)) < 0.45:
        f.append("коротко")
    if check_markup.parse_tags(qa.norm_tags(c["raw"]))[1] and not check_markup.parse_tags(qa.norm_tags(c["en"]))[1]:
        f.append("теги")
    if any(re.search("[a-z]", w) and re.search("[а-яё]", w) for w in re.findall(r"[a-zа-яё]+", ru)):
        f.append("смесь")
    return f


def prepare():
    cs = cells()
    rows = collections.OrderedDict()
    for c in cs:
        rows.setdefault((c["scene"], c["row"]), []).append(c)
    items = []
    for (scene, row), group in rows.items():
        by_ru = collections.OrderedDict()
        for c in group:
            by_ru.setdefault(c["ru"], []).append(c)
        for ru, cc in by_ru.items():
            items.append({"scene": scene, "row": row, "ids": [c["id"] for c in cc],
                          "cols": [c["col"] for c in cc], "cc": cc, "ru": ru})
    batches, cur, size = [], [], 0
    for it in items:
        cc = it["cc"]
        ens = list(dict.fromkeys(c["en"] for c in cc))
        t = len(it["ru"]) + sum(len(e) for e in ens) + 30
        if cur and size + t > BATCH_CHARS:
            batches.append(cur)
            cur, size = [], 0
        cur.append(it)
        size += t
    batches.append(cur)
    os.makedirs(os.path.join(D, "batches"), exist_ok=True)
    os.makedirs(os.path.join(D, "fixes"), exist_ok=True)
    index = []
    for n, b in enumerate(batches, 1):
        lines, last = [], None
        for k, it in enumerate(b, 1):
            cc = it["cc"]
            if it["scene"] != last:
                lines.append(f"## {it['scene']}\n")
                last = it["scene"]
            fl = sorted(set(sum((flags(c) for c in cc), [])))
            mark = " *" if any(c["prior"] for c in cc) else ""
            cols = "" if len(cc) == 2 else "#" + ",".join(str(c["col"]) for c in cc)
            lines.append(f"{k} r{it['row']}{cols}{mark}" + (f" [{','.join(fl)}]" if fl else "") + "\n")
            ens = list(dict.fromkeys(c["en"] for c in cc))
            if len(ens) == 1:
                lines.append(f" E: {qa.esc(ens[0])}\n")
            else:
                lines += [f" E{c['col']}: {qa.esc(c['en'])}\n" for c in cc]
            lines.append(f" R: {qa.esc(it['ru'])}\n")
        with open(os.path.join(D, "batches", f"{n:03d}.txt"), "w", encoding="utf-8") as f:
            f.write("".join(lines))
        index.append({"n": n, "items": [{"scene": it["scene"], "row": it["row"], "ids": it["ids"],
                                         "cols": it["cols"]} for it in b]})
    with open(os.path.join(D, "index.json"), "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False)
    print(f"cells {len(cs)}, items {len(items)}, batches {len(batches)}")


def load_index():
    with open(os.path.join(D, "index.json"), encoding="utf-8") as f:
        return json.load(f)


def load_progress():
    p = os.path.join(D, "progress.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {"done": []}


def resolve(batch, key):
    if "." in key:
        k, col = key.split(".")
        it = batch["items"][int(k) - 1]
        ids = [i for i, c in zip(it["ids"], it["cols"]) if c == int(col)]
    else:
        ids = batch["items"][int(key) - 1]["ids"]
    if not ids:
        raise KeyError(key)
    return ids


def validate_fix(c, ru):
    enc, rt = check_markup.roundtrip(ru)
    probs = [x for x in rt if not (x.startswith("символы") and
                                   all(ch in c["raw"] or ch in c["en"]
                                       for ch in ast.literal_eval(x.split(": ", 1)[1])))]
    tp = check_markup.parse_tags(qa.norm_tags(enc))[1]
    if tp and len(tp) > len(check_markup.parse_tags(qa.norm_tags(c["en"]))[1]):
        probs.append("теги: " + "; ".join(tp))
    if sorted(check_markup.TAG_RE.findall(qa.norm_tags(enc))) not in (
            sorted(check_markup.TAG_RE.findall(qa.norm_tags(c["raw"]))),
            sorted(t for t in check_markup.TAG_RE.findall(qa.norm_tags(c["en"])) if t[1] != "font_kind")):
        probs.append("набор тегов отличается и от текущего текста, и от оригинала")
    if enc == c["raw"]:
        probs.append("совпадает с текущим текстом")
    return enc, probs


def batch_fixes(n, batch, cs):
    fp = os.path.join(D, "fixes", f"{n:03d}.tsv")
    out = {}
    if not os.path.exists(fp):
        return out
    for r in read_tsv(fp):
        try:
            ids = resolve(batch, r["key"])
        except (KeyError, IndexError, ValueError):
            sys.exit(f"пакет {n}: ключ {r['key']!r} не найден")
        for i in ids:
            c = cs[i]
            if c["prior"]:
                sys.exit(f"пакет {n}: {i} уже исправлена в прежних списках")
            enc, probs = validate_fix(c, qa.unesc(r["ru"]))
            if probs:
                sys.exit(f"пакет {n} ключ {r['key']} ({i}): {probs}")
            out[i] = (qa.unesc(r["ru"]), r["category"], r["why"], n, "")
    return out


def done(nums):
    idx, prog = load_index(), load_progress()
    cs = {c["id"]: c for c in cells()}
    for n in nums:
        fx = batch_fixes(n, idx[n - 1], cs)
        if n not in prog["done"]:
            prog["done"].append(n)
        print(f"пакет {n}: пунктов {len(idx[n - 1]['items'])}, исправлено ячеек {len(fx)}")
    prog["done"].sort()
    with open(os.path.join(D, "progress.json"), "w", encoding="utf-8") as f:
        json.dump(prog, f)
    status()


def status():
    idx, prog = load_index(), load_progress()
    todo = [b["n"] for b in idx if b["n"] not in prog["done"]]
    n_cells = sum(len(it["ids"]) for b in idx if b["n"] in prog["done"] for it in b["items"])
    print(f"пакетов {len(idx)}, готово {len(prog['done'])}, ячеек проверено {n_cells}; следующие: {todo[:3]}")


def export():
    idx, prog = load_index(), load_progress()
    cs = {c["id"]: c for c in cells()}
    fixes = {}
    for b in idx:
        if b["n"] in prog["done"]:
            fixes.update(batch_fixes(b["n"], b, cs))
    by_pair = collections.defaultdict(list)
    for c in cs.values():
        by_pair[(c["raw"], c["en"])].append(c["id"])
    for i, (ru, cat, why, n, _) in list(fixes.items()):
        for j in by_pair[(cs[i]["raw"], cs[i]["en"])]:
            if j not in fixes and not cs[j]["prior"]:
                fixes[j] = (ru, cat, why, n, i)
    reviewed = {i for b in idx if b["n"] in prog["done"] for it in b["items"] for i in it["ids"]}
    for i in reviewed:
        c = cs[i]
        if c["prior"] or i in fixes:
            continue
        new = fix_artifacts(c["ru"], c["en"])
        why = []
        if new != c["ru"]:
            why.append("знак препинания после переноса строки")
        if SPACE_NL.search(new) and not SPACE_NL.search(c["en"]):
            new = SPACE_NL_SUB.sub("\n", new)
            why.append("пробел у переноса строки (в оригинале его нет)")
        new, more = mech_format(new, c["en"])
        why += more
        if new != c["ru"]:
            fixes[i] = (new, "формат", "; ".join(why), 0, "")
    # ADDC term: follow the glossary unless told otherwise; drop fixes that become no-ops
    reverted = 0
    for i, (ru, cat, why, n, src) in list(fixes.items()):
        new = term_addc(ru, cs[i]["ru"])
        if new != ru:
            reverted += 1
            why = (ADDC_WHY.sub("", why).strip(" ;,") or "название центра — «addc», как в словаре")
            why = why.replace("«цпрл»", "«addc», как в словаре").replace("цпрл", "addc")
            fixes[i] = (new, cat, why, n, src)
    # a fix that only changes spaces around \n is "формат"; otherwise also clean those spaces
    for i, (ru, cat, why, n, src) in list(fixes.items()):
        if SPACE_NL.search(ru) and not SPACE_NL.search(cs[i]["en"]):
            ru = SPACE_NL_SUB.sub("\n", ru)
        ru, _ = mech_format(ru, cs[i]["en"])
        # the Russian font encoder cannot write the fullwidth "ｍ" of the English monologue tag unless the
        # cell already holds it (build_global rejects it as lossy), so keep the cell's own tag spelling
        if "ｍ" in ru and "ｍ" not in cs[i]["raw"]:
            ru = ru.replace("<color=ｍonologue>", "<color=monologue>")
        if ru == cs[i]["ru"]:
            del fixes[i]
            continue
        fixes[i] = (ru, cat, why, n, src)
    print(f"addc: термин «{ADDC_TERM}», возвращено в {reverted} правках")
    log, props, edits = [], [], []
    for b in idx:
        for it in b["items"]:
            for i in it["ids"]:
                c = cs[i]
                if b["n"] not in prog["done"]:
                    dec, cat = "не проверено", ""
                elif c["prior"]:
                    dec, cat = "оставить (исправлено ранее)", ""
                elif i in fixes:
                    dec, cat = "исправить", fixes[i][1]
                else:
                    dec, cat = "оставить", ""
                log.append([i, b["n"], dec, cat])
                if i in fixes:
                    ru, cat, why, n, src = fixes[i]
                    note = why + (f" (тот же текст и оригинал, что у {src})" if src else "")
                    props.append([i, cat, qa.esc(c["en"]), qa.esc(c["ru"]), qa.esc(ru), note])
                    edits.append([cat, FILE, i, qa.esc(c["en"]), qa.esc(c["raw"]), qa.esc(ru), note])
    write_tsv(os.path.join(D, "log.tsv"), ["id", "batch", "decision", "category"], log)
    write_tsv(os.path.join(D, "proposals.tsv"), ["id", "category", "en", "current_ru", "proposed_ru", "explanation"], props)
    write_tsv(os.path.join(PROJECT, "edits", "story01.tsv"),
              ["category", "file", "id", "en", "current_raw", "proposed_ru", "explanation"], edits)
    print(dict(collections.Counter(x[2] for x in log)), dict(collections.Counter(x[1] for x in props)))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for a in list(sys.argv[2:]):
        if a.startswith("--addc="):
            ADDC_TERM = a.split("=", 1)[1]
            sys.argv.remove(a)
    {"prepare": prepare, "status": status, "export": export}.get(sys.argv[1], lambda: done([int(x) for x in sys.argv[2:]]))()
