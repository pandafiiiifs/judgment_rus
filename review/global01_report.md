# build-global01: результат

## Что изменено

| категория | ячеек | откуда |
|---|---:|---|
| прежние утверждённые правки диалогов | 2 | edits/review.tsv |
| строки меню паузы | 8 | edits/pause_others.tsv |
| первая партия диалогов | 11 | edits/batch01.tsv |
| непереведено (подтверждено оригиналом) | 36 | edits/global01_fixes.tsv |
| смысл (подтверждено оригиналом) | 13 | edits/global01_fixes.tsv |
| грамматика (подтверждено оригиналом) | 5 | edits/global01_fixes.tsv |
| символы (подтверждено оригиналом) | 3 | edits/global01_fixes.tsv |
| теги (подтверждено оригиналом) | 2 | edits/global01_fixes.tsv |
| перевод непереведённых таблиц интерфейса | 1986 (уникальных строк: 1600) | edits/global01_ui.tsv |
| **всего** | **2066** | |

## Проверки

- изменённых записей в повторно извлечённом каталоге: 2066 при запланированных 2066; незапланированных изменений: 0; английский текст изменён: 0
- остальные файлы архива: 1319 проверено, отличаются: 0
- изменённые таблицы: 39, ячеек вне плана: 0
- список неразобранных таблиц не изменился: True
- предупреждений о длине строк: 37 (список — build_report.json → warnings)
- таблицы, перенесённые в конец архива (выросли): 25

## Таблицы из отчёта о непереведённом тексте

