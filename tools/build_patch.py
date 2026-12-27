"""Build a test patch from the edit lists in edits/.

Base = the Russian translation archive data/db.judge.en.par (read-only).
Output = build/data/db.judge.en.par + build/data/font.judge/en/meta_ot_cond_book.dds.

Edit lists (TSV, UTF-8):
  edits/review.tsv        talk.bin lines; id = <scene>:<line>; current_ru is readable Russian
  edits/pause_others.tsv  flat tables; columns file, id = <row name>:<column name>, current_raw

Safety rules: every check runs before anything is written; the archive is
written to a temporary file, re-read from disk, verified again, and only then
renamed. Any failed check stops the build with a concrete error.

Edits are applied in place: the new (encoded) string must not be longer than
the old one; the remaining bytes are filled with NUL, so no other offset in
the table changes. Each edited table is recompressed (SLLZ v1) and goes back
into its old archive slot if it fits, otherwise it is appended at the end.

Usage:
    python -I tools/build_patch.py                       # approved lists -> build/
    python -I tools/build_patch.py --out build-batch01 \\
        --edits edits/review.tsv edits/pause_others.tsv edits/batch01.tsv

Edit ids: talk.bin uses <scene>:<line>; any other table uses the generic
catalog id (<row>:<col>[/<row>:<col>...], label = unique name or #index),
which also covers column-storage tables such as sound_auth.bin.
"""
import argparse
import collections
import csv
import hashlib
import json
import os
import shutil
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import armp  # noqa: E402
import catalog  # noqa: E402
import check_markup  # noqa: E402
import rufont  # noqa: E402
from parc import ParArchive, sllz_compress_v1, sllz_decompress  # noqa: E402

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME_DATA = r"C:\Stark_prog\Steam\steamapps\common\Judgment\runtime\media\data"
RU_PAR = os.path.join(PROJECT, "data", "db.judge.en.par")
FONT_REL = os.path.join("font.judge", "en", "meta_ot_cond_book.dds")
EDIT_LISTS = [os.path.join(PROJECT, "edits", n) for n in ("review.tsv", "pause_others.tsv")]
BUILD = os.path.join(PROJECT, "build")
OUT_PAR = os.path.join(BUILD, "data", "db.judge.en.par")
TALK = "en/talk.bin"
TALK_TEXT_COL = 3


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


def protected_files():
    """Inputs, installed game, backups and every other build: must not change."""
    files = [os.path.join(GAME_DATA, "db.judge.en.par"), os.path.join(GAME_DATA, FONT_REL)]
    roots = ["data", "out", "backup", "edits", "catalog", "review"]
    roots += [d for d in os.listdir(PROJECT) if d.startswith("build") and
              os.path.abspath(os.path.join(PROJECT, d)) != os.path.abspath(BUILD)]
    for root in roots:
        for dp, _, fns in os.walk(os.path.join(PROJECT, root)):
            files += [os.path.join(dp, f) for f in fns]
    return {f: sha256(f) for f in files}


# ---------- generic ARMP helpers ----------

def flatten(table, prefix=()):
    """{path: value} for the whole table tree. Path = (row, col, row, col, ...)."""
    out = {prefix + ("hdr",): (table.n_rows, table.n_cols, tuple(table.row_names), tuple(table.col_names))}
    for r in range(table.n_rows):
        for c in range(table.n_cols):
            v = table.raw(r, c)
            if isinstance(v, armp.ArmpTable):
                out.update(flatten(v, prefix + (r, c)))
            else:
                out[prefix + (r, c)] = v
    return out


def walk_tables(table):
    yield table
    for r in range(table.n_rows):
        for c in range(table.n_cols):
            v = table.raw(r, c)
            if isinstance(v, armp.ArmpTable):
                yield from walk_tables(v)


def text_addrs(data, table):
    p_text = struct.unpack_from("<I", data, table.offset + 0x24)[0]
    return [struct.unpack_from("<I", data, p_text + 4 * k)[0] for k in range(table.n_texts)]


