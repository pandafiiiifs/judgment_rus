"""Shorten a few UI labels and restore literal game line breaks."""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import qa

ROOT = os.path.dirname(os.path.dirname(__file__))
EDITS = os.path.join(ROOT, "edits")
UI_SOURCE = os.path.join(EDITS, "ui_remaining18.tsv")
UI_OUT = os.path.join(EDITS, "ui_remaining18_final.tsv")
POKER_SOURCE = os.path.join(EDITS, "poker_dialogue18.tsv")
POKER_OUT = os.path.join(EDITS, "poker_dialogue18_final.tsv")

UI_OVERRIDE = {
    ("en/minigame_darts_dart_kind.bin", "dart_veteran:name"): "дротики профи",
    ("en/minigame_hanafuda_string_mainmenu.bin", "attribute_list:text"): "комбинации",
    ("en/play_go_message.bin", "wait_min:text"):
        "чтобы пройти дальше,\nдождитесь завершения установки.\nосталось: ${hour} ч ${min} мин",
    ("en/play_go_message.bin", "wait_f2p:text"):
        "в пробной версии\nпройти дальше нельзя.",
    ("en/play_go_message.bin", "wait_f2p2:text"):
        "этот контент недоступен\nв пробной версии.",
}


def read(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        return reader.fieldnames, list(reader)


def write(path, fields, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, delimiter="\t", fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main():
    fields, rows = read(UI_SOURCE)
    changed = set()
    for row in rows:
        key = row["file"], row["id"]
        if row["file"] == "en/play_go_message.bin":
            old = qa.unesc(row["proposed_ru"])
            new = old.replace("\\n", "\n")
            assert "\\n" not in new
            if new != old:
                changed.add(key)
            row["proposed_ru"] = qa.esc(new)
        if key in UI_OVERRIDE:
            row["proposed_ru"] = qa.esc(UI_OVERRIDE[key])
            changed.add(key)
    assert changed == set(UI_OVERRIDE) | {
        ("en/play_go_message.bin", "wait_min2:text"),
    }, changed
    write(UI_OUT, fields, rows)

    fields, rows = read(POKER_SOURCE)
    count = 0
    for row in rows:
        if (row["file"] == "en/minigame_poker_com_special_3.bin"
                and row["en"] == "No way!"):
            assert row["id"] == "idx4:bluff"
            row["proposed_ru"] = qa.esc("да ну!")
            count += 1
    assert count == 1
    write(POKER_OUT, fields, rows)
    print(len(changed), "UI refinements; 1 poker line shortened")


if __name__ == "__main__":
    main()
