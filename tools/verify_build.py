"""Independent verification of a candidate archive against the Russian base.

  python -I tools/verify_build.py build-global01 edits/a.tsv edits/b.tsv ...

1. Re-extracts the full catalog from both archives (tools/catalog.py logic) and
   compares every record by (file, id): the set of changed records must equal the
   planned edits exactly, each changed record must hold the encoded proposal,
   English text must be unchanged everywhere, the lists of paired/unparsed tables
   must be identical.
2. Every archive entry that is not an edited table must decompress to exactly
   the same bytes as in the base archive.
3. For edited tables, every cell (numbers, pointers to subtables, strings) is
   compared; only planned string cells may differ.
Writes <build>/verify_report.json and prints a summary.
"""
import csv
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import armp  # noqa: E402
import armp_write  # noqa: E402
import check_markup  # noqa: E402
import qa  # noqa: E402
from build_patch import flatten, diff_flat  # noqa: E402
from parc import ParArchive  # noqa: E402

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
csv.field_size_limit(1 << 30)


def load(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    build = os.path.join(PROJECT, sys.argv[1])
    lists = [os.path.join(PROJECT, p) for p in sys.argv[2:]]
    cand_par = os.path.join(build, "data", "db.judge.en.par")
    base_par = os.path.join(PROJECT, "data", "db.judge.en.par")
    work = os.path.join(build, "verify")
    os.makedirs(work, exist_ok=True)
    for name, par in (("base", base_par), ("candidate", cand_par)):
        subprocess.run([sys.executable, "-I", os.path.join(PROJECT, "tools", "catalog.py"), "--ru", par,
                        "--out", os.path.join(work, name)], check=True, stdout=subprocess.DEVNULL)
    planned = {}
    for p in lists:
        for r in load(p):
            planned[(r.get("file") or "en/talk.bin", r["id"])] = (
                qa.unesc(r["proposed_ru"]), r.get("encoding", "rufont").strip() or "rufont")
    a = {(r["file"], r["id"]): r for r in load(os.path.join(work, "base", "strings.tsv"))}
    b = {(r["file"], r["id"]): r for r in load(os.path.join(work, "candidate", "strings.tsv"))}
    res = {"records_base": len(a), "records_candidate": len(b), "same_ids": a.keys() == b.keys()}
    changed = {k for k in a if k in b and a[k]["ru_raw"] != b[k]["ru_raw"]}
    res["changed"] = len(changed)
    res["planned"] = len(planned)
    res["unplanned_changes"] = sorted(map(list, changed - set(planned)))[:50]
    res["planned_not_changed"] = sorted(map(list, set(planned) - changed))[:50]
    res["english_changed"] = sum(1 for k in a if k in b and a[k]["en"] != b[k]["en"])
    wrong = []
    for k in changed & set(planned):
        proposed, encoding = planned[k]
        enc = proposed if encoding == "utf8" else check_markup.roundtrip(proposed)[0]
        if qa.unesc(b[k]["ru_raw"]) != enc:
            wrong.append(list(k))
    res["changed_with_wrong_text"] = wrong[:50]
    ua, ub = load(os.path.join(work, "base", "unparsed.tsv")), load(os.path.join(work, "candidate", "unparsed.tsv"))
    res["unparsed_identical"] = ua == ub
    ta = {r["file"]: r for r in load(os.path.join(work, "base", "tables.tsv"))}
    tb = {r["file"]: r for r in load(os.path.join(work, "candidate", "tables.tsv"))}
    res["table_status_changes"] = [f for f in ta if ta[f]["status"] != tb[f]["status"]
                                   and not (ta[f]["status"] == "same_bytes" and tb[f]["status"] == "paired")]
    # archive entries
    base, cand = ParArchive(base_par), ParArchive(cand_par)
    edited_files = {k[0] for k in planned}
    other_diff = [p for p in base.entries if p not in edited_files and base.read(p) != cand.read(p)]
    res["other_entries_checked"] = len(base.entries) - len(edited_files)
    res["other_entries_different"] = other_diff
    cell_issues = {}
    for f in sorted(edited_files):
        da, db_ = base.read(f), cand.read(f)
        fa, fb = flatten(armp.load(da)), flatten(armp.load(db_))
        planned_paths = set()
        for (ff, ident) in planned:
            if ff == f:
                planned_paths.add(armp_write.resolve(da, f, ident)[0])
        diff = set(diff_flat(fa, fb))
        if diff != planned_paths:
            cell_issues[f] = {"unexpected": len(diff - planned_paths), "missing": len(planned_paths - diff)}
    res["edited_tables"] = len(edited_files)
    res["edited_tables_with_cell_issues"] = cell_issues
    ok = (res["same_ids"] and not res["unplanned_changes"] and not res["planned_not_changed"]
          and not res["english_changed"] and not wrong and res["unparsed_identical"]
          and not res["table_status_changes"] and not other_diff and not cell_issues)
    res["ok"] = ok
    with open(os.path.join(build, "verify_report.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    for k, v in res.items():
        print(f"{k}: {v}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