def all_string_addrs(data):
    return [a for t in walk_tables(armp.load(data)) if t.n_texts for a in text_addrs(data, t)]


def text_index(data, table, row, col):
    """Text-table index stored in a string cell (both storage modes)."""
    if table.storage == 0:
        return struct.unpack_from("<I", data, table.col_ptrs[col] + 4 * row)[0]
    return struct.unpack_from("<Q", data, table.entry_ptr(row) + table.meta[col][1])[0]


ANY_USERS = object()   # sentinel: report users of a shared text instead of refusing


def string_slot(data, table, row, col, label, prefix=(), allowed=frozenset()):
    """Address, bytes and all referencing cells (full paths) of a string cell.

    A text referenced by other cells is refused unless every referencing cell
    is in `allowed` (see load_edits: the whole group must be edited to one text).
    """
    check(table.col_kind(col) == "string", f"{label}: колонка {col} не строковая")
    check(table.n_texts, f"{label}: нет таблицы текстов, запись на место не поддерживается")
    idx = text_index(data, table, row, col)
    check(idx < table.n_texts, f"{label}: индекс текста {idx} вне таблицы")
    users = [prefix + (r, c) for r in range(table.n_rows) for c in table.string_columns()
             if text_index(data, table, r, c) == idx]
    own = prefix + (row, col)
    if users != [own] and allowed is not ANY_USERS:
        check(own in allowed and set(users) <= set(allowed),
              f"{label}: текст #{idx} используется ячейками {users}, правка затронула бы чужие строки")
    addr = text_addrs(data, table)[idx]
    old = data[addr:data.index(b"\0", addr)]
    check(old == table.texts[idx], f"{label}: адрес строки не совпадает с таблицей")
    return addr, old, users


def unique_row(table, name, label):
    check(table.row_names.count(name) == 1,
          f"{label}: строка {name!r} встречается {table.row_names.count(name)} раз")
    return table.row_names.index(name)


def locate(file, data, ident, allowed=frozenset()):
    """-> (path in flatten(), addr, old bytes)."""
    return locate_users(file, data, ident, allowed)[:3]


def locate_users(file, data, ident, allowed=frozenset()):
    """-> (path, addr, old bytes, full paths of all cells referencing the same text)."""
    main = armp.load(data)
    key, sub_key = ident.rsplit(":", 1)
    if file == TALK:
        r = unique_row(main, key, ident)
        sub = main.raw(r, 1)
        line = int(sub_key)
        check(sub is not None and line < sub.n_rows, f"{ident}: такой строки нет")
        addr, old, users = string_slot(data, sub, line, TALK_TEXT_COL, ident, (r, 1), allowed)
        return (r, 1, line, TALK_TEXT_COL), addr, old, users
    # Generic catalog id: "<row>:<col>/<row>:<col>/..." where a label is the unique
    # row/column name or "#<index>" (same rules as tools/catalog.py).
    table, path = main, ()
    segs = ident.split("/")
    for k, seg in enumerate(segs):
        rl, cl = seg.rsplit(":", 1)
        r = _resolve(catalog.labels(table.row_names), rl, f"{ident}: строка {rl!r}")
        c = _resolve(catalog.labels(table.col_names), cl, f"{ident}: колонка {cl!r}")
        path += (r, c)
        if k < len(segs) - 1:
            sub = table.raw(r, c)
            check(isinstance(sub, armp.ArmpTable), f"{ident}: {seg} не подтаблица")
            table = sub
    addr, old, users = string_slot(data, table, r, c, ident, path[:-2], allowed)
    return path, addr, old, users


def _resolve(labels, label, what):
    check(labels.count(label) == 1, f"{what} не найдена однозначно")
    return labels.index(label)


