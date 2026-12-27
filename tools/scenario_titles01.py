"""Reuse established Russian case titles in the still-English recap table."""
import collections
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qa

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "catalog", "strings.tsv")
CANDIDATE = os.path.join(ROOT, "build-remaining08", "verify", "candidate", "strings.tsv")
OUTPUT = os.path.join(ROOT, "edits", "scenario_titles01.tsv")

OVERRIDE = {
    "Kamurocho Serial Killing": "серийные убийства в камуротё",
    "Kyorei Clan Serial Killing": "серийные убийства в клане кёрей",
    "Matsugane Family Robbery": "ограбление семьи мацуганэ",
    "Masakazu Kurimoto Murder": "убийство масакадзу куримото",
    "Masamichi Shintani Murder": "убийство масамити синтани",
    "Koichi Waku Murder": "убийство коити ваку",
    "Toru Hashiki Murder": "убийство тору хасики",
    "Emi Terasawa Murder": "убийство эми тэрасавы",
    "The Pigeon Takes Flight": "голубь взлетает",
    "Paradise VR Unlocked": "открыт «парадайз vr»",
    "Morale and Morals": "боевой дух и нравы",
    "The Twisted Trio: Judge Creep 'n Peep": "извращённое трио: судья-подглядыш",
    "Captain Cop": "капитан коп",
    "Justice is Sweet": "сладкое правосудие",
    "Gone in 20 Minutes": "исчезнувший за 20 минут",
    "Kamurocho's Mad Bomber": "безумный бомбист камуротё",
    "Revenge of the Keihin Gang": "месть банды кейхин",
    "Worst Birthday Ever": "худший день рождения",
}


def load(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def main():
    established = collections.defaultdict(collections.Counter)
    for r in load(CANDIDATE):
        if r["file"] == "en/scene_scenario_explanation.bin" or r["status"] != "translated":
            continue
        established[r["en"]][r["ru"]] += 1
    out = []
    for r in load(SOURCE):
        if r["file"] != "en/scene_scenario_explanation.bin" or not r["id"].endswith(":title"):
            continue
        if r["id"].startswith(("test_", "standard")):
            continue
        en = r["en"]
        ru = OVERRIDE.get(en) or (established[en].most_common(1)[0][0] if established[en] else None)
        assert ru, (r["id"], en)
        out.append({"category": "непереведённое", "file": r["file"], "id": r["id"],
                    "en": en, "current_raw": r["ru_raw"], "proposed_ru": qa.esc(ru),
                    "explanation": "согласовано с названием дела в журнале"})
    assert len(out) == 60, len(out)
    with open(OUTPUT, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, delimiter="\t", fieldnames=list(out[0]))
        writer.writeheader()
        writer.writerows(out)
    print(len(out), "case titles")


if __name__ == "__main__":
    main()
