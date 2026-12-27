"""Build a candidate archive from edit lists using tools/armp_write.py.

Unlike tools/build_patch.py (in-place only), strings may grow and shared text
entries may be split (see armp_write). Previous builds stay reproducible with
build_patch.py; this script never touches them.

Checks, in order (any failure stops the build, nothing is written):
  1. every protected file is hashed (data, backup, edits, out, catalog, review,
     every other build*, installed game files) and re-checked at the end;
  2. each edit: id resolves, current text matches the archive, encoding round
     trip is lossless, tags are well-formed and equal to the current text or
     to the English original, ${...} placeholders equal to the English ones;
  3. per table: patch with no edits == original bytes, SLLZ round trip;
  4. per table after patching: changed cells == planned cells, values equal
     the encoded proposals, no byte of the original changed outside the
     ranges armp_write reported, every text entry still reachable;
  5. archive: re-read from disk, every other file byte-identical, no byte
     outside edited files' slots/records changed.
Display length is reported as warnings (build_report.json), not errors.

Usage:
    python -I tools/build_global.py --out build-global01 --edits LIST.tsv [...] [--skip-table en/x.bin ...]
"""
import argparse
import ast
import collections
import csv
import hashlib
import json
import os
import re
import shutil
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import armp  # noqa: E402
import armp_write  # noqa: E402
import catalog  # noqa: E402
import check_markup  # noqa: E402
import qa  # noqa: E402
import rufont  # noqa: E402
from build_patch import flatten, diff_flat, fast_stray_check  # noqa: E402
from parc import ParArchive, sllz_compress_v1, sllz_decompress  # noqa: E402

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME_DATA = r"C:\Stark_prog\Steam\steamapps\common\Judgment\runtime\media\data"
RU_PAR = os.path.join(PROJECT, "data", "db.judge.en.par")
EN_PAR = os.path.join(PROJECT, "backup", "data", "db.judge.en.par")
FONT_REL = os.path.join("font.judge", "en", "meta_ot_cond_book.dds")
PLACEHOLDER = re.compile(r"\$\{[^}]*\}")


class BuildError(Exception):
    pass


def check(cond, msg):
    if not cond:
        raise BuildError(msg)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def protected_files(build_dir):
    files = [os.path.join(GAME_DATA, "db.judge.en.par"), os.path.join(GAME_DATA, FONT_REL)]
    roots = ["data", "out", "backup", "edits", "catalog", "review"]
    roots += [d for d in os.listdir(PROJECT) if d.startswith("build")
              and os.path.abspath(os.path.join(PROJECT, d)) != os.path.abspath(build_dir)]
    for root in roots:
        for dp, _, fns in os.walk(os.path.join(PROJECT, root)):
            files += [os.path.join(dp, f) for f in fns]
    return {f: sha256(f) for f in files}


def tags_of(s):
    return sorted(check_markup.TAG_RE.findall(qa.norm_tags(s)))


def max_line(s):
    return max((len(x) for x in qa.plain(s).split("\n")), default=0)


def load_edits(paths, base, en_arc, skip_tables):
    edits, seen = [], set()
    cache, en_cache = {}, {}
    for path in paths:
        with open(path, encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f, delimiter="\t"))
        check(rows, f"{os.path.relpath(path, PROJECT)} пуст")
        for r in rows:
            file = r.get("file") or armp_write.TALK
            if file in skip_tables:
                continue
            ident = r["id"]
            check((file, ident) not in seen, f"{file} {ident}: повторяется в списках правок")
            seen.add((file, ident))
            if file not in cache:
                cache[file] = base.read(file)
            data = cache[file]
            path_, table, row, col = armp_write.resolve(data, file, ident)
            cur = table.raw(row, col).decode("utf-8")
            if "current_raw" in r and r["current_raw"] != "":
                check(qa.unesc(r["current_raw"]) == cur, f"{ident}: current_raw не совпадает с архивом")
            else:
                check(rufont.decode(cur) == qa.unesc(r["current_ru"]), f"{ident}: current_ru не совпадает с архивом")
            prop = qa.unesc(r["proposed_ru"])
            encoding = r.get("encoding", "rufont").strip() or "rufont"
            check(encoding in ("rufont", "utf8"), f"{ident}: неизвестная кодировка {encoding}")
            if encoding == "utf8":
                check((file, ident) == ("en/ui_text.bin", "#986:text"),
                      f"{ident}: прямая UTF-8 кодировка разрешена только для надписи Clear")
                check(prop == "пройдено", f"{ident}: неожиданный UTF-8 текст")
                enc = prop
            else:
                enc, rt = check_markup.roundtrip(prop)
                rt = [p for p in rt if not (p.startswith("символы") and all(
                    ch in cur for ch in ast.literal_eval(p.split(": ", 1)[1])))]
                check(not rt, f"{ident}: кодирование с потерями: {rt}")
            if file not in en_cache:
                en_cache[file] = en_arc.read(file)
            en_data = en_cache[file]
            _, et, er, ec = armp_write.resolve(en_data, file, ident)
            en = et.raw(er, ec).decode("utf-8")
            probs = check_markup.parse_tags(qa.norm_tags(enc))[1]
            en_probs = check_markup.parse_tags(qa.norm_tags(en))[1]
            # a markup defect is tolerated only if the English original has exactly the same tags
            check(not probs or (len(probs) <= len(en_probs) and tags_of(enc) == tags_of(en)),
                  f"{ident}: ошибки разметки: {probs}")
            cur_ok = not check_markup.parse_tags(qa.norm_tags(cur))[1]
            en_tags = [t for t in tags_of(en) if "font_kind" not in t]
            new_tags = tags_of(enc)
            check(new_tags == (tags_of(cur) if cur_ok else None) or new_tags == en_tags or new_tags == tags_of(en),
                  f"{ident}: набор тегов не совпадает ни с текущим текстом, ни с оригиналом")
            check(sorted(PLACEHOLDER.findall(enc)) == sorted(PLACEHOLDER.findall(en)),
                  f"{ident}: подстановки ${{...}} не совпадают с оригиналом")
            warn = []
            lim = max(max_line(en), max_line(cur))
            if max_line(prop) > lim * 1.3 + 4:
                warn.append(f"самая длинная строка {max_line(prop)} знаков при {lim} у оригинала/текущей")
            if cur.count("\n") != enc.count("\n") and en.count("\n") != enc.count("\n"):
                warn.append(f"переносов строки {enc.count(chr(10))}, у текущей {cur.count(chr(10))}, у оригинала {en.count(chr(10))}")
            edits.append({"file": file, "id": ident, "current_raw": cur, "encoded": enc, "proposed": prop,
                          "en": en, "path": path_, "warnings": warn, "source": os.path.relpath(path, PROJECT),
                          "category": r.get("category", "")})
    return edits