def apply_edits(data, edits):
    buf = bytearray(data)
    addrs = set(all_string_addrs(data))
    for e in edits:
        _, addr, old = locate(e["file"], data, e["id"], e.get("allowed", frozenset()))
        new = e["encoded"].encode("utf-8")
        check(old == e["current_raw"].encode("utf-8"), f"{e['id']}: текущий текст не совпадает со списком правок")
        check(len(new) <= len(old), f"{e['id']}: новая строка длиннее старой ({len(new)} > {len(old)} байт)")
        check(b"\0" not in new, f"{e['id']}: NUL внутри строки")
        tail = range(addr + len(new) + 1, addr + len(old) + 1)
        check(not any(a in addrs for a in tail), f"{e['id']}: хвост строки пересекается с другой строкой")
        buf[addr:addr + len(old)] = new + b"\0" * (len(old) - len(new))
    return bytes(buf)


def load_edits(base):
    edits = []
    for path in EDIT_LISTS:
        with open(path, encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f, delimiter="\t"))
        check(rows, f"{os.path.relpath(path, PROJECT)} пуст")
        for r in rows:
            unesc = lambda s: s.replace("\\n", "\n")
            file = r.get("file") or TALK
            check(file in base.entries, f"{r['id']}: файла {file} нет в архиве")
            cpath, caddr, old, users = locate_users(file, base.read(file), r["id"], ANY_USERS)
            cur_raw = old.decode("utf-8")
            if "current_raw" in r:
                check(unesc(r["current_raw"]) == cur_raw, f"{r['id']}: current_raw не совпадает с архивом")
            else:
                check(rufont.decode(cur_raw) == unesc(r["current_ru"]), f"{r['id']}: current_ru не совпадает с архивом")
            prop = unesc(r["proposed_ru"])
            enc, rt = check_markup.roundtrip(prop)
            check(not rt, f"{r['id']}: кодирование с потерями: {rt}")
            check(not check_markup.parse_tags(enc)[1], f"{r['id']}: ошибки разметки в предложении")
            check(len(enc.encode("utf-8")) <= len(old),
                  f"{r['id']}: {len(enc.encode('utf-8'))} байт при старых {len(old)}")
            edits.append({"file": file, "id": r["id"], "current_raw": cur_raw, "proposed": prop,
                          "encoded": enc, "bytes_old": len(old), "bytes_new": len(enc.encode("utf-8")),
                          "path": cpath, "addr": caddr, "users": users})
    ids = [(e["file"], e["id"]) for e in edits]
    check(len(ids) == len(set(ids)), "в списках правок есть повторяющиеся ID")
    # Shared texts: allowed only if every cell that references the text is itself
    # edited, and all those edits write the same new text. Anything else stops the build.
    groups = collections.defaultdict(list)
    for e in edits:
        groups[(e["file"], e["addr"])].append(e)
    for (file, addr), grp in groups.items():
        users = set(grp[0]["users"])
        edited = {e["path"] for e in grp}
        ids_ = [e["id"] for e in grp]
        if len(users) == 1 and len(grp) == 1:
            grp[0]["allowed"] = frozenset()
            continue
        check(users == edited,
              f"{ids_}: общая запись текста используется ячейками {sorted(users)}, "
              f"а правятся только {sorted(edited)} — сборка остановлена")
        check(len({e["encoded"] for e in grp}) == 1,
              f"{ids_}: ячейки общей записи текста получают разный новый текст — сборка остановлена")
        for e in grp:
            e["allowed"] = frozenset(users)
            e["shared_with"] = [x for x in ids_ if x != e["id"]]
    return edits


def diff_flat(a, b):
    return sorted(k for k in set(a) | set(b) if a.get(k, "<нет>") != b.get(k, "<нет>"))


# ---------- PAR helpers ----------

def build_par(base, blobs):
    """blobs: {path: new SLLZ blob}. Returns (new archive bytes, placement info)."""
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
        fl, size, _cs, _off, attr, _hi = struct.unpack_from(e + "6I", raw, ent.record)
        check(fl & 0x80000000, f"{path} в исходном архиве не помечен как сжатый")
        struct.pack_into(e + "6I", raw, ent.record, fl, size, len(blob), off & 0xFFFFFFFF, attr, off >> 32)
        info[path] = {"compressed": len(blob), "original_compressed": ent.csize,
                      "slot": slot_end - ent.offset, "placement": where}
    return bytes(raw), info


