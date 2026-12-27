"""Package the Deck-tested build-remaining24 without modifying game files."""

import hashlib
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build-remaining24" / "data"
RELEASE = ROOT / "release"
ZIP = RELEASE / "Judgment-RU-2026-11-15.zip"
FILES = {
    "README.md": (RELEASE / "README.md", None),
    "data/db.judge.en.par": (
        BUILD / "db.judge.en.par",
        "e84cdd0ff8157657c07902ad52353f81cfdde27f2eaa25d599c19758328877c7",
    ),
    "data/font.judge/en/meta_ot_cond_book.dds": (
        BUILD / "font.judge" / "en" / "meta_ot_cond_book.dds",
        "656e1cd2b541b90626811b727f7b0dce71d062b9a270773e2fced91187f6cf9a",
    ),
}


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


for name, (path, expected) in FILES.items():
    if not path.is_file():
        raise FileNotFoundError(path)
    if expected and digest(path) != expected:
        raise ValueError(f"Unexpected source hash: {name}")
if ZIP.exists():
    raise FileExistsError(ZIP)

with zipfile.ZipFile(ZIP, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
    for name, (path, _) in FILES.items():
        archive.write(path, name)

with zipfile.ZipFile(ZIP) as archive:
    if set(archive.namelist()) != set(FILES):
        raise ValueError("Archive member list differs from manifest")
    if archive.testzip() is not None:
        raise ValueError("Archive CRC check failed")
    for name, (_, expected) in FILES.items():
        if expected and hashlib.sha256(archive.read(name)).hexdigest() != expected:
            raise ValueError(f"Archive member hash differs: {name}")

print(f"{ZIP}\nsize={ZIP.stat().st_size}\nsha256={digest(ZIP)}")
