"""List, export, or replace UI textures in a local copy of Judgment RU."""
import argparse
import io
import struct
import tempfile
from pathlib import Path
from PIL import Image
from build_global import build_par, verify_par
from parc import ParArchive, sllz_compress_v1

def encode(old, path):
    import ispc_texcomp as bc
    original = Image.open(io.BytesIO(old)).convert("RGBA")
    with Image.open(path) as im:
        if im.size != original.size:
            raise ValueError(f"{path}: expected {original.size}")
        pixels = im.convert("RGBA").tobytes()
    w, h = original.size
    if w % 4 or h % 4:
        raise ValueError("Only block-aligned textures are supported")
    fmt = old[84:88]
    off = 148 if fmt == b"DX10" else 128
    src = bc.RGBASurface(pixels, w, h)
    if fmt == b"DX10" and struct.unpack_from("<I", old, 128)[0] in (98, 99):
        encoded = bc.compress_blocks_bc7(src, bc.BC7EncSettings.from_profile("alpha_basic"))
    elif fmt == b"DXT5":
        encoded = bc.compress_blocks_bc3(src)
    else:
        raise ValueError(f"{path}: expected BC3 or BC7")
    if len(old) != off + w*h or len(encoded) != w*h:
        raise ValueError("Unexpected DDS size or mipmaps")
    before = original.tobytes()
    result = bytearray(old)
    for y in range(0, h, 4):
        for x in range(0, w, 4):
            start = (y*w+x)*4
            if any(before[q:q+16] != pixels[q:q+16] for q in range(start, start+16*w, 4*w)):
                idx = y*w+x*4
                result[off+idx:off+idx+16] = encoded[idx:idx+16]
    Image.open(io.BytesIO(result)).load()
    return bytes(result)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("action", choices=["list","export","build"])
    parser.add_argument("folder", type=Path, nargs="?")
    parser.add_argument("--match", default="")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    base = ParArchive(args.archive)
    names = {Path(k).stem:k for k in base.entries if k.startswith("en/texture/") and k.endswith(".dds") and args.match in k}
    if args.action == "list":
        print(*sorted(names), sep="\n")
        return
    if not args.folder:
        parser.error("Specify a folder")
    if args.action == "export":
        if not names:
            parser.error("No matches")
        args.folder.mkdir(parents=True, exist_ok=False)
        for stem,k in names.items():
            dest = args.folder / (stem+".png")
            if dest.resolve().parent != args.folder.resolve():
                raise ValueError(stem)
            Image.open(io.BytesIO(base.read(k))).convert("RGBA").save(dest)
        print("Exported", len(names))
        return
    if not args.out or args.out.exists():
        parser.error("Specify a new --out file")
    changes = {}
    for path in args.folder.glob("*.png"):
        k = names[path.stem]
        old = base.read(k)
        new = encode(old, path)
        if new != old:
            changes[k] = new
    if not changes:
        parser.error("No changes")
    blobs = {k:sllz_compress_v1(v,endian=base.endian) if base.entries[k].compressed else v for k,v in changes.items()}
    raw,_ = build_par(base,blobs,{k:len(v) for k,v in changes.items()})
    with tempfile.TemporaryDirectory() as tmp:
        candidate = Path(tmp)/"candidate.par"
        candidate.write_bytes(raw)
        unchanged = verify_par(base,str(candidate),changes)
        with args.out.open("xb") as out:
            out.write(raw)
    print("Changed",len(changes),"unchanged",unchanged)

if __name__ == "__main__":
    main()
