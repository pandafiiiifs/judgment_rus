"""Complete side-case recaps, reusing translations for exact duplicate states."""
import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
import qa

ROOT = os.path.dirname(os.path.dirname(__file__))
SOURCE = os.path.join(ROOT, "catalog", "strings.tsv")
TEXT = os.path.join(ROOT, "review", "scenario_recap_rest01.txt")
DONE = os.path.join(ROOT, "edits", "scenario_recap01.tsv")
OUT = os.path.join(ROOT, "edits", "scenario_recap_rest01.tsv")


def main():
    translations = {}
    with open(TEXT, encoding="utf-8-sig") as f:
        for line in f:
            ident, value = line.rstrip("\r\n").split("|", 1)
            assert ident not in translations, ident
            assert not re.search(r"[а-яё][a-z]|[a-z][а-яё]", value), ident
            translations[ident] = qa.unesc(value)
    done = {}
    with open(DONE, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            done[r["id"]] = qa.unesc(r["proposed_ru"])
    rows = []
    with open(SOURCE, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["file"] != "en/scene_scenario_explanation.bin":
                continue
            if r["id"].startswith(("test_", "standard")) or r["id"].endswith(":title"):
                continue
            rows.append(r)
    by_en = {r["en"]: translations[r["id"]] for r in rows if r["id"] in translations}
    by_en.update({r["en"]: done[r["id"]] for r in rows if r["id"] in done})
    out = []
    missing = []
    for r in rows:
        ident = r["id"]
        if ident in done:
            continue
        value = translations.get(ident) or by_en.get(r["en"])
        if value is None:
            missing.append(ident)
            continue
        out.append({"category": "непереведённое", "file": r["file"],
                    "id": ident, "en": r["en"],
                    "current_raw": r["ru_raw"], "proposed_ru": qa.esc(value),
                    "explanation": "перевод описания дела и состояния прогресса"})
    assert not missing, f"untranslated states: {missing}"
    assert len(out) == 145, len(out)
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, delimiter="\t", fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(len(out), "additional scenario recaps")


if __name__ == "__main__":
    main()
