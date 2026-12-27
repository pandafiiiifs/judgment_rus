"""Untranslated player-facing tables: which columns are translated, which are not.

  python -I tools/ui_tables.py dump      -> review/ui_source.tsv (numbered unique English strings)
  python -I tools/ui_tables.py apply     -> review/ui_proposals.tsv (every proposal with id and English)
                                            edits/global01_ui.tsv     (proposals that go into the build)

Translations are read from review/ui_translations_src.tsv (columns: num, ru), keyed
by the number of the unique English string in ui_source.tsv, so every cell with the
same English text in the same table gets the same Russian text.
"""
import csv
import collections
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qa  # noqa: E402

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = os.path.join(PROJECT, "review")
SRC = os.path.join(R, "ui_source.tsv")
TR = os.path.join(R, "ui_translations_src.tsv")
csv.field_size_limit(1 << 30)

# file -> columns that hold text shown to the player (last label of the catalog id)
TRANSLATE = {
    "en/pause_others.bin": ["name", "explanation"],
    "en/message_dialog.bin": ["name"],
    "en/talk_system_msg.bin": ["msg_system"],
    "en/tips.bin": ["short_caption"],
    "en/help.bin": ["title"],
    "en/controller_guide.bin": ["message", "#2", "#6"],
    "en/input_action.bin": ["name"],
    "en/input_game_state.bin": ["name"],
    "en/map_icon.bin": ["name"],
    "en/position_stage_warp.bin": ["name"],
    "en/save_data_detail.bin": ["text_for_en"],
    "en/pause_complete_profile.bin": ["name"],
    "en/continue_info_tips_condition.bin": ["#1", "#2"],
    "en/trophy.bin": ["title", "detail"],
    "en/title_movie.bin": ["title"],
    "en/title_movie_chapter.bin": ["name"],
    "en/talk_category_title.bin": ["msg_title"],
    "en/side_case_side_case_request.bin": ["title", "detail", "condition_message", "condition_message2", "condition_message3"],
    "en/talk_question_text.bin": ["message"],
    "en/talk_popup_popup.bin": ["talk1", "talk2", "talk3", "talk4"],
    "en/reward_delivery_box.bin": ["message"],
    "en/drone_message.bin": ["text"],
    "en/drone_course.bin": ["text", "tips"],
    "en/minigame_oichokabu_string_oichokabu.bin": ["text"],
    "en/minigame_mahjong_string_common.bin": ["text"],
    "en/minigame_mahjong_string_yaku.bin": ["text"],
    "en/minigame_sugoroku_sugoroku_random_slot_item.bin": ["message"],
    "en/minigame_sugoroku_sugoroku_event_rule.bin": ["mission_message"],
    "en/minigame_photo_shooting_mission_mission_data.bin": ["mission_title", "mission_subtitle"],
    "en/minigame_cabaret_island_coordinate_makeup_category.bin": ["name", "explanation", "color_explanation"],
    "en/minigame_cabaret_island_coordinate_accessory_category.bin": ["name", "explanation", "color_explanation"],
}
# not translated in this build, with the reason (shown in the report)
NOT_NOW = {
    "en/scene_scenario_explanation.bin": "пересказы глав и дел (13,8 тыс. знаков прозы) — следующая партия",
    "en/pause_crowdfunding.bin": "тексты краудфандинга (10,3 тыс. знаков прозы) — следующая партия",
    "en/minigame_batting_center_course.bin": "описания курсов бэттинг-центра — следующая партия",
    "en/talk_talker.bin": "имена говорящих: в переведённых таблицах имена людей оставлены английскими (pause_message), "
                          "вероятно, табличка имени выводится неизменённым шрифтом — сначала проверить в игре",
    "en/character_friend_list.bin": "имена и описания знакомых в одной таблице; имена — тот же вопрос шрифта, что у talk_talker",
    "en/pause_message_person.bin": "имена контактов телефона: в переведённой pause_message имена оставлены английскими",
    "en/minigame_chase_mission.bin": "только имена целей погони — вопрос шрифта для имён",
    "en/minigame_stalking_mission.bin": "только имена целей слежки — вопрос шрифта для имён",
    "en/complete_checklist.bin": "имена бойцов Virtua Fighter и названия игр — собственные имена, оставлены",
    "en/pause_license.bin": "лицензионные тексты и названия библиотек — юридический текст, оставлен на английском",
    "en/qsearch_search.bin": "поисковые запросы, вероятно, сравниваются с вводом — техническое поле",
    "en/qsearch_result.bin": "лента соцсети с @никами (регистр ников важен) — отложено, нужна отдельная вычитка",
    "en/drone_parts.bin": "338 названий и описаний деталей — отложено на следующую партию (объём)",
    "en/minigame_mahjong_string_npc.bin": "283 реплики соперников в маджонге — отложено на следующую партию (объём)",
    "en/minigame_hanafuda_string_hanafuda.bin": "имена соперников и интерфейс ханафуды вперемешку — отложено (нужна разметка полей)",
    "en/minigame_shogi_shogi.bin": "тексты сёги и пути к файлам в одной таблице; текст дублирует shogi_menu — отложено",
    "en/minigame_shogi_menu.bin": "имена реальных профессионалов сёги и тексты — отложено вместе с shogi_shogi",
    "en/asset_asset_name_judge.bin": "139 названий предметов-оружия — отложено на следующую партию (объём)",
    "en/verification_survey_3d.bin": "153 названия точек осмотра — отложено на следующую партию (объём)",
    "en/verification_survey.bin": "тестовые строки вперемешку с точками осмотра — отложено вместе с verification_survey_3d",
    "en/minigame_cabaret_island_coordinate_dress.bin": "названия и описания платьев — отложено (объём, мода)",
    "en/minigame_cabaret_island_coordinate_hair_style.bin": "причёски — отложено вместе с другими нарядами",
    "en/minigame_cabaret_island_coordinate_accessory_bracelet.bin": "аксессуары — отложено вместе с другими нарядами",
    "en/minigame_cabaret_island_coordinate_accessory_glasses.bin": "аксессуары — отложено вместе с другими нарядами",
}
# columns explicitly left as they are inside translated tables
TECHNICAL = {"name_id", "desc_id", "profile_name", "data_path", "value_format", "text_for_ja", "text_for_fr",
             "text_for_es", "text_for_de", "text_for_it", "#4", "time", "range", "find_string"}
