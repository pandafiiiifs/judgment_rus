"""Encode all reviewed caption PNGs against their original DDS headers."""

import csv
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from encode_dxt5 import encode, read_rgba_png
from parc import ParArchive
from preview_dxt5 import decode

SOURCE = Path(r"C:\Stark_prog\Steam\steamapps\common\Judgment\runtime\media\data\ui.judge.en.par")
MANIFEST = ROOT / "review/ui_caption/translation_manifest.tsv"
RENDERED = ROOT / "review/ui_caption/rendered"
PROOF = ROOT / "review/ui_caption/proof"


def main():
    rows = list(csv.DictReader(MANIFEST.open(encoding="utf-8", newline=""), delimiter="\t"))
    archive = ParArchive(SOURCE)
    source_sha = hashlib.sha256(archive.raw).hexdigest()
    report = []
    for index, row in enumerate(rows, 1):
        name = Path(row["entry"]).stem
        old = archive.read(row["entry"])
        image = RENDERED / f"{name}.png"
        width, height, pixels = read_rgba_png(image)
        if (width, height) != (int(row["width"]), int(row["height"])):
            raise ValueError(f"{name}: dimensions mismatch")
        if name in ("caption_character_hamura", "bc_sb_chinpira"):
            output = (PROOF / f"{name}-v3.dds").read_bytes()
        else:
            output = encode(old, width, height, pixels)
        if output[:128] != old[:128] or len(output) != len(old):
            raise ValueError(f"{name}: changed DDS layout")
        if output == old:
            raise ValueError(f"{name}: no change")
        dw, dh, decoded = decode(output)
        if (dw, dh) != (width, height):
            raise ValueError(f"{name}: DDS roundtrip dimensions")
        alpha = decoded[3::4]
        visible = [i for i, a in enumerate(alpha) if a > 16]
        if not visible:
            raise ValueError(f"{name}: blank texture")
        x0, x1 = min(i % width for i in visible), max(i % width for i in visible)
        y0, y1 = min(i // width for i in visible), max(i // width for i in visible)
        if min(x0, y0) < 3 or x1 >= width - 3 or y1 >= height - 3:
            raise ValueError(f"{name}: rendered text touches image border {(x0,y0,x1,y1)}")
        path = RENDERED / f"{name}.dds"
        path.write_bytes(output)
        report.append({"entry": row["entry"], "size": len(output), "sha256": hashlib.sha256(output).hexdigest(),
                       "bounds": [x0, y0, x1, y1]})
        if index % 10 == 0:
            print(f"encoded {index}/{len(rows)}", flush=True)
    if hashlib.sha256(SOURCE.read_bytes()).hexdigest() != source_sha:
        raise ValueError("installed UI archive changed during encoding")
    (ROOT / "review/ui_caption/encoding_report.json").write_text(
        json.dumps({"source_sha256": source_sha, "count": len(report), "textures": report},
                   ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("OK", len(report), "DDS textures")


if __name__ == "__main__":
    main()
