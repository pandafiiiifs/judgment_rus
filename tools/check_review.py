"""Validate proposal files in review/ against the catalog and the game encoding.

For every row (columns: file, id, proposed_ru; optional current_ru) it checks:
  * the id exists in catalog/strings.tsv and current_ru still matches the archive;
  * encoding round trip: readable -> game encoding -> readable is lossless and
    only uses characters the font can draw (or that the current line already uses);
  * markup: no broken/unclosed tags, same tags as the current line;
  * line breaks: same number of "\\n" as the current line (warning only);
  * size: whether the encoded string fits in place of the old one
    (the current build tool can only write edits that are not longer).

Writes review/<name>_check.tsv next to each checked file; never modifies inputs.
Usage:  python -I tools/check_review.py review/dialogue_proposals.tsv [...]
"""
import ast
import collections
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_markup  # noqa: E402
import qa  # noqa: E402

csv.field_size_limit(1 << 30)


def check_file(path, catalog):
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    results = []
    for r in rows:
        key = (r["file"], r["id"])
        src = catalog.get(key)
        errors, warns = [], []
        prop = qa.unesc(r["proposed_ru"])
        enc, rt = check_markup.roundtrip(prop)
        if src is None:
            errors.append("ID не найден в каталоге")
            cur_raw, en = "", ""
        else:
            cur_raw, en = src["ru_raw"], src["en"]
            if "current_ru" in r and qa.unesc(r["current_ru"]) != src["ru"]:
                errors.append("current_ru не совпадает с архивом")
        # characters already present in the current line (e.g. the original's full-width m) are fine
        rt = [p for p in rt if not (p.startswith("символы") and
                                    all(ch in cur_raw for ch in ast.literal_eval(p.split(": ", 1)[1])))]
        errors += rt
        tag_probs = check_markup.parse_tags(qa.norm_tags(enc))[1]
        if tag_probs:
            errors.append("теги: " + "; ".join(tag_probs))
        if src is not None:
            cur_tags = sorted(check_markup.TAG_RE.findall(qa.norm_tags(cur_raw)))
            new_tags = sorted(check_markup.TAG_RE.findall(qa.norm_tags(enc)))
            cur_ok = not check_markup.parse_tags(qa.norm_tags(cur_raw))[1]
            if cur_ok and cur_tags != new_tags:
                errors.append("набор тегов изменился")
            if cur_raw.count("\n") != enc.count("\n"):
                warns.append(f"переносов строки: было {cur_raw.count(chr(10))}, стало {enc.count(chr(10))}")
            if enc == cur_raw:
                warns.append("предложение совпадает с текущим текстом")
        nb, ob = len(enc.encode("utf-8")), len(cur_raw.encode("utf-8"))
        results.append({**r, "encoded": enc, "bytes_old": ob, "bytes_new": nb,
                        "fits_in_place": int(nb <= ob), "ok": int(not errors),
                        "errors": "; ".join(errors), "warnings": "; ".join(warns)})
    out_path = os.path.splitext(path)[0] + "_check.tsv"
    cols = ["file", "id", "ok", "fits_in_place", "bytes_old", "bytes_new", "errors", "warnings", "encoded"]
    with open(out_path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(cols)
        for x in results:
            w.writerow([qa.esc(str(x[c])) for c in cols])
    return results, out_path


def main():
    paths = sys.argv[1:]
    if not paths:
        sys.exit(__doc__)
    catalog = {(r["file"], r["id"]): r for r in qa.load()}
    out = open(sys.stdout.fileno(), "w", encoding="utf-8", closefd=False)
    bad_total = 0
    for p in paths:
        res, outp = check_file(p, catalog)
        bad = [x for x in res if not x["ok"]]
        bad_total += len(bad)
        c = collections.Counter
        print(f"{p}: {len(res)} строк, без ошибок {len(res) - len(bad)}, с ошибками {len(bad)}, "
              f"влезают на место {sum(x['fits_in_place'] for x in res)}, "
              f"с предупреждениями {sum(1 for x in res if x['warnings'])} -> {outp}", file=out)
        for x in bad:
            print(f"  ОШИБКА {x['id']}: {x['errors']}", file=out)
        for msg, n in c(w for x in res for w in x["warnings"].split("; ") if w).most_common():
            print(f"  предупреждение ×{n}: {msg}", file=out)
    out.flush()
    sys.exit(1 if bad_total else 0)


if __name__ == "__main__":
    main()