SKIP_RE = re.compile(r"(?i)\btest\b|^test_|^\s*$|^[\W\d_]*$|\(title\)|\(main text\)|^chapter \(")


def column_of(ident):
    return ident.split("/")[-1].rsplit(":", 1)[1]


def candidates():
    rows = qa.load()
    out = collections.OrderedDict()
    for r in rows:
        f = r["file"]
        if f not in TRANSLATE or r["status"] != "identical":
            continue
        col = column_of(r["id"])
        if col not in TRANSLATE[f]:
            continue
        en = r["en"]
        if SKIP_RE.search(qa.plain(en).strip()) or not re.search(r"[A-Za-z]{2}", qa.plain(en)):
            continue
        if f == "en/pause_others.bin" and r["id"].split(":")[0] in ("return_to_title", "audio_language", "key_config", "quit_game"):
            continue                       # already approved in edits/pause_others.tsv
        out.setdefault((f, en), []).append(r)
    return out


def dump():
    cands = candidates()
    with open(SRC, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["num", "file", "columns", "cells", "en"])
        for n, ((f, en), rs) in enumerate(cands.items(), 1):
            w.writerow([n, f, ",".join(sorted({column_of(r["id"]) for r in rs})), len(rs), qa.esc(en)])
    print(f"{len(cands)} unique strings, {sum(len(v) for v in cands.values())} cells -> {SRC}")


def apply():
    src = {int(r["num"]): r for r in csv.DictReader(open(SRC, encoding="utf-8-sig"), delimiter="\t")}
    tr = {}
    parts = sorted(os.path.join(R, f) for f in os.listdir(R) if re.fullmatch(r"ui_translations_src(_\d+)?\.tsv", f))
    for part in parts:
        for r in csv.DictReader(open(part, encoding="utf-8-sig"), delimiter="\t"):
            n = int(r["num"])
            if n in tr:
                sys.exit(f"номер {n} переведён дважды ({os.path.basename(part)})")
            tr[n] = r["ru"]
    reuse = os.path.join(R, "ui_reuse.tsv")      # exact matches with existing translations
    if os.path.exists(reuse):
        for r in csv.DictReader(open(reuse, encoding="utf-8-sig"), delimiter="\t"):
            tr.setdefault(int(r["num"]), r["ru"])  # manual translations win over reuse
    cands = candidates()
    keyed = {(f, qa.esc(en)): rs for (f, en), rs in cands.items()}
    prop_rows, edit_rows = [], []
    for n, s in src.items():
        rs = keyed.get((s["file"], s["en"]))
        if rs is None:
            sys.exit(f"ui_source.tsv устарел: строка {n} не найдена")
        ru = tr.get(n)
        for r in rs:
            prop_rows.append([s["file"], r["id"], column_of(r["id"]), n, qa.esc(r["en"]), ru or "",
                              "в сборке" if ru else "без перевода в этой партии"])
            if ru:
                edit_rows.append(["непереведено (ui)", s["file"], r["id"], qa.esc(r["en"]), qa.esc(r["ru_raw"]), ru,
                                  f"ui_source № {n}"])
    with open(os.path.join(R, "ui_proposals.tsv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["file", "id", "column", "num", "en", "proposed_ru", "status"])
        w.writerows(prop_rows)
    out = os.path.join(PROJECT, "edits", "global01_ui.tsv")
    with open(out, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["category", "file", "id", "en", "current_raw", "proposed_ru", "explanation"])
        w.writerows(edit_rows)
    print(f"unique {len(src)}, translated {len(tr)}, cells in build {len(edit_rows)} -> {out}")


if __name__ == "__main__":
    {"dump": dump, "apply": apply}[sys.argv[1]]()
