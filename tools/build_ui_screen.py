"""Build a separate UI PARC proof with reviewed Russian caption textures."""

import argparse
import csv
import hashlib
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from build_global import build_par, verify_par
from parc import ParArchive, sllz_compress_v1, sllz_decompress


UI_SOURCE = Path(r"C:\Stark_prog\Steam\steamapps\common\Judgment\runtime\media\data\ui.judge.en.par")
OUT = ROOT / "build-screen01"
SOURCE_BUILD = ROOT / "build-ui-clear2" / "data"
TEXTURES = {
    "en/texture/caption_character_hamura.dds": ROOT / "review/ui_caption/proof/caption_character_hamura-v3.dds",
    "en/texture/bc_sb_chinpira.dds": ROOT / "review/ui_caption/proof/bc_sb_chinpira-v3.dds",
}


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default="build-screen01")
    ap.add_argument("--all", action="store_true", help="Build all 80 reviewed caption textures")
    args = ap.parse_args()
    global OUT, TEXTURES
    if args.out != "build-screen01":
        if not args.out.startswith("build-") or Path(args.out).name != args.out:
            raise SystemExit("--out must name a new build-* directory")
        OUT = ROOT / args.out
    if args.all:
        manifest = ROOT / "review/ui_caption/translation_manifest.tsv"
        with manifest.open(encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f, delimiter="\t"))
        if len(rows) != 80:
            raise ValueError("Expected exactly 80 translated caption textures")
        TEXTURES = {row["entry"]: ROOT / "review/ui_caption/rendered" / (Path(row["entry"]).stem + ".dds")
                    for row in rows}
    if OUT.exists():
        raise SystemExit(f"{OUT} exists; choose a new output name")
    base_sha = sha(UI_SOURCE.read_bytes())
    base = ParArchive(UI_SOURCE)
    data = {}
    blobs = {}
    sizes = {}
    for name, path in TEXTURES.items():
        before = base.read(name)
        after = path.read_bytes()
        if before[:128] != after[:128] or len(before) != len(after):
            raise ValueError(f"{name}: DDS header or size changed")
        compressed = sllz_compress_v1(after, endian=base.endian)
        if sllz_decompress(compressed) != after:
            raise ValueError(f"{name}: SLLZ roundtrip failed")
        data[name] = after
        blobs[name] = compressed
        sizes[name] = len(after)
        print(name, "original", sha(before), "localized", sha(after),
              "compressed", len(compressed), flush=True)
    archive, placement = build_par(base, blobs, sizes)
    dest = OUT / "data" / "ui.judge.en.par"
    dest.parent.mkdir(parents=True)
    dest.write_bytes(archive)
    for rel in ("db.judge.en.par", "font.judge/en/meta_ot_cond_book.dds"):
        target = OUT / "data" / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(SOURCE_BUILD / rel, target)
    unchanged = verify_par(base, str(dest), data)
    if sha(UI_SOURCE.read_bytes()) != base_sha:
        raise ValueError("installed UI archive changed during build")
    report = {
        "ok": True,
        "source_ui_sha256": base_sha,
        "built_ui_sha256": sha(archive),
        "unchanged_entries": unchanged,
        "entries_total": len(base.entries),
        "placement": placement,
        "data_sha256": {str(p.relative_to(OUT)): sha(p.read_bytes())
                        for p in (OUT / "data").rglob("*") if p.is_file()},
    }
    (OUT / "build_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("OK", dest, "unchanged", unchanged, "size", dest.stat().st_size, flush=True)


if __name__ == "__main__":
    main()