def build_par(base, blobs, sizes):
    raw = bytearray(base.raw)
    starts = sorted(e.offset for e in base.entries.values())
    info = {}
    for path, blob in blobs.items():
        ent = base.entries[path]
        later = [o for o in starts if o > ent.offset]
        slot_end = later[0] if later else len(base.raw)
        if len(blob) <= slot_end - ent.offset:
            off = ent.offset
            raw[off:slot_end] = blob + b"\0" * (slot_end - off - len(blob))
            where = "на старом месте"
        else:
            off = (len(raw) + 0x7FF) & ~0x7FF
            raw += b"\0" * (off - len(raw)) + blob
            raw += b"\0" * (((len(raw) + 0x7FF) & ~0x7FF) - len(raw))
            where = "в конце архива"
        e = base.endian
        fl, _size, _cs, _off, attr, _hi = struct.unpack_from(e + "6I", raw, ent.record)
        # keep the storage mode of the original entry (compressed SLLZ or stored as is)
        check(bool(fl & 0x80000000) == (blob[:4] == b"SLLZ"), f"{path}: режим хранения не совпадает с исходным")
        struct.pack_into(e + "6I", raw, ent.record, fl, sizes[path], len(blob), off & 0xFFFFFFFF, attr, off >> 32)
        info[path] = {"size": sizes[path], "original_size": ent.size, "compressed": len(blob),
                      "original_compressed": ent.csize, "slot": slot_end - ent.offset, "placement": where}
    return bytes(raw), info


def verify_par(base, path, expected):
    new = ParArchive(path)
    check(set(new.entries) == set(base.entries), "список файлов архива изменился")
    unchanged = 0
    for p, e in base.entries.items():
        n = new.entries[p]
        if p in expected:
            check(n.size == len(expected[p]) and n.compressed == e.compressed and n.record == e.record,
                  f"{p}: неверная запись")
            check(new.read(p) == expected[p], f"{p}: распаковывается не в то, что ожидалось")
            continue
        check((n.flags, n.size, n.csize, n.offset, n.record) == (e.flags, e.size, e.csize, e.offset, e.record),
              f"{p}: запись в таблице файлов изменилась")
        check(new.raw[n.offset:n.offset + n.csize] == base.raw[e.offset:e.offset + e.csize], f"{p}: данные изменились")
        unchanged += 1
    starts = sorted(e.offset for e in base.entries.values())
    allowed = []
    for p in expected:
        e = base.entries[p]
        later = [o for o in starts if o > e.offset]
        allowed += [(e.offset, later[0] if later else len(base.raw)), (e.record, e.record + 32)]
    stray = fast_stray_check(base.raw, new.raw, allowed)
    check(stray is None, f"байт 0x{stray:x} изменён вне изменённых файлов" if stray is not None else "")
    return unchanged


