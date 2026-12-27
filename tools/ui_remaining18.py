"""Translate previously untouched player-facing minigame and system text."""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import qa

ROOT = os.path.dirname(os.path.dirname(__file__))
SOURCE = os.path.join(ROOT, "catalog", "strings.tsv")
OUT = os.path.join(ROOT, "edits", "ui_remaining18.tsv")

TARGET = {
    "en/minigame_darts_dart_kind.bin": {
        "Beginner Darts": "дротики для новичков", "Standard Darts": "обычные дротики",
        "Premier Darts": "профессиональные дротики", "Miracle Darts": "чудо-дротики",
    },
    "en/minigame_decorating_office_message.bin": {
        "Select an item to place.": "выберите предмет для размещения.",
        "Quit?": "выйти?", "You have no items to place...": "нет предметов для размещения...",
        "You cannot place any more items.": "больше предметов разместить нельзя.",
    },
    "en/minigame_hanafuda_string_mainmenu.bin": {
        "Start Game": "начать игру", "Change Settings": "изменить настройки",
        "View Rules": "правила", "View Hands": "посмотреть комбинации",
        "Check Settings": "проверить настройки", "Close": "закрыть",
    },
    "en/minigame_mahjong_string_agari.bin": {
        "Sacred Discard": "фуритэн", "Foul": "нарушение",
        "Illegal Riichi": "недопустимый риичи", "Four Kan Draw": "ничья: четыре кана",
        "Four Riichi Draw": "ничья: четыре риичи", "Triple Ron": "тройной рон",
        "Wind Discard Draw": "ничья: четыре ветра", "Nine Terminal Draw": "ничья: девять терминалов",
    },
    "en/minigame_mahjong_string_command.bin": {
        "Pon": "пон", "Chi": "чи", "Kan": "кан", "Tsumo": "цумо",
        "Ron": "рон", "Riichi": "риичи", "Open Riichi": "открытый риичи",
    },
    "en/minigame_mahjong_string_mainmenu.bin": {
        "Start Game": "начать игру", "Start Ranked Match": "рейтинговый матч",
        "Quit Game": "выйти из игры", "Change Rules": "изменить правила",
        "Mahjong Basics": "основы маджонга", "View Rankings": "посмотреть рейтинг",
    },
    "en/minigame_mahjong_string_mangan.bin": {
        "Mangan": "манган", "Haneman": "ханэман", "Baiman": "байман",
        "Sanbaiman": "санбайман", "Yakuman": "якуман",
        "Exhaustive Draw": "ничья: стена исчерпана",
        "Four Riichi Draw": "ничья: четыре риичи", "Triple Ron": "тройной рон",
        "Wind Discard Draw": "ничья: четыре ветра", "Nine Terminal Draw": "ничья: девять терминалов",
    },
    "en/minigame_mahjong_string_setting.bin": {
        "Game Style": "стиль игры", "Kuitan": "куитан",
        "Two Han Minimum": "минимум два хана", "Red Dora": "красная дора",
    },
    "en/minigame_mahjong_string_yakuman.bin": {
        "Yakuman": "якуман", "Double Yakuman": "двойной якуман",
        "Triple Yakuman": "тройной якуман", "4x Yakuman": "якуман x4",
        "5x Yakuman": "якуман x5", "6x Yakuman": "якуман x6",
        "7x Yakuman": "якуман x7",
    },
    "en/minigame_photo_shooting_mission_message.bin": {
        "You haven't fulfilled all the conditions yet.": "вы ещё не выполнили все условия.",
    },
    "en/minigame_rail_shooter_telop_text.bin": {
        "It was not long before the virus completely overwhelmed Kamurocho.":
            "вскоре вирус охватил весь камурочо.",
        "In order to end this disaster, the government called for an aerial saturation bombing to end the undead outbreak and exterminate the virus once and for all.":
            "чтобы остановить эпидемию и уничтожить нежить, власти решили подвергнуть город массированной бомбардировке с воздуха.",
        "However, there are still some survivors left in Kamurocho...":
            "но в камурочо ещё остались выжившие...",
        "But only a few scant hours remain until the bombing commences.":
            "до начала бомбардировки остаются считаные часы.",
        "Will you make it out of Kamurocho alive? Or die along with it?":
            "сумеешь выбраться из камурочо живым? или погибнешь вместе с городом?",
    },
    "en/play_go_message.bin": {
        "Installation must complete to\\nproceed beyond this point.\\nTime remaining: ${hour} hour(s), ${min} minute(s)":
            "чтобы пройти дальше, дождитесь завершения установки.\\nосталось: ${hour} ч ${min} мин",
        "Installation complete.": "установка завершена.",
        "Installation must complete to proceed.\\nTime remaining: ${hour} hour(s), ${min} minute(s)":
            "чтобы продолжить, дождитесь завершения установки.\\nосталось: ${hour} ч ${min} мин",
        "You cannot proceed beyond\\nthis point in the trial version.":
            "в пробной версии пройти дальше нельзя.",
        "This content is not available\\nin the trial version.":
            "этот контент недоступен в пробной версии.",
        "This area is available in the full game.": "эта область доступна в полной игре.",
        "This is available in the full game.": "это доступно в полной игре.",
    },
    "en/reward_judge_clear_achievement.bin": {
        "Legend Difficulty": "сложность «легенда»", "Unlocked": "открыто",
        "Premium Adventure": "премиальное приключение",
        "Premium New Game Plus": "новая игра +", "Acquired": "получено",
    },
    "en/gamer_stat.bin": {
        "Furthest Chapter Played": "последняя достигнутая глава",
        "Chapter ${chapter_number}": "глава ${chapter_number}",
        "Enemies Defeated": "побеждено врагов",
        "No. of KamuroGo Missions": "заданий kamurogo",
    },
    "en/talk_select_random_ls.bin": {
        "Blue Mountain": "блю маунтин", "Jamaican": "ямайский",
        "Mocha": "мокко", "Blended Coffee": "кофейный купаж",
        "Kona": "кона", "Toraja": "тораджа",
        "Guatemalan": "гватемальский", "Java Robusta": "яванская робуста",
    },
    "en/minigame_rail_shooter_text.bin": {"SCORE x ": "счёт x "},
}


def main():
    out = []
    seen = {name: set() for name in TARGET}
    with open(SOURCE, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            translations = TARGET.get(r["file"])
            if not translations or r["en"] not in translations:
                continue
            new = translations[r["en"]]
            seen[r["file"]].add(r["en"])
            out.append({"category": "меню и подсказки", "file": r["file"],
                        "id": r["id"], "en": r["en"], "current_raw": r["ru_raw"],
                        "proposed_ru": qa.esc(new),
                        "explanation": "ранее непереведённая игровая строка"})
    assert all(seen[k] == set(v) for k, v in TARGET.items()), {k: set(v) - seen[k] for k, v in TARGET.items()}
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, delimiter="\t", fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(len(out), "remaining minigame and system labels")


if __name__ == "__main__":
    main()
