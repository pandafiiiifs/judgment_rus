"""Inventory strong English profanity and its current Russian rendering."""

import csv
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "build-remaining24" / "verify" / "candidate" / "strings.tsv"
OUT = ROOT / "review" / "profanity" / "audit.tsv"
FILES = {
    "en/auth.bin", "en/sound_auth.bin", "en/talk.bin",
    "en/mission_mission_kind.bin", "en/pause_message.bin",
    "en/character_npc_popup_text.bin",
}
EN = re.compile(r"\b(?:fuck\w*|motherfuck\w*|bullshit|bitch(?:es)?|asshole[s]?|dick(?:head|s)?|cunt[s]?)\b", re.I)
RU = re.compile(r"бля[дт]|сука|суки|сучк|ху[йяеёи]|пизд|еба|ёба|ёб|ебу|ебл|мудак|мудил|ублюд|говн|дерьм", re.I)


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    counts = {"all": 0, "soft": 0}
    with SOURCE.open(encoding="utf-8-sig", newline="") as source, OUT.open("w", encoding="utf-8", newline="") as output:
        writer = csv.writer(output, delimiter="\t", lineterminator="\n")
        writer.writerow(["file", "id", "en_terms", "ru_strong", "en", "ru"])
        for row in csv.DictReader(source, delimiter="\t"):
            if row["file"] not in FILES:
                continue
            terms = [match.group(0) for match in EN.finditer(row["en"])]
            if not terms:
                continue
            strong = bool(RU.search(row["ru"]))
            writer.writerow([row["file"], row["id"], ", ".join(t.lower() for t in terms), int(strong), row["en"], row["ru"]])
            counts["all"] += 1
            counts["soft"] += not strong
    print(OUT, counts)


if __name__ == "__main__":
    main()
