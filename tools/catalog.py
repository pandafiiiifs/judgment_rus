"""Catalog every text string in db.judge.en.par that can be paired reliably
between the Russian archive (data/) and the original English one (backup/).

A table counts as reliably paired only if:
  * it parses as ARMP in both archives with the supported layout
    (per-entry storage with member info and no array members, or column
    storage), and every entry of each text table is reached by a known column;
  * the whole table tree has the same structure in both archives
    (row/column counts, row and column names, the same set of string cells).
Everything else is listed in catalog/unparsed.tsv with the reason; no guessing.

Outputs (catalog/):
  strings.tsv  file, id, path, kind, status, en, ru, ru_raw
  tables.tsv   one row per archive file with counts and status
  unparsed.tsv files that could not be paired reliably, with reason

Usage:  python -I tools/catalog.py [--ru PATH] [--en PATH] [--out DIR]
"""
import argparse
import collections
import csv
import os
import re
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import armp  # noqa: E402
import rufont  # noqa: E402
from parc import ParArchive  # noqa: E402

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TALK = "en/talk.bin"
IDENT_RE = re.compile(r"^[a-z0-9_\-./:\[\]]*$")   # file names, keys, asset ids


class Unsupported(Exception):
    pass


def esc(s):
    return s.replace("\\", "\\\\").replace("\t", "\\t").replace("\n", "\\n").replace("\r", "\\r")


def check_supported(t):
    if t.storage != 1:
        return
    for c, m in enumerate(t.meta):
        if m[1] < 0:
            continue
        if m[2] or m[3]:
            raise Unsupported(f"array member in column {c} @0x{t.offset:x}")
        if m[0] not in armp.MEMBER_FMT and m[0] not in (armp.MT_STRING, armp.MT_TABLE):
            raise Unsupported(f"unknown member type {m[0]} in column {c} @0x{t.offset:x}")


def labels(names, prefix="#"):
    cnt = collections.Counter(names)
    return [n if n and cnt[n] == 1 else f"{prefix}{i}" for i, n in enumerate(names)]


def walk(t, path=(), idpath=""):
    """Yield ('hdr', path, header) and ('cell', path, id, value) for a table tree."""
    check_supported(t)
    yield ("hdr", path, (t.n_rows, t.n_cols, tuple(t.row_names), tuple(t.col_names), t.storage))
    rl = labels(t.row_names)
    cl = labels(t.col_names)
    seen = set()
    for r in range(t.n_rows):
        for c in range(t.n_cols):
            kind = t.col_kind(c)
            if kind not in ("string", "table"):
                continue
            try:
                v = t.raw(r, c)
            except (struct.error, IndexError, ValueError) as ex:
                raise Unsupported(f"read error at {path + (r, c)}: {ex}")
            seg = f"{rl[r]}:{cl[c]}"
            cid = seg if not idpath else f"{idpath}/{seg}"
            if isinstance(v, armp.ArmpTable):
                yield from walk(v, path + (r, c), cid)
            elif kind == "string":
                seen.add(v)
                yield ("cell", path + (r, c), cid, v)
    # Every non-empty text of this table must be used by a cell we read;
    # otherwise some text column was not recognised and the table is incomplete.
    missing = [x for x in t.texts if x and x not in seen]
    if missing:
        raise Unsupported(f"{len(missing)} text(s) of table @0x{t.offset:x} not reached by known columns")


def load_tree(data):
    if data[:4] != b"armp":
        raise Unsupported("not an ARMP table")
    try:
        main = armp.load(data)
    except NotImplementedError as ex:
        raise Unsupported(str(ex))
    except (struct.error, IndexError, ValueError) as ex:
        raise Unsupported(f"parse error: {ex}")
    hdrs, cells = {}, {}
    try:
        for item in walk(main):
            if item[0] == "hdr":
                hdrs[item[1]] = item[2]
            else:
                cells[item[1]] = (item[2], item[3])
    except NotImplementedError as ex:
        raise Unsupported(f"nested table: {ex}")
    return main, hdrs, cells


def short_id(file, path, cid, main):
    if file == TALK and len(path) == 4:
        return f"{main.row_names[path[0]]}:{path[2]:04d}"
    return cid


def classify(en, ru_raw):
    if not en and not ru_raw:
        return None
    if en == ru_raw and IDENT_RE.match(en):
        return "id"
    return "text"