def fast_stray_check(base_raw, new_raw, allowed):
    """Byte diff outside allowed ranges, done in chunks for speed."""
    n = min(len(base_raw), len(new_raw))
    pos = 0
    for a, b in sorted(allowed) + [(n, n)]:
        if base_raw[pos:a] != new_raw[pos:a]:
            i = next(i for i in range(pos, a) if base_raw[i] != new_raw[i])
            return i
        pos = max(pos, b)
    return None


def main():
    global BUILD, OUT_PAR, EDIT_LISTS
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default="build", help="output folder inside the project (default: build)")
    ap.add_argument("--edits", nargs="+", default=None, help="edit lists (default: the two approved lists)")
    a = ap.parse_args()
    BUILD = os.path.join(PROJECT, a.out)
    check_out = os.path.abspath(BUILD)
    if not check_out.startswith(os.path.abspath(PROJECT) + os.sep) or a.out in ("data", "out", "backup", "edits"):
        sys.exit(f"недопустимая папка вывода: {a.out}")
    OUT_PAR = os.path.join(BUILD, "data", "db.judge.en.par")
    if a.edits:
        EDIT_LISTS = [os.path.join(PROJECT, p) for p in a.edits]
    out = open(sys.stdout.fileno(), "w", encoding="utf-8", closefd=False)
    log = lambda *a: (print(*a, file=out), out.flush())
    report = {"steps": []}

    def step(name, **kw):
        report["steps"].append({"step": name, **kw})
        log(f"[OK] {name}")
        for k, v in kw.items():
            log(f"     {k}: {v}")

    try:
        before = protected_files()
        base = ParArchive(RU_PAR)
        edits = load_edits(base)
        files = sorted({e["file"] for e in edits})
        step("списки правок прочитаны", edits=len(edits), files=files)

        originals = {f: base.read(f) for f in files}
        for f, data in originals.items():
            check(len(data) == base.entries[f].size, f"{f}: размер после распаковки не совпадает")

        # 1. Round trip without edits, per file.
        for f, data in originals.items():
            same = apply_edits(data, [])
            check(same == data, f"{f}: запись без правок изменила байты")
            check(diff_flat(flatten(armp.load(data)), flatten(armp.load(same))) == [],
                  f"{f}: запись без правок изменила содержимое")
            check(sllz_decompress(sllz_compress_v1(data)) == data, f"{f}: SLLZ без правок не обратимо")
            cells = sum(1 for k in flatten(armp.load(data)) if k[-1] != "hdr")
            step(f"{f}: обратная сборка без правок", cells=cells, bytes_identical=True, sllz_roundtrip=True)

        # 2. Apply edits and check exactly the expected cells changed.
        edited, blobs = {}, {}
        for f, data in originals.items():
            fe = [e for e in edits if e["file"] == f]
            new = apply_edits(data, fe)
            check(len(new) == len(data), f"{f}: размер таблицы изменился")
            before_flat, after_flat = flatten(armp.load(data)), flatten(armp.load(new))
            expected_paths = sorted(locate(f, data, e["id"], e["allowed"])[0] for e in fe)
            changed = diff_flat(before_flat, after_flat)
            check(changed == expected_paths, f"{f}: изменились не те ячейки: {changed} вместо {expected_paths}")
            ranges = []
            for e in fe:
                p, addr, old = locate(f, data, e["id"], e["allowed"])
                ranges.append((addr, addr + len(old)))
                check(after_flat[p] == e["encoded"].encode("utf-8"), f"{e['id']}: записано не то")
                check(rufont.decode(after_flat[p].decode("utf-8")) == e["proposed"],
                      f"{e['id']}: после записи декодируется не в предложенный текст")
            # Byte-level proof: nothing but the edited strings' own bytes changed, so every
            # parameter (numbers, pointers, other strings) is identical in both storage modes.
            stray = fast_stray_check(data, new, ranges)
            check(stray is None, f"{f}: байт 0x{stray:x} изменён вне правленых строк" if stray is not None else "")
            blob = sllz_compress_v1(new)
            check(sllz_decompress(blob) == new, f"{f}: SLLZ после правок не обратимо")
            edited[f], blobs[f] = new, blob
            step(f"{f}: правки внесены", changed=[e["id"] for e in fe],
                 changed_bytes=sum(1 for x, y in zip(data, new) if x != y))

        # 3. Build archive, write to temp, verify from disk, rename.
        new_raw, placement = build_par(base, blobs)
        os.makedirs(os.path.dirname(OUT_PAR), exist_ok=True)
        tmp = OUT_PAR + ".tmp"
        with open(tmp, "wb") as fh:
            fh.write(new_raw)
        try:
            unchanged = verify_par_fast(base, tmp, edited)
        except Exception:
            os.remove(tmp)
            raise
        os.replace(tmp, OUT_PAR)
        step("архив собран и проверен", path=os.path.relpath(OUT_PAR, PROJECT),
             placement=placement, unchanged_files=f"{unchanged} из {len(base.entries)}",
             size=len(new_raw), size_same_as_base=len(new_raw) == len(base.raw))

        # 4. Font.
        font_src = os.path.join(PROJECT, "data", FONT_REL)
        font_dst = os.path.join(BUILD, "data", FONT_REL)
        os.makedirs(os.path.dirname(font_dst), exist_ok=True)
        shutil.copyfile(font_src, font_dst)
        check(sha256(font_src) == sha256(font_dst), "шрифт скопирован с ошибкой")
        step("шрифт скопирован", path=os.path.relpath(font_dst, PROJECT))

        # 5. Protected files untouched.
        after = protected_files()
        check(before == after, f"изменились защищённые файлы: {[f for f in before if before[f] != after.get(f)]}")
        step("исходные файлы, backup и установленная игра не изменились", files_checked=len(before))

        report.update(ok=True,
                      edits=[{**{k: e[k] for k in ("file", "id", "proposed", "encoded", "bytes_old", "bytes_new")},
                              "shared_text_with": e.get("shared_with", [])} for e in edits],
                      edit_lists=[os.path.relpath(p, PROJECT) for p in EDIT_LISTS],
                      sha256={os.path.relpath(OUT_PAR, PROJECT): sha256(OUT_PAR),
                              os.path.relpath(font_dst, PROJECT): sha256(font_dst)})
        with open(os.path.join(BUILD, "build_report.json"), "w", encoding="utf-8") as fh:
            json.dump(report, fh, ensure_ascii=False, indent=1)
        log("\nГотово.")
    except BuildError as ex:
        log(f"\n[ОШИБКА] {ex}\nПатч не собран.")
        sys.exit(1)


def verify_par_fast(base, path, expected):
    """Re-read the written archive; only the files in `expected` may differ.

    Besides per-file checks, every byte outside the edited files' slots and
    their 32-byte records (header, name table, all other data) must be identical.
    """
    new = ParArchive(path)
    check(set(new.entries) == set(base.entries), "список файлов архива изменился")
    unchanged = 0
    for p, e in base.entries.items():
        n = new.entries[p]
        if p in expected:
            check(n.size == e.size and n.compressed and n.record == e.record, f"{p}: неверная запись")
            check(new.read(p) == expected[p], f"{p}: распаковывается не в то, что ожидалось")
            continue
        check((n.flags, n.size, n.csize, n.offset, n.record) == (e.flags, e.size, e.csize, e.offset, e.record),
              f"{p}: запись в таблице файлов изменилась")
        check(new.raw[n.offset:n.offset + n.csize] == base.raw[e.offset:e.offset + e.csize],
              f"{p}: данные файла изменились")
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


if __name__ == "__main__":
    main()
