"""Generate the two visible audio-language names left in English."""

import csv
from pathlib import Path


root = Path(__file__).resolve().parents[1]
source = root / "catalog" / "strings.tsv"
output = root / "edits" / "audio_language24.tsv"
translations = {"en:name": "английский", "ja:name": "японский"}

with source.open(encoding="utf-8-sig", newline="") as file:
    rows = [r for r in csv.DictReader(file, delimiter="\t")
            if r["file"] == "en/option_audio_language.bin" and r["id"] in translations]
if {r["id"] for r in rows} != set(translations):
    raise ValueError("Audio language names missing from catalog")

with output.open("w", encoding="utf-8", newline="") as file:
    writer = csv.writer(file, delimiter="\t", lineterminator="\n")
    writer.writerow(["category", "file", "id", "en", "current_raw", "proposed_ru", "explanation"])
    for r in rows:
        writer.writerow(["язык озвучки", r["file"], r["id"], r["en"], r["ru_raw"],
                         translations[r["id"]], "видимое название языка озвучки"])
print(f"Wrote {len(rows)} names: {output}")
