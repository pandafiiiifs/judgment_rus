"""Small, source-backed cleanup of dialogue issues found by QA."""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import qa

ROOT = os.path.dirname(os.path.dirname(__file__))
SOURCE = os.path.join(ROOT, "catalog", "strings.tsv")
OUT = os.path.join(ROOT, "edits", "talk_cleanup01.tsv")

REWRITE = {
    "judge_side_a32:0273": "единственное, что здесь отделится от тела, — твоя голова.",
    "judge_friend_g04:0184": "кроме того, зачем зависеть от другого человека, если можно обрести счастье самому? это нездорово.",
    "judge_friend_g04:1096": "ты правда понимаешь,\nкак сильно меня ранил!?",
    "judge_friend_g04:1097": "ты лишь подтвердил мои слова\nо том, какие парни эгоисты!",
    "judge_friend_g04:1099": "они даже не задумываются\nо наших чувствах...",
    "judge_friend_g04:1101": "и это ещё хуже, ведь я\nвлюбилась в тебя по уши!",
    "judge_friend_g04:1103": "если ты тоже меня любишь,\nдокажи это!",
    "judge_friend_g04:1104": "пообещай, что будешь мне верен...\nи больше никогда не лги!",
}

EN_DASH = {
    "judge_side_a27:0154", "judge_friend_a03:0035", "judge_friend_a22:0085",
    "judge_side_a45:0080", "judge_side_a45:0081", "judge_side_a45:0092",
    "judge_side_a45:0117", "judge_friend_a19:0076", "judge_side_a32:0265",
}

NEWLINE = {"judge_side_a15:0030", "judge_friend_a37:0008"}


def main():
    out = []
    with open(SOURCE, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["file"] != "en/talk.bin":
                continue
            ident = r["id"]
            old = qa.unesc(r["ru"])
            if ident in REWRITE:
                new = REWRITE[ident]
            elif ident in EN_DASH:
                new = old.replace("–", "—")
                assert new != old, ident
            elif ident in NEWLINE:
                new = old.replace(" \n", "\n").replace("\n ", "\n")
                assert new != old, ident
            else:
                continue
            out.append({"category": "вычитка", "file": r["file"], "id": ident,
                        "en": r["en"], "current_raw": r["ru_raw"],
                        "proposed_ru": qa.esc(new), "explanation": "исправлена разметка, символ или смысл"})
    assert len(out) == len(REWRITE) + len(EN_DASH) + len(NEWLINE), len(out)
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, delimiter="\t", fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(len(out), "dialogue corrections")


if __name__ == "__main__":
    main()
