"""Independent second review of the story01 edits (en/sound_auth.bin).

  python -I tools/story_recheck.py prepare     batches review/story/recheck/batches/NNN.txt + index.json
  python -I tools/story_recheck.py done N ...   validate review/story/recheck/decisions/NNN.tsv, mark reviewed
  python -I tools/story_recheck.py status
  python -I tools/story_recheck.py export      edits/story01r.tsv, review/story/recheck/journal.tsv, summary

Inputs (read only): edits/story01.tsv (= edits of build-story01), review/story/proposals.tsv.
Scope: categories смысл, единообразие, калька; грамматика about ты/вы, gender or declension; any edit
that changes the spelling of a glossary name/term or the ADDC/AD-9 spelling.
Edits outside the scope are carried over unchanged (journal: "вне объёма повторной проверки").

Decision file decisions/NNN.tsv, header "key<TAB>d<TAB>ru<TAB>why":
  d = "-"  reject: the previous text is kept (only the mechanical format rules of story_pass are applied)
  d = "="  replace: use ru (\\n for breaks)
  d = "+"  accept explicitly (optional; unlisted items are accepted with their original explanation)
key = item number in the batch.
"""
import collections
import csv
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_markup  # noqa: E402
import qa  # noqa: E402
import story_pass as sp  # noqa: E402

D = os.path.join(sp.D, "recheck")
SRC = os.path.join(sp.PROJECT, "edits", "story01.tsv")
OUT = os.path.join(sp.PROJECT, "edits", "story01r.tsv")
BATCH_CHARS = 13000
csv.field_size_limit(1 << 30)
GRAM_RX = re.compile(r"«ты»|«вы»|говорит|род|склон|женщин|мужчин")
NAME_RX = None


def read_tsv(p):
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def split_top(s):
    """Split a regex on "|" outside parentheses."""
    parts, depth, cur = [], 0, ""
    for ch in s:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if ch == "|" and depth == 0:
            parts.append(cur)
            cur = ""
        else:
            cur += ch
    parts.append(cur)
    return parts


def name_regexes():
    rx = []
    for g in read_tsv(os.path.join(sp.PROJECT, "review", "glossary.tsv")):
        for v in split_top(g.get("variant_regexes") or ""):
            if v:
                rx.append((g["en"], re.compile(v)))
    for v in ["addc", "цпрл", "цзл", "ддц", "црпл", "црму", "цисс", "ациз", "цимп", "циоз", "ацдз", "аирц",
              "ацри", "циан", "црлд", "ad-9", "ад-9", "ал-9", "аб-9", "тян", "чан", "сенсе", "сэнсэ"]:
        rx.append((v, re.compile(re.escape(v))))
    return rx


def name_profile(text, rxs):
    t = text.lower()
    return collections.Counter(f"{k}:{r.pattern}" for k, r in rxs for _ in r.finditer(t))


def load():
    edits = read_tsv(SRC)
    props = {r["id"]: r for r in read_tsv(os.path.join(sp.D, "proposals.tsv"))}
    cs = {c["id"]: c for c in sp.cells()}
    rxs = name_regexes()
    scope = {}
    for e in edits:
        i = e["id"]
        old, new = cs[i]["ru"], qa.unesc(e["proposed_ru"])
        why = e["explanation"]
        reasons = []
        if e["category"] in ("смысл", "единообразие", "калька"):
            reasons.append(e["category"])
        if e["category"] == "грамматика" and GRAM_RX.search(why):
            reasons.append("ты/вы, род, склонение")
        if name_profile(old, rxs) != name_profile(new, rxs):
            reasons.append("имя/термин")
        if reasons:
            scope[i] = reasons
    return edits, props, cs, scope


