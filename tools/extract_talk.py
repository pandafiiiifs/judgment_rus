"""Stage 1: extract talk.bin lines from the original English db.judge.en.par and
from the Russian translation's db.judge.en.par and pair them by identifier.

Identifier = <scene name>:<line index>, where scene name is the row name of the
top-level talk.bin table and line index is the row in that scene's subtable.

Read-only for both archives. Writes results only to --out (default: ./out).

Usage:
    python -I tools/extract_talk.py [--en PATH] [--ru PATH] [--out DIR] [-n 20]
"""
import argparse
import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import armp  # noqa: E402
import rufont  # noqa: E402
from parc import ParArchive  # noqa: E402

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_EN = r"C:\Stark_prog\Steam\steamapps\common\Judgment\runtime\media\data\db.judge.en.par"
DEFAULT_RU = os.path.join(PROJECT, "data", "db.judge.en.par")
TALK_PATH = "en/talk.bin"
TEXT_COL = 3      # string column holding the spoken line
TALKER_COL = 2    # uint16 talker id, used as an alignment sanity check


def load_talk(par_path):
    data = ParArchive(par_path).read(TALK_PATH)
    return armp.load(data)


def scenes(main):
    """Yield (scene_name, subtable) for each scene that has lines."""
    for r in range(main.n_rows):
        sub = main.raw(r, 1)
        if sub is not None:
            yield main.row_names[r], sub


def row_numbers(sub, row):
    """Every non-string column value of a line, for alignment checks."""
    return tuple(sub.raw(row, c) for c in range(sub.n_cols)
                 if sub.meta[c][1] >= 0 and sub.meta[c][0] != armp.MT_STRING)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--en", default=DEFAULT_EN)
    ap.add_argument("--ru", default=DEFAULT_RU)
    ap.add_argument("--out", default=os.path.join(PROJECT, "out"))
    ap.add_argument("-n", type=int, default=20, help="how many pairs to print")
    args = ap.parse_args()

    en_main, ru_main = load_talk(args.en), load_talk(args.ru)
    en_scenes, ru_scenes = dict(scenes(en_main)), dict(scenes(ru_main))

    stats = {"scenes_en": len(en_scenes), "scenes_ru": len(ru_scenes),
             "scenes_only_en": sorted(set(en_scenes) - set(ru_scenes)),
             "scenes_only_ru": sorted(set(ru_scenes) - set(en_scenes)),
             "scenes_row_count_mismatch": [], "lines_total": 0, "lines_with_text": 0,
             "lines_params_mismatch": 0, "lines_empty_ru_only": 0, "lines_empty_en_only": 0,
             "lines_identical_text": 0}
    pairs = []
    for scene, en_sub in en_scenes.items():
        ru_sub = ru_scenes.get(scene)
        if ru_sub is None:
            continue
        if en_sub.n_rows != ru_sub.n_rows:
            stats["scenes_row_count_mismatch"].append([scene, en_sub.n_rows, ru_sub.n_rows])
        for i in range(min(en_sub.n_rows, ru_sub.n_rows)):
            stats["lines_total"] += 1
            en_t = (en_sub.raw(i, TEXT_COL) or b"").decode("utf-8")
            ru_raw = (ru_sub.raw(i, TEXT_COL) or b"").decode("utf-8")
            same_params = row_numbers(en_sub, i) == row_numbers(ru_sub, i)
            if not same_params:
                stats["lines_params_mismatch"] += 1
            if not en_t and not ru_raw:
                continue
            if en_t and not ru_raw:
                stats["lines_empty_ru_only"] += 1
            if ru_raw and not en_t:
                stats["lines_empty_en_only"] += 1
            if en_t == ru_raw:
                stats["lines_identical_text"] += 1
            stats["lines_with_text"] += 1
            pairs.append({
                "id": f"{scene}:{i:04d}",
                "scene": scene,
                "line": i,
                "talker": en_sub.raw(i, TALKER_COL),
                "params_match": same_params,
                "en": en_t,
                "ru_raw": ru_raw,
                "ru": rufont.decode(ru_raw),
            })

    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "talk_pairs.json"), "w", encoding="utf-8") as f:
        json.dump(pairs, f, ensure_ascii=False, indent=1)
    with open(os.path.join(args.out, "talk_pairs.tsv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["id", "talker", "params_match", "en", "ru", "ru_raw"])
        for p in pairs:
            w.writerow([p["id"], p["talker"], int(p["params_match"]),
                        *(p[k].replace("\n", "\\n") for k in ("en", "ru", "ru_raw"))])
    with open(os.path.join(args.out, "talk_match_report.json"), "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=1)

    out = open(sys.stdout.fileno(), "w", encoding="utf-8", closefd=False)
    print(f"Первые {args.n} пар (id | говорящий):", file=out)
    for p in pairs[:args.n]:
        print(f"\n[{p['id']}] talker={p['talker']}{'' if p['params_match'] else '  (!) параметры строки различаются'}", file=out)
        print(f"  EN: {p['en']}", file=out)
        print(f"  RU: {p['ru']}", file=out)
    print("\nСводка сопоставления:", file=out)
    for k, v in stats.items():
        print(f"  {k}: {v if not isinstance(v, list) or len(v) < 10 else f'{len(v)} шт.'}", file=out)
    print(f"\nФайлы: {args.out}", file=out)
    out.flush()


if __name__ == "__main__":
    main()
