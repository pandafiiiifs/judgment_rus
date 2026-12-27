"""Suggest contextual profanity restorations for manual review."""

import csv
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "review" / "profanity" / "audit.tsv"
OUT = ROOT / "review" / "profanity" / "rule_candidates.tsv"


def replace(pattern, replacement, value):
    return re.sub(pattern, replacement, value, flags=re.I)


def propose(en, ru):
    current = ru
    rules = []
    if re.search(r"\b(?:what |who |why |where |how )?(?:in the absolute )?the fuck\b|\bwhat in the absolute fuck\b", en, re.I):
        ru = replace(r"какого ч[её]рта|какого хрена", "какого хуя", ru)
        if ru != current:
            rules.append("вопрос с the fuck")
            current = ru
    if re.search(r"\bfuck you\b|\bgo fuck yourself\b", en, re.I):
        ru = replace(r"пош[её]л ты(?! нахуй)", "пошёл ты нахуй", ru)
        ru = replace(r"пош[её]л на хрен|пош[её]л нахер", "пошёл нахуй", ru)
        if ru != current:
            rules.append("fuck you")
            current = ru
    if re.search(r"\bfuck off\b|\bback the fuck off\b", en, re.I):
        ru = replace(r"\bотвали\b", "отъебись", ru)
        ru = replace(r"пош[её]л на хрен|пош[её]л нахер", "пошёл нахуй", ru)
        if ru != current:
            rules.append("fuck off")
            current = ru
    if re.search(r"\bassholes?\b", en, re.I):
        for old, new in [(r"\bпридурок\b", "мудак"), (r"\bпридурки\b", "мудаки"),
                         (r"\bпридурков\b", "мудаков"), (r"\bурод\b", "мудак")]:
            ru = replace(old, new, ru)
        if ru != current:
            rules.append("asshole")
            current = ru
    if re.search(r"\bbullshit\b", en, re.I):
        for old in [r"\bчушь собачья\b", r"\bполная чушь\b", r"\bкакая-то чушь\b", r"\bэту чушь\b", r"\bчушь\b"]:
            ru = replace(old, "хуйню" if old == r"\bэту чушь\b" else "хуйня", ru)
        if ru != current:
            rules.append("bullshit")
            current = ru
    if re.search(r"\bfuck(?:in|ing)\b", en, re.I):
        for old, new in [("чёртовых", "ёбаных"), ("чертовых", "ёбаных"),
                         ("чёртового", "ёбаного"), ("чертового", "ёбаного"),
                         ("чёртову", "ёбаную"), ("чертову", "ёбаную"),
                         ("чёртовы", "ёбаные"), ("чертовы", "ёбаные"),
                         ("чёртовый", "ёбаный"), ("чертовый", "ёбаный"),
                         ("чёртова", "ёбаная"), ("чертова", "ёбаная")]:
            ru = replace(r"\b" + old + r"\b", new, ru)
        if ru != current:
            rules.append("fucking adjective")
            current = ru
    return ru, ", ".join(rules)


def main():
    count = 0
    with SOURCE.open(encoding="utf-8-sig", newline="") as source, OUT.open("w", encoding="utf-8", newline="") as output:
        writer = csv.writer(output, delimiter="\t", lineterminator="\n")
        writer.writerow(["file", "id", "rules", "en", "current_ru", "proposed_ru"])
        for row in csv.DictReader(source, delimiter="\t"):
            proposed, rules = propose(row["en"], row["ru"])
            if proposed != row["ru"]:
                writer.writerow([row["file"], row["id"], rules, row["en"], row["ru"], proposed])
                count += 1
    print(f"{OUT}: {count} suggestions")


if __name__ == "__main__":
    main()