def prepare():
    edits, props, cs, scope = load()
    final = {c: cs[c]["ru"] for c in cs}
    for e in edits:
        final[e["id"]] = qa.unesc(e["proposed_ru"])
    by_scene_row = collections.defaultdict(dict)
    for c in cs.values():
        by_scene_row[(c["scene"], c["col"])][c["row"]] = c
    order = sorted(scope, key=lambda i: (cs[i]["scene"], cs[i]["row"], cs[i]["col"]))
    batches, cur, size = [], [], 0
    for i in order:
        t = len(cs[i]["en"]) * 3 + len(cs[i]["ru"]) * 3 + 200
        if cur and size + t > BATCH_CHARS:
            batches.append(cur)
            cur, size = [], 0
        cur.append(i)
        size += t
    batches.append(cur)
    os.makedirs(os.path.join(D, "batches"), exist_ok=True)
    os.makedirs(os.path.join(D, "decisions"), exist_ok=True)
    e_by = {e["id"]: e for e in edits}

    def ctx(c, d):
        rows = by_scene_row[(c["scene"], c["col"])]
        keys = sorted(rows)
        k = keys.index(c["row"]) + d
        if 0 <= k < len(keys):
            n = rows[keys[k]]
            return f"{qa.esc(n['en'])} | {qa.esc(final[n['id']])}"
        return None

    index = []
    for n, b in enumerate(batches, 1):
        lines, last = [], None
        for k, i in enumerate(b, 1):
            c = cs[i]
            if c["scene"] != last:
                lines.append(f"## {c['scene']}\n")
                last = c["scene"]
            lines.append(f"{k} r{c['row']}#{c['col']} [{e_by[i]['category']}; {', '.join(scope[i])}]\n")
            p = ctx(c, -1)
            if p:
                lines.append(f" -1 {p}\n")
            lines.append(f" E: {qa.esc(c['en'])}\n O: {qa.esc(c['ru'])}\n N: {e_by[i]['proposed_ru']}\n"
                         f" W: {e_by[i]['explanation']}\n")
            p = ctx(c, 1)
            if p:
                lines.append(f" +1 {p}\n")
        with open(os.path.join(D, "batches", f"{n:03d}.txt"), "w", encoding="utf-8") as f:
            f.write("".join(lines))
        index.append({"n": n, "ids": b})
    with open(os.path.join(D, "index.json"), "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False)
    cnt = collections.Counter(r for v in scope.values() for r in v)
    print(f"в объёме {len(scope)} правок из {len(edits)}, пакетов {len(batches)}; {dict(cnt)}")


def load_index():
    with open(os.path.join(D, "index.json"), encoding="utf-8") as f:
        return json.load(f)


def progress():
    p = os.path.join(D, "progress.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {"done": []}


def decisions(n, ids, cs):
    p = os.path.join(D, "decisions", f"{n:03d}.tsv")
    out = {}
    if not os.path.exists(p):
        return out
    for r in read_tsv(p):
        k = int(r["key"])
        if not 1 <= k <= len(ids):
            sys.exit(f"пакет {n}: ключ {k} вне пакета")
        i = ids[k - 1]
        d = r["d"].strip()
        if d not in "+-=" or not d:
            sys.exit(f"пакет {n} ключ {k}: решение должно быть +, - или =")
        ru = qa.unesc(r["ru"]) if d == "=" else None
        if d == "=":
            enc, probs = sp.validate_fix(cs[i], ru)
            if probs:
                sys.exit(f"пакет {n} ключ {k} ({i}): {probs}")
        if not r["why"].strip():
            sys.exit(f"пакет {n} ключ {k}: нет причины")
        out[i] = (d, ru, r["why"].strip())
    return out


def done(nums):
    idx, prog = load_index(), progress()
    cs = {c["id"]: c for c in sp.cells()}
    for n in nums:
        dec = decisions(n, idx[n - 1]["ids"], cs)
        if n not in prog["done"]:
            prog["done"].append(n)
        c = collections.Counter(d for d, _, _ in dec.values())
        print(f"пакет {n}: правок {len(idx[n - 1]['ids'])}, отклонено {c['-']}, заменено {c['=']}")
    prog["done"].sort()
    with open(os.path.join(D, "progress.json"), "w", encoding="utf-8") as f:
        json.dump(prog, f)
    status()


def status():
    idx, prog = load_index(), progress()
    todo = [b["n"] for b in idx if b["n"] not in prog["done"]]
    print(f"пакетов {len(idx)}, готово {len(prog['done'])}; следующие: {todo[:3]}")


def mech(text, en):
    new = sp.fix_artifacts(text, en)
    if sp.SPACE_NL.search(new) and not sp.SPACE_NL.search(en):
        new = sp.SPACE_NL_SUB.sub("\n", new)
    new, _ = sp.mech_format(new, en)
    return new


STALE_TAG = "тег монолога как в оригинале"


def clean_why(why, text):
    """Drop the stale first-pass note about the monologue tag when the final text keeps the cell's tag."""
    if STALE_TAG not in why or "ｍ" in text:
        return why
    parts = [p.strip() for p in why.split(";") if p.strip() != STALE_TAG]
    return "; ".join(p for p in parts if p) or "правка подтверждена"


def export():
    edits, props, cs, scope = load()
    idx, prog = load_index(), progress()
    missing = [b["n"] for b in idx if b["n"] not in prog["done"]]
    if missing:
        sys.exit(f"не все пакеты проверены: {missing[:10]}")
    dec = {}
    for b in idx:
        dec.update(decisions(b["n"], b["ids"], cs))
    out, journal = [], []
    stat = collections.Counter()
    for e in edits:
        i = e["id"]
        c = cs[i]
        new = qa.unesc(e["proposed_ru"])
        e = dict(e, explanation=clean_why(e["explanation"], new))
        if i not in scope:
            out.append(e)
            journal.append([i, e["category"], "вне объёма", "оставлено", qa.esc(c["ru"]), e["proposed_ru"],
                            "вне объёма повторной проверки; " + e["explanation"]])
            stat["вне объёма"] += 1
            continue
        d, ru, why = dec.get(i, ("+", None, None))
        if d == "+":
            out.append(e)
            journal.append([i, e["category"], "; ".join(scope[i]), "принято", qa.esc(c["ru"]), e["proposed_ru"],
                            why or ("подтверждено: " + e["explanation"])])
            stat["принято"] += 1
        elif d == "=":
            e2 = dict(e, proposed_ru=qa.esc(ru), explanation=why)
            out.append(e2)
            journal.append([i, e["category"], "; ".join(scope[i]), "заменено", qa.esc(c["ru"]), qa.esc(ru), why])
            stat["заменено"] += 1
        else:
            m = mech(c["ru"], c["en"])
            if m != c["ru"]:
                e2 = dict(e, category="формат", proposed_ru=qa.esc(m),
                          explanation="правка отклонена при повторной вычитке; оставлено только механическое "
                                      "форматирование прежнего текста")
                out.append(e2)
                res = qa.esc(m)
            else:
                res = qa.esc(c["ru"])
            journal.append([i, e["category"], "; ".join(scope[i]), "отклонено", qa.esc(c["ru"]), res, why])
            stat["отклонено"] += 1
    sp.write_tsv(OUT, ["category", "file", "id", "en", "current_raw", "proposed_ru", "explanation"],
                 [[e["category"], e["file"], e["id"], e["en"], e["current_raw"], e["proposed_ru"], e["explanation"]]
                  for e in out])
    sp.write_tsv(os.path.join(D, "journal.tsv"),
                 ["id", "category", "scope", "decision", "previous_ru", "final_ru", "reason"], journal)
    with open(os.path.join(D, "summary.json"), "w", encoding="utf-8") as f:
        json.dump({"edits_in": len(edits), "edits_out": len(out), "in_scope": len(scope), **stat}, f,
                  ensure_ascii=False, indent=1)
    print(dict(stat), "правок в story01r:", len(out))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    {"prepare": prepare, "status": status, "export": export}.get(
        sys.argv[1], lambda: done([int(x) for x in sys.argv[2:]]))()
