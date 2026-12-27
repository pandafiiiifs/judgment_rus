"""Write review/qa_report.md from catalog/ and review/ results.

Usage:  python -I tools/qa_report.py
"""
import collections
import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qa  # noqa: E402

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = os.path.join(PROJECT, "review")
C = os.path.join(PROJECT, "catalog")
csv.field_size_limit(1 << 30)


def read(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def main():
    tables = read(os.path.join(C, "tables.tsv"))
    unparsed = read(os.path.join(C, "unparsed.tsv"))
    qt = read(os.path.join(R, "qa_tables.tsv"))
    issues = read(os.path.join(R, "qa_issues.tsv"))
    gloss = read(os.path.join(R, "glossary.tsv"))
    props = read(os.path.join(R, "dialogue_proposals.tsv"))
    pchk = {(x["file"], x["id"]): x for x in read(os.path.join(R, "dialogue_proposals_check.tsv"))}

    paired = [t for t in tables if t["status"] != "unparsed"]
    n_text = sum(int(t["text"] or 0) for t in paired)
    n_tr = sum(int(t["translated"] or 0) for t in paired)
    def reason_kind(r):
        if "not reached" in r:
            return "в таблице есть тексты, до которых не доходит ни один распознанный столбец (неизвестный тип столбца)"
        if r.startswith("array member"):
            return "столбцы-массивы (формат не разобран)"
        if r.startswith("parse error"):
            return "ошибка разбора заголовка (другой вариант формата)"
        return re.sub(r"\d+|@0x[0-9a-f]+", "…", r)
    reasons = collections.Counter(reason_kind(u["reason"]) for u in unparsed)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from parc import ParArchive
    ru = ParArchive(os.path.join(PROJECT, "data", "db.judge.en.par"))
    en = ParArchive(os.path.join(PROJECT, "backup", "data", "db.judge.en.par"))
    differ = [u["file"] for u in unparsed if ru.read(u["file"]) != en.read(u["file"])]
    cat = collections.Counter(i["category"] for i in issues)
    L = []
    w = L.append
    w("# Проверка русского перевода Judgment — этап 1\n")
    w("Сводка по каталогу строк `db.judge.en.par` (русификатор из `data/` против английского оригинала из `backup/data/`).\n")
    w("## Охват\n")
    w(f"- Файлов в архиве: {len(tables)}")
    w(f"- Надёжно сопоставлено таблиц: **{len(paired)}**, из них с текстом: {sum(1 for t in paired if int(t['text'] or 0))}")
    w(f"- Без надёжного разбора: **{len(unparsed)}** (список: `catalog/unparsed.tsv`). "
      + ("Все они байт в байт совпадают с английскими, то есть русского текста в них нет."
         if not differ else f"Отличаются от английских (там есть перевод, который не попал в каталог): {', '.join(differ)}"))
    for r, n in reasons.most_common():
        w(f"  - {n} — {r}")
    w(f"- Строк текста в каталоге: **{n_text}**, переведено: **{n_tr}**, совпадает с английским: {n_text - n_tr}\n")

    w("## Переведённые таблицы\n")
    w("| таблица | строк | переведено | совпадает с EN |")
    w("|---|---:|---:|---:|")
    for t in sorted((t for t in qt if t["fully_untranslated"] == "0"), key=lambda t: -int(t["text"])):
        w(f"| `{t['file']}` | {t['text']} | {t['translated']} | {t['identical']} |")
    vis = sorted((t for t in qt if t["fully_untranslated"] == "1" and int(t["looks_player_facing"]) >= 10),
                 key=lambda t: -int(t["looks_player_facing"]))
    w(f"\n## Таблицы без перевода, похожие на текст для игрока ({len(vis)})\n")
    w("Русификатор их не трогал. Английский текст в них выводится изменённым шрифтом, поэтому заглавные латинские "
      "буквы, скорее всего, отобразятся кириллицей (например, «Rib-eye Steak» → «яib-eye чteak»). В игре не проверялось.\n")
    w("| таблица | строк похожих на текст / всего |")
    w("|---|---:|")
    for t in vis[:30]:
        w(f"| `{t['file']}` | {t['looks_player_facing']} / {t['text']} |")
    if len(vis) > 30:
        w(f"| … ещё {len(vis) - 30} | |")

    w("\n## Найденные проблемы (`review/qa_issues.tsv`, с контекстом ±2 реплики)\n")
    desc = {
        "непереведено": "строки без перевода в переведённых таблицах и английские фразы внутри перевода",
        "теги": "повреждённые или незакрытые теги, которых нет в оригинале",
        "теги-расхождение": "набор тегов отличается от оригинала (часто это теги для клавиатуры — проверить)",
        "символы": "символы, которых может не быть в шрифте (–, неразрывный пробел, «һ» и т. п.)",
        "имена": "написание имени или термина расходится со словарём",
        "повтор": "удвоенные слова и одинаковый перевод разных реплик",
        "стиль": "кальки с английского и тяжеловесные конструкции (кандидаты, не обязательно ошибки)",
        "длина": "перевод намного короче или длиннее оригинала",
        "пунктуация": "потерян знак вопроса или восклицания",
        "формат": "пробел до или после переноса строки",
    }
    w("| категория | строк | что это |")
    w("|---|---:|---|")
    for k in desc:
        w(f"| {k} | {cat[k]} | {desc[k]} |")
    tags = [i for i in issues if i["category"] == "теги"]
    w("\nПовреждённые теги:\n")
    for i in tags:
        w(f"- `{i['file']}` `{i['id']}` — {i['detail']}")

    dec = [g for g in gloss if g["status"] == "нужно решение"]
    w(f"\n## Словарь (`review/glossary.tsv`): {len(gloss)} записей, нужно решение по {len(dec)}\n")
    w("Перевод смешивает две системы транскрипции (Поливанова: «си», «ти», «дз»; бытовую: «ши», «чи», «дж») "
      "и окончания «-е»/«-э». Предпочтительный вариант в словаре — просто самый частый; где частоты близки, выбор за редактором.\n")
    w("| термин | варианты (сколько раз) |")
    w("|---|---|")
    for g in dec:
        w(f"| {g['en']} | {g['variants_counts']} |")

    ok = sum(1 for p in props if pchk.get((p["file"], p["id"]), {}).get("ok") == "1")
    fit = sum(1 for p in props if pchk.get((p["file"], p["id"]), {}).get("fits_in_place") == "1")
    pc = collections.Counter(p["category"] for p in props)
    w(f"\n## Предложения по диалогам (`review/dialogue_proposals.tsv`): {len(props)}\n")
    w(f"- Проходят проверку кодирования и разметки: {ok} из {len(props)} (`review/dialogue_proposals_check.tsv`)")
    w(f"- Помещаются на место старой строки: {fit}; длиннее старой: {len(props) - fit} — их текущий сборщик "
      f"записать не сможет, понадобится пересборка таблицы текстов")
    w("- По категориям: " + ", ".join(f"{k} {v}" for k, v in pc.most_common()))
    w("- В сборку они не входят. В сборку по-прежнему идут только `edits/review.tsv` (2 правки диалогов) "
      "и `edits/pause_others.tsv` (8 строк меню).\n")
    with open(os.path.join(R, "qa_report.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print("review/qa_report.md")


if __name__ == "__main__":
    main()
