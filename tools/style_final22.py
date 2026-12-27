"""Curated, source-checked corrections after remaining21 QA."""

import csv
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "catalog" / "strings.tsv"
OUT = ROOT / "edits" / "style_final22.tsv"

# (table, id): (replacement, reason)
CHANGES = {
    ("en/character_npc_popup_text.bin", "kamuro_night_man_young_solo_02:text"): (
        "я видел, как мистер «попробуй ударь меня» покупал порножурнал.",
        "имя персонажа ошибочно переведено как действие",
    ),
    ("en/character_npc_popup_text.bin", "vr_salon_man_03:text"): (
        "коро-нян осознаёт себя? вот это было бы нечто.",
        "intense здесь означает удивление, а не напряжённость",
    ),
    ("en/character_npc_popup_text.bin", "mahjongg_man_03:text"): (
        "зачем вообще играть ради такой дешёвой комбинации?",
        "hand в маджонге означает комбинацию, не раздачу",
    ),
    ("en/mission_mission_kind.bin", "judge_m_BTL01_0040:mission_info"): (
        "он один из немногих, кто знает, что произошло на самом деле. я добьюсь разговора с ним любым способом.",
        "one way or another выражает решимость поговорить",
    ),
    ("en/mission_mission_kind.bin", "judge_m_BTL06_0020:mission_info"): (
        "как он посмел ударить женщину!? он получит от меня за нас обоих!",
        "убрана буквальная калька going to",
    ),
    ("en/mission_mission_kind.bin", "judge_m_BTL09_0030:mission_info"): (
        "попался, шоно! теперь ты всё расскажешь!",
        "угроза ошибочно передана как намерение собеседника",
    ),
    ("en/mission_mission_kind.bin", "judge_m_BTL13_0010:mission_info"): (
        "на нас напали у всех на виду... похоже, они уже в отчаянии.",
        "out in the open означает открытое нападение",
    ),
    ("en/mission_mission_kind.bin", "judge_m_M07_01200:mission_info"): (
        "фух, пронесло. я чуть не начал с ней заигрывать. мафую, надо отдать тебе должное: возможно, из тебя и самой вышел бы детектив. ладно, пора проверить эти документы.",
        "исправлен неверный род рассказчика и кальки идиом",
    ),
    ("en/mission_mission_kind.bin", "judge_m_M05_01300:mission_info"): (
        "наш клиент, окубо-кун, по-прежнему утверждает, что невиновен, поэтому нужно всё тщательно проверить. начну с комнаты жертвы, ваку-сана.",
        "исправлена калька going to be thorough",
    ),
    ("en/mission_mission_kind.bin", "judge_m_M07_02700:mission_info"): (
        "значит, саори и мафую были близки? ладно, пора заняться причёской и макияжем. загляну в салон на улице сёва.",
        "устранена калька и неверное обращение к себе во втором лице",
    ),
    ("en/mission_mission_kind.bin", "judge_m_M12_01900:mission_info"): (
        "лучшего от саори-сан и желать нельзя. как бы уговорить её работать со мной...? ладно, сугиура и остальные ждут в бейсбольном центре.",
        "batting cages в других строках переведено как бейсбольный центр",
    ),
    ("en/mission_mission_kind.bin", "judge_m_M12_02400:mission_info"): (
        "вот как можно довести директора до жалкого нытья. надо задать ему все вопросы, пока нас не прервали.",
        "директор ADDC ошибочно назван режиссёром",
    ),
    ("en/mission_mission_kind.bin", "judge_m_M12_02940:mission_info"): (
        "лаборатория шоно... с чего бы ей быть в камурочо? ишимацу наверняка знает, где она. подкараулю его у башни тысячелетия.",
        "stake out означает караулить человека, не заниматься башней",
    ),
    ("en/mission_mission_kind.bin", "judge_sid_A50_BTL020:mission_info"): (
        "ого, какой он здоровяк! надо быть осторожнее!",
        "buff означает крепкое телосложение, watch it — осторожность",
    ),
    ("en/mission_mission_kind.bin", "judge_sid_A32_BTL010:mission_info"): (
        "ребята, меня здесь не одолеть.",
        "going down в контексте боя означает потерпеть поражение",
    ),
    ("en/mission_mission_kind.bin", "judge_sid_A17_BTL010:mission_info"): (
        "не верится, что он меня провёл!",
        "краткая естественная передача обмана",
    ),
    ("en/talk.bin", "judge_friend_g04:1453"): (
        "почему бы нам не сходить в бейсбольный центр? мне бы не помешало немного размяться.",
        "batting cages ошибочно переведено как тир",
    ),
}


def main():
    found = {}
    with SOURCE.open(encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file, delimiter="\t"):
            key = (row["file"], row["id"])
            if key in CHANGES:
                if key in found:
                    raise ValueError(f"Duplicate source id: {key}")
                found[key] = row
    if found.keys() != CHANGES.keys():
        raise ValueError(f"Missing IDs: {CHANGES.keys() - found.keys()}")
    with OUT.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, delimiter="\t", lineterminator="\n")
        writer.writerow(["category", "file", "id", "en", "current_raw", "proposed_ru", "explanation"])
        for key, (replacement, reason) in CHANGES.items():
            row = found[key]
            writer.writerow(["вычитка", *key, row["en"], row["ru_raw"], replacement, reason])
    print(f"Wrote {len(found)} edits: {OUT}")


if __name__ == "__main__":
    main()