| таблица | статус | почему / что переведено |
|---|---|---|
| `en/talk_talker.bin` | не тронута | имена говорящих: в переведённых таблицах имена людей оставлены английскими (pause_message), вероятно, табличка имени выводится неизменённым шрифтом — сначала проверить в игре |
| `en/controller_guide.bin` | переведена в build-global01 | столбцы: message, #2, #6; технические поля и тестовые строки не тронуты |
| `en/drone_parts.bin` | не тронута | 338 названий и описаний деталей — отложено на следующую партию (объём) |
| `en/minigame_mahjong_string_npc.bin` | не тронута | 283 реплики соперников в маджонге — отложено на следующую партию (объём) |
| `en/complete_checklist.bin` | не тронута | имена бойцов Virtua Fighter и названия игр — собственные имена, оставлены |
| `en/scene_scenario_explanation.bin` | не тронута | пересказы глав и дел (13,8 тыс. знаков прозы) — следующая партия |
| `en/qsearch_result.bin` | не тронута | лента соцсети с @никами (регистр ников важен) — отложено, нужна отдельная вычитка |
| `en/verification_survey_3d.bin` | не тронута | 153 названия точек осмотра — отложено на следующую партию (объём) |
| `en/input_action.bin` | переведена в build-global01 | столбцы: name; технические поля и тестовые строки не тронуты |
| `en/trophy.bin` | переведена в build-global01 | столбцы: title, detail; технические поля и тестовые строки не тронуты |
| `en/minigame_shogi_shogi.bin` | не тронута | тексты сёги и пути к файлам в одной таблице; текст дублирует shogi_menu — отложено |
| `en/minigame_shogi_menu.bin` | не тронута | имена реальных профессионалов сёги и тексты — отложено вместе с shogi_shogi |
| `en/help.bin` | переведена в build-global01 | столбцы: title; технические поля и тестовые строки не тронуты |
| `en/asset_asset_name_judge.bin` | не тронута | 139 названий предметов-оружия — отложено на следующую партию (объём) |
| `en/talk_popup_popup.bin` | переведена в build-global01 | столбцы: talk1, talk2, talk3, talk4; технические поля и тестовые строки не тронуты |
| `en/talk_category_title.bin` | переведена в build-global01 | столбцы: msg_title; технические поля и тестовые строки не тронуты |
| `en/character_friend_list.bin` | не тронута | имена и описания знакомых в одной таблице; имена — тот же вопрос шрифта, что у talk_talker |
| `en/title_movie.bin` | переведена в build-global01 | столбцы: title; технические поля и тестовые строки не тронуты |
| `en/minigame_hanafuda_string_hanafuda.bin` | не тронута | имена соперников и интерфейс ханафуды вперемешку — отложено (нужна разметка полей) |
| `en/pause_crowdfunding.bin` | не тронута | тексты краудфандинга (10,3 тыс. знаков прозы) — следующая партия |
| `en/side_case_side_case_request.bin` | переведена в build-global01 | столбцы: title, detail, condition_message, condition_message2, condition_message3; технические поля и тестовые строки не тронуты |
| `en/input_game_state.bin` | переведена в build-global01 | столбцы: name; технические поля и тестовые строки не тронуты |
| `en/minigame_oichokabu_string_oichokabu.bin` | переведена в build-global01 | столбцы: text; технические поля и тестовые строки не тронуты |
| `en/map_icon.bin` | переведена в build-global01 | столбцы: name; технические поля и тестовые строки не тронуты |
| `en/save_data_detail.bin` | переведена в build-global01 | столбцы: text_for_en; технические поля и тестовые строки не тронуты |
| `en/reward_delivery_box.bin` | переведена в build-global01 | столбцы: message; технические поля и тестовые строки не тронуты |
| `en/minigame_mahjong_string_yaku.bin` | переведена в build-global01 | столбцы: text; технические поля и тестовые строки не тронуты |
| `en/minigame_batting_center_course.bin` | не тронута | описания курсов бэттинг-центра — следующая партия |
| `en/continue_info_tips_condition.bin` | переведена в build-global01 | столбцы: #1, #2; технические поля и тестовые строки не тронуты |
| `en/minigame_cabaret_island_coordinate_dress.bin` | не тронута | названия и описания платьев — отложено (объём, мода) |
| `en/drone_message.bin` | переведена в build-global01 | столбцы: text; технические поля и тестовые строки не тронуты |
| `en/talk_question_text.bin` | переведена в build-global01 | столбцы: message; технические поля и тестовые строки не тронуты |
| `en/minigame_cabaret_island_coordinate_hair_style.bin` | не тронута | причёски — отложено вместе с другими нарядами |
| `en/verification_survey.bin` | не тронута | тестовые строки вперемешку с точками осмотра — отложено вместе с verification_survey_3d |
| `en/minigame_sugoroku_sugoroku_random_slot_item.bin` | переведена в build-global01 | столбцы: message; технические поля и тестовые строки не тронуты |
| `en/talk_system_msg.bin` | переведена в build-global01 | столбцы: msg_system; технические поля и тестовые строки не тронуты |
| `en/qsearch_search.bin` | не тронута | поисковые запросы, вероятно, сравниваются с вводом — техническое поле |
| `en/pause_message_person.bin` | не тронута | имена контактов телефона: в переведённой pause_message имена оставлены английскими |
| `en/minigame_photo_shooting_mission_mission_data.bin` | переведена в build-global01 | столбцы: mission_title, mission_subtitle; технические поля и тестовые строки не тронуты |
| `en/tips.bin` | переведена в build-global01 | столбцы: short_caption; технические поля и тестовые строки не тронуты |
| `en/pause_complete_profile.bin` | переведена в build-global01 | столбцы: name; технические поля и тестовые строки не тронуты |
| `en/minigame_chase_mission.bin` | не тронута | только имена целей погони — вопрос шрифта для имён |
| `en/minigame_stalking_mission.bin` | не тронута | только имена целей слежки — вопрос шрифта для имён |
| `en/message_dialog.bin` | переведена в build-global01 | столбцы: name; технические поля и тестовые строки не тронуты |
| `en/minigame_cabaret_island_coordinate_makeup_category.bin` | переведена в build-global01 | столбцы: name, explanation, color_explanation; технические поля и тестовые строки не тронуты |
| `en/minigame_cabaret_island_coordinate_accessory_category.bin` | переведена в build-global01 | столбцы: name, explanation, color_explanation; технические поля и тестовые строки не тронуты |
| `en/minigame_sugoroku_sugoroku_event_rule.bin` | переведена в build-global01 | столбцы: mission_message; технические поля и тестовые строки не тронуты |
| `en/pause_license.bin` | не тронута | лицензионные тексты и названия библиотек — юридический текст, оставлен на английском |
| `en/drone_course.bin` | переведена в build-global01 | столбцы: text, tips; технические поля и тестовые строки не тронуты |
| `en/position_stage_warp.bin` | переведена в build-global01 | столбцы: name; технические поля и тестовые строки не тронуты |
| `en/minigame_mahjong_string_common.bin` | переведена в build-global01 | столбцы: text; технические поля и тестовые строки не тронуты |
| `en/title_movie_chapter.bin` | переведена в build-global01 | столбцы: name; технические поля и тестовые строки не тронуты |
| `en/minigame_cabaret_island_coordinate_accessory_bracelet.bin` | не тронута | аксессуары — отложено вместе с другими нарядами |
| `en/pause_others.bin` | переведена в build-global01 | столбцы: name, explanation; технические поля и тестовые строки не тронуты |
| `en/minigame_cabaret_island_coordinate_accessory_glasses.bin` | не тронута | аксессуары — отложено вместе с другими нарядами |

## Осталось на вычитку

- стилистические предложения по диалогам: 229 (review/style_pending.tsv)
- строки интерфейса без перевода в этой партии: 2 (только подстановки вида ${rank})
- спорные написания имён: 21 запись словаря со статусом «нужно решение» (review/glossary.tsv)