def status_of(en, ru_raw):
    if en == ru_raw:
        return "identical"
    if not ru_raw:
        return "ru_empty"
    if not en:
        return "en_empty"
    return "translated"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ru", default=os.path.join(PROJECT, "data", "db.judge.en.par"))
    ap.add_argument("--en", default=os.path.join(PROJECT, "backup", "data", "db.judge.en.par"))
    ap.add_argument("--out", default=os.path.join(PROJECT, "catalog"))
    a = ap.parse_args()
    ru, en = ParArchive(a.ru), ParArchive(a.en)
    os.makedirs(a.out, exist_ok=True)
    out = open(sys.stdout.fileno(), "w", encoding="utf-8", closefd=False)

    tables, unparsed = [], []
    sf = open(os.path.join(a.out, "strings.tsv"), "w", encoding="utf-8-sig", newline="")
    sw = csv.writer(sf, delimiter="\t", lineterminator="\n", quoting=csv.QUOTE_MINIMAL)
    sw.writerow(["file", "id", "path", "kind", "status", "en", "ru", "ru_raw"])
    totals = collections.Counter()

    for file in sorted(set(ru.entries) | set(en.entries)):
        if file not in ru.entries or file not in en.entries:
            unparsed.append((file, "есть только в одном архиве"))
            continue
        dr, de = ru.read(file), en.read(file)
        same_bytes = dr == de
        try:
            m_ru, h_ru, c_ru = load_tree(dr)
            m_en, h_en, c_en = load_tree(de)
        except Unsupported as ex:
            unparsed.append((file, str(ex)))
            continue
        if h_ru != h_en:
            diff = next(k for k in sorted(set(h_ru) | set(h_en)) if h_ru.get(k) != h_en.get(k))
            unparsed.append((file, f"структура отличается от английской (таблица {diff or 'верхняя'})"))
            continue
        if c_ru.keys() != c_en.keys():
            unparsed.append((file, "набор строковых ячеек отличается от английского"))
            continue
        cnt = collections.Counter()
        for path in sorted(c_en):
            cid, ve = c_en[path]
            _, vr = c_ru[path]
            try:
                e_txt = (ve or b"").decode("utf-8")
                r_txt = (vr or b"").decode("utf-8")
            except UnicodeDecodeError:
                cnt["bad_utf8"] += 1
                continue
            kind = classify(e_txt, r_txt)
            if kind is None:
                continue
            cnt[kind] += 1
            if kind == "id":
                continue
            st = status_of(e_txt, r_txt)
            cnt[st] += 1
            sw.writerow([file, short_id(file, path, cid, m_en), ".".join(map(str, path)), kind, st,
                         esc(e_txt), esc(rufont.decode(r_txt)), esc(r_txt)])
        tables.append((file, "same_bytes" if same_bytes else "paired", cnt))
        totals.update(cnt)
    sf.close()

    with open(os.path.join(a.out, "tables.tsv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["file", "status", "text", "translated", "identical", "ru_empty", "en_empty", "ids", "bad_utf8"])
        for file, st, c in tables:
            w.writerow([file, st, c["text"], c["translated"], c["identical"], c["ru_empty"], c["en_empty"],
                        c["id"], c["bad_utf8"]])
        for file, reason in unparsed:
            w.writerow([file, "unparsed", "", "", "", "", "", "", ""])
    with open(os.path.join(a.out, "unparsed.tsv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["file", "reason"])
        w.writerows(unparsed)

    with_text = sum(1 for _, _, c in tables if c["text"])
    print(f"Файлов в архиве: {len(set(ru.entries) | set(en.entries))}", file=out)
    print(f"Надёжно сопоставлено таблиц: {len(tables)} (с текстом: {with_text})", file=out)
    print(f"Без надёжного разбора: {len(unparsed)}", file=out)
    print(f"Строк текста: {totals['text']}  переведено: {totals['translated']}  "
          f"совпадает с EN: {totals['identical']}  пусто в RU: {totals['ru_empty']}  "
          f"пусто в EN: {totals['en_empty']}  идентификаторов пропущено: {totals['id']}  "
          f"битый UTF-8: {totals['bad_utf8']}", file=out)
    reasons = collections.Counter(re.sub(r"@0x[0-9a-f]+|column \d+|\(.*\)|\d+", "…", r) for _, r in unparsed)
    for r, n in reasons.most_common():
        print(f"  {n:4}  {r}", file=out)
    out.flush()


if __name__ == "__main__":
    main()