def reachable_texts(data):
    """Every non-empty text of every table is referenced by a cell (catalog rule)."""
    catalog.load_tree(data)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    ap.add_argument("--edits", nargs="+", required=True)
    ap.add_argument("--skip-table", nargs="*", default=[])
    a = ap.parse_args()
    build = os.path.abspath(os.path.join(PROJECT, a.out))
    if not os.path.basename(build).startswith("build-") or os.path.dirname(build) != os.path.abspath(PROJECT):
        sys.exit("папка вывода должна быть build-<имя> в корне проекта")
    if os.path.exists(build):
        sys.exit(f"{a.out} уже существует — выберите другое имя")
    out_par = os.path.join(build, "data", "db.judge.en.par")
    log = lambda *x: (print(*x, flush=True))
    sys.stdout.reconfigure(encoding="utf-8")
    report = {"steps": [], "warnings": []}

    def step(name, **kw):
        report["steps"].append({"step": name, **kw})
        log(f"[OK] {name}" + "".join(f"\n     {k}: {v}" for k, v in kw.items()))

    try:
        before = protected_files(build)
        base, en_arc = ParArchive(RU_PAR), ParArchive(EN_PAR)
        edits = load_edits([os.path.join(PROJECT, p) for p in a.edits], base, en_arc, set(a.skip_table))
        files = sorted({e["file"] for e in edits})
        step("правки прочитаны и проверены", edits=len(edits), tables=len(files),
             skipped_tables=a.skip_table)
        new_data, blobs, sizes, table_info = {}, {}, {}, {}
        for f in files:
            data = base.read(f)
            fe = [e for e in edits if e["file"] == f]
            same, _ = armp_write.patch(data, [])
            check(same == data, f"{f}: запись без правок изменила байты")
            compressed = base.entries[f].compressed
            if compressed:
                check(sllz_decompress(sllz_compress_v1(data)) == data, f"{f}: SLLZ без правок не обратимо")
            new, info = armp_write.patch(data, fe)
            fa, fb = flatten(armp.load(data)), flatten(armp.load(new))
            changed = diff_flat(fa, fb)
            planned = sorted(e["path"] for e in fe)
            check(changed == planned, f"{f}: изменились не те ячейки ({len(changed)} вместо {len(planned)})")
            for e in fe:
                check(fb[e["path"]] == e["encoded"].encode("utf-8"), f"{e['id']}: записано не то")
            stray = fast_stray_check(data, new[:len(data)], info["allowed"])
            check(stray is None, f"{f}: байт 0x{stray:x} изменён вне разрешённых мест" if stray is not None else "")
            try:
                reachable_texts(new)
            except catalog.Unsupported as ex:
                raise BuildError(f"{f}: после записи таблица не проходит проверку каталога: {ex}")
            if compressed:
                blob = sllz_compress_v1(new)
                check(sllz_decompress(blob) == new, f"{f}: SLLZ после правок не обратимо")
            else:
                blob = new                       # stored uncompressed in the original archive too
            new_data[f], blobs[f], sizes[f] = new, blob, len(new)
            methods = collections.Counter(m.split(";")[0].split(" #")[0] for m in info["methods"].values())
            table_info[f] = {"edits": len(fe), "methods": dict(methods), "appended_bytes": info["appended"],
                             "new_text_entries": info["new_entries"]}
            for e in fe:
                e["method"] = info["methods"][e["id"]]
            log(f"     {f}: {len(fe)} правок, {dict(methods)}, дописано {info['appended']} байт")
        step("таблицы записаны и проверены", tables=len(files))
        raw, placement = build_par(base, blobs, sizes)
        os.makedirs(os.path.dirname(out_par))
        tmp = out_par + ".tmp"
        with open(tmp, "wb") as fh:
            fh.write(raw)
        try:
            unchanged = verify_par(base, tmp, new_data)
        except Exception:
            os.remove(tmp)
            raise
        os.replace(tmp, out_par)
        moved = [p for p, x in placement.items() if x["placement"] != "на старом месте"]
        step("архив собран и проверен", path=os.path.relpath(out_par, PROJECT),
             unchanged_files=f"{unchanged} из {len(base.entries)}", size=len(raw),
             tables_moved_to_end=moved)
        font_dst = os.path.join(build, "data", FONT_REL)
        os.makedirs(os.path.dirname(font_dst), exist_ok=True)
        shutil.copyfile(os.path.join(PROJECT, "data", FONT_REL), font_dst)
        check(sha256(font_dst) == sha256(os.path.join(PROJECT, "data", FONT_REL)), "шрифт скопирован с ошибкой")
        after = protected_files(build)
        check(before == after, f"изменились защищённые файлы: {[f for f in before if before[f] != after.get(f)]}")
        step("защищённые файлы не изменились", files_checked=len(before))
        report.update(ok=True, edit_lists=a.edits, placement=placement, tables=table_info,
                      sha256={os.path.relpath(out_par, PROJECT): sha256(out_par)},
                      edits=[{k: e[k] for k in ("source", "file", "id", "category", "proposed", "method", "warnings")}
                             for e in edits])
        report["warnings"] = [f"{e['file']} {e['id']}: {w}" for e in edits for w in e["warnings"]]
        with open(os.path.join(build, "build_report.json"), "w", encoding="utf-8") as fh:
            json.dump(report, fh, ensure_ascii=False, indent=1)
        log(f"\nГотово. Предупреждений по длине/переносам: {len(report['warnings'])}")
    except (BuildError, armp_write.PatchError) as ex:
        log(f"\n[ОШИБКА] {ex}\nКандидат не собран.")
        if os.path.exists(build):          # created by this run (checked at start)
            shutil.rmtree(build)
        sys.exit(1)


if __name__ == "__main__":
    main()
