"""Summary report for a global candidate: review/<name>_report.md

  python -I tools/global_report.py build-global01
"""
import collections
import csv
import json
import os
import sys

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
csv.field_size_limit(1 << 30)


def rows(p):
    with open(os.path.join(PROJECT, p), encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def main():
    name = sys.argv[1]
    b = os.path.join(PROJECT, name)
    rep = json.load(open(os.path.join(b, "build_report.json"), encoding="utf-8"))
    ver = json.load(open(os.path.join(b, "verify_report.json"), encoding="utf-8"))
    fixes = rows("edits/global01_fixes.tsv")
    ui = rows("edits/global01_ui.tsv")
    pend = rows("review/style_pending.tsv")
    tables = rows("review/global01_tables.tsv")
    src = rows("review/ui_source.tsv")
    L = [f"# {name}: результат", ""]
    L += ["## Что изменено", "",
          "| категория | ячеек | откуда |", "|---|---:|---|",
          f"| прежние утверждённые правки диалогов | 2 | edits/review.tsv |",
          f"| строки меню паузы | 8 | edits/pause_others.tsv |",
          f"| первая партия диалогов | 11 | edits/batch01.tsv |"]
    for cat, n in collections.Counter(r["category"] for r in fixes).most_common():
        L.append(f"| {cat} (подтверждено оригиналом) | {n} | edits/global01_fixes.tsv |")
    L.append(f"| перевод непереведённых таблиц интерфейса | {len(ui)} (уникальных строк: {len({r['explanation'] for r in ui})}) | edits/global01_ui.tsv |")
    L.append(f"| **всего** | **{len(rep['edits'])}** | |")
    L += ["", "## Проверки", "",
          f"- изменённых записей в повторно извлечённом каталоге: {ver['changed']} при запланированных {ver['planned']}; "
          f"незапланированных изменений: {len(ver['unplanned_changes'])}; английский текст изменён: {ver['english_changed']}",
          f"- остальные файлы архива: {ver['other_entries_checked']} проверено, отличаются: {len(ver['other_entries_different'])}",
          f"- изменённые таблицы: {ver['edited_tables']}, ячеек вне плана: {len(ver['edited_tables_with_cell_issues'])}",
          f"- список неразобранных таблиц не изменился: {ver['unparsed_identical']}",
          f"- предупреждений о длине строк: {len(rep['warnings'])} (список — build_report.json → warnings)",
          f"- таблицы, перенесённые в конец архива (выросли): {len(rep['steps'][2]['tables_moved_to_end'])}",
          ""]
    L += ["## Таблицы из отчёта о непереведённом тексте", "",
          "| таблица | статус | почему / что переведено |", "|---|---|---|"]
    for t in tables:
        L.append(f"| `{t['file']}` | {t['status']} | {t['reason_or_scope']} |")
    L += ["", "## Осталось на вычитку", "",
          f"- стилистические предложения по диалогам: {len(pend)} (review/style_pending.tsv)",
          f"- строки интерфейса без перевода в этой партии: {sum(1 for r in rows('review/ui_proposals.tsv') if r['status'] != 'в сборке')} "
          "(только подстановки вида ${rank})",
          "- спорные написания имён: 21 запись словаря со статусом «нужно решение» (review/glossary.tsv)", ""]
    out = os.path.join(PROJECT, "review", f"{name.replace('build-', '')}_report.md")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print(out)


if __name__ == "__main__":
    main()
