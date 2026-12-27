"""Translate the remaining readable poker and mahjong manual paragraphs."""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import qa

ROOT = os.path.dirname(os.path.dirname(__file__))
SOURCE = os.path.join(ROOT, "catalog", "strings.tsv")
OUT = os.path.join(ROOT, "edits", "manual_remaining01.tsv")

ACTIONS = """<color=mg_relu_topic>Действия в каждом раунде</color>
　•Ставка: поставить определённое число фишек.
　•Колл: уравнять ставку предыдущего игрока.
•Рейз: повысить ставку.
　•Чек: не делать ставку и передать ход следующему игроку.
　•Фолд: выйти из текущей раздачи.

*Сделать ставку можно, если до вас никто не ставил.
*Сказать «чек» можно, если никто не ставил или все
игроки уравняли большой блайнд."""

ROUND_END = """<color=mg_relu_topic>Переход к следующему раунду</color>
•Все игроки уравняли ставки.
•Все игроки сказали «чек».

После четвёртого раунда игроки вскрывают карты.
Побеждает обладатель сильнейшей комбинации."""

BY_ID = {
    "poker:table/#3:#6": """<symbol=case_file_head>Как проходит игра в «Техасский холдем»

　<symbol=case_file_lower_than>Действия в каждом раунде<symbol=case_file_greater_than>

　　<symbol=case_file_right_arrow>Ставка: поставить определённое число фишек.
　　<symbol=case_file_right_arrow>Колл: уравнять ставку предыдущего игрока.
　　<symbol=case_file_right_arrow>Рейз: повысить ставку.
　　<symbol=case_file_right_arrow>Чек: передать ход без ставки.
　　<symbol=case_file_right_arrow>Фолд: выйти из текущей раздачи.


　<symbol=case_file_subhead>Сделать ставку можно, если до вас никто не ставил.
　<symbol=case_file_subhead>Сказать «чек» можно, если никто не ставил или все уравняли большой блайнд.""",
    "mahjong0:table/#1:#6": """<symbol=case_file_head>Правила маджонга

　<symbol=case_file_lower_than>Основные правила<symbol=case_file_greater_than>

　　<symbol=case_file_subhead>Четыре игрока стараются первыми собрать руку из 14 костей.
　　<symbol=case_file_subhead>Обычно рука состоит из четырёх наборов по три кости и одной пары.
　　<symbol=case_file_subhead>Ценность руки зависит от собранных костей.
　　<symbol=case_file_subhead>Игроки по очереди берут и сбрасывают кости, собирая выигрышную руку.
　　<symbol=case_file_subhead>Некоторые кости можно забрать из сброса соперника.""",
    "poker_omh:table/#2:#6": """В первом раунде каждый получает две закрытые карты. Во втором
раунде открывают три общие карты, в третьем и четвёртом —
четвёртую и пятую общие карты соответственно.

""" + ROUND_END,
    "poker_omh:table/#3:#6": ACTIONS,
    "poker_texas:table/#3:#6": ACTIONS,
    "poker_pine:table/#1:#6": """«Ананасовый холдем» — разновидность покера, где нужно собрать
комбинацию из пяти карт: своих двух и пяти общих.

<color=mg_relu_topic>Как победить</color>•Иметь сильнейшую комбинацию при вскрытии карт.
•Дождаться, пока все остальные игроки сбросят карты.""",
    "poker_pine:table/#2:#6": """В первом раунде каждый получает три закрытые карты. Одну нужно
сбросить, а две оставить.

""" + ROUND_END,
    "poker_pine:table/#3:#6": ACTIONS,
    "poker_yaku:table/#6:#6": """<symbol=case_file_head>Старшая карта

　<symbol=case_file_subhead>Рука, которая не содержит ни одной из предыдущих комбинаций.


<symbol=case_file_head>Правила при равенстве комбинаций

　<symbol=case_file_subhead>1. Побеждает игрок с самой старшей картой.
　<symbol=case_file_subhead>2. Затем сравниваются старшие карты вне комбинации.
　<symbol=case_file_subhead>3. Если достоинства всех карт равны, банк делится поровну.""",
}


def main():
    out = []
    with open(SOURCE, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["file"] != "en/manual.bin" or r["id"] not in BY_ID:
                continue
            out.append({"category": "непереведённое", "file": r["file"],
                        "id": r["id"], "en": r["en"],
                        "current_raw": r["ru_raw"], "proposed_ru": qa.esc(BY_ID[r["id"]].lower()),
                        "explanation": "перевод страницы правил"})
    assert len(out) == len(BY_ID), len(out)
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, delimiter="\t", fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(len(out), "manual cells")


if __name__ == "__main__":
    main()
