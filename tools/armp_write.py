"""Safe text patching for Dragon Engine ARMP tables (both storage modes).

Strategy — never rebuild a table, only patch it:
  * in place   : the new string fits into the old one and no other text-table
                 entry anywhere in the file points into those bytes;
  * re-point   : otherwise the new string is appended at the end of the file and
                 the text-table entry (uint32 pointer) is redirected to it;
  * new entry  : if a text entry is shared with cells that are NOT edited (or the
                 edited cells want different texts), each edited cell gets its own
                 new text entry. The table's pointer array is copied to the end of
                 the file with the extra entries, and the header fields
                 "text count" (+0x08) and "text table pointer" (+0x24) are updated;
                 the cell's index field is rewritten.
Old strings are left where they were. Every byte of the original file that is
modified is recorded in `allowed` so the caller can prove nothing else changed.
"""
import collections
import struct

import armp
import catalog

TALK = "en/talk.bin"
TALK_TEXT_COL = 3


class PatchError(Exception):
    pass


def _check(cond, msg):
    if not cond:
        raise PatchError(msg)


def text_index_field(table, row, col):
    """(offset, size) of the index field of a string cell."""
    if table.storage == 0:
        return table.col_ptrs[col] + 4 * row, 4
    return table.entry_ptr(row) + table.meta[col][1], 8


def read_index(data, table, row, col):
    off, size = text_index_field(table, row, col)
    return struct.unpack_from("<I" if size == 4 else "<Q", data, off)[0]


def text_ptr_table(data, table):
    return struct.unpack_from("<I", data, table.offset + 0x24)[0]


def resolve(data, file, ident):
    """-> (path, table, row, col) for a catalog id (talk.bin: <scene>:<line>)."""
    main = armp.load(data)
    if file == TALK and "/" not in ident:
        scene, line = ident.rsplit(":", 1)
        _check(main.row_names.count(scene) == 1, f"{ident}: сцена не найдена однозначно")
        r = main.row_names.index(scene)
        sub = main.raw(r, 1)
        line = int(line)
        _check(sub is not None and line < sub.n_rows, f"{ident}: такой строки нет")
        return (r, 1, line, TALK_TEXT_COL), sub, line, TALK_TEXT_COL
    table, path = main, ()
    segs = ident.split("/")
    for k, seg in enumerate(segs):
        rl, cl = seg.rsplit(":", 1)
        rlab, clab = catalog.labels(table.row_names), catalog.labels(table.col_names)
        _check(rlab.count(rl) == 1 and clab.count(cl) == 1, f"{ident}: {seg} не найдено однозначно")
        r, c = rlab.index(rl), clab.index(cl)
        path += (r, c)
        if k < len(segs) - 1:
            sub = table.raw(r, c)
            _check(isinstance(sub, armp.ArmpTable), f"{ident}: {seg} не подтаблица")
            table = sub
    _check(table.col_kind(c) == "string", f"{ident}: ячейка не строковая")
    return path, table, r, c


def all_tables(main):
    out, stack = [], [main]
    while stack:
        t = stack.pop()
        out.append(t)
        for r in range(t.n_rows):
            for c in range(t.n_cols):
                if t.col_kind(c) == "table":
                    v = t.raw(r, c)
                    if v is not None:
                        stack.append(v)
    return out


def patch(data, edits):
    """edits: dicts with file, id, current_raw, encoded. Returns (new bytes, info).

    info: allowed (list of (start, end) ranges in the original that may differ),
          per-edit method, created entries, appended byte count.
    """
    main = armp.load(data)
    tables = {t.offset: t for t in all_tables(main)}
    # global map: string start address -> list of (table offset, text index)
    owners = collections.defaultdict(list)
    for t in tables.values():
        if t.n_texts:
            p = text_ptr_table(data, t)
            for k in range(t.n_texts):
                owners[struct.unpack_from("<I", data, p + 4 * k)[0]].append((t.offset, k))
    starts = sorted(owners)

    buf = bytearray(data)
    allowed, methods = [], {}
    tail = bytearray()                      # appended after the original data

    def append(blob, align=1):
        pad = (-(len(data) + len(tail))) % align
        tail.extend(b"\0" * pad)
        pos = len(data) + len(tail)
        tail.extend(blob)
        return pos

    resolved = []
    for e in edits:
        path, table, row, col = resolve(data, e["file"], e["id"])
        _check(table.n_texts > 0, f"{e['id']}: у таблицы нет таблицы текстов")
        idx = read_index(data, table, row, col)
        _check(idx < table.n_texts, f"{e['id']}: индекс текста {idx} вне таблицы")
        addr = struct.unpack_from("<I", data, text_ptr_table(data, table) + 4 * idx)[0]
        old = data[addr:data.index(b"\0", addr)]
        _check(old == e["current_raw"].encode("utf-8"), f"{e['id']}: текущий текст не совпадает со списком правок")
        new = e["encoded"].encode("utf-8")
        _check(b"\0" not in new, f"{e['id']}: NUL внутри строки")
        resolved.append(dict(e=e, path=path, table=table, row=row, col=col, idx=idx, addr=addr, old=old, new=new))

    groups = collections.defaultdict(list)
    for x in resolved:
        groups[(x["table"].offset, x["idx"])].append(x)
    _check(len({(x["table"].offset, x["row"], x["col"]) for x in resolved}) == len(resolved),
           "одна и та же ячейка правится дважды")

    new_entries = collections.defaultdict(list)     # table offset -> [pointer, ...]
    for (toff, idx), grp in groups.items():
        t = tables[toff]
        users = {(r, c) for r in range(t.n_rows) for c in t.string_columns() if read_index(data, t, r, c) == idx}
        edited = {(x["row"], x["col"]) for x in grp}
        texts = {x["new"] for x in grp}
        entry_ptr_off = text_ptr_table(data, t) + 4 * idx
        if edited == users and len(texts) == 1:
            new, old, addr = grp[0]["new"], grp[0]["old"], grp[0]["addr"]
            # exclusive bytes: only this entry points here and no other string starts inside
            i = starts.index(addr)
            nxt = starts[i + 1] if i + 1 < len(starts) else len(data)
            exclusive = owners[addr] == [(toff, idx)] and nxt > addr + len(old)
            if len(new) <= len(old) and exclusive:
                buf[addr:addr + len(old)] = new + b"\0" * (len(old) - len(new))
                allowed.append((addr, addr + len(old)))
                how = "на месте"
            else:
                pos = append(new + b"\0")
                struct.pack_into("<I", buf, entry_ptr_off, pos)
                allowed.append((entry_ptr_off, entry_ptr_off + 4))
                how = "дописана, указатель перенаправлен" + ("" if exclusive else " (байты строки общие)")
            for x in grp:
                methods[x["e"]["id"]] = how + (f"; общая запись #{idx} у {len(users)} ячеек" if len(users) > 1 else "")
        else:
            # separate entries for the edited cells; untouched users keep the old text
            by_text = collections.defaultdict(list)
            for x in grp:
                by_text[x["new"]].append(x)
            for new, xs in by_text.items():
                pos = append(new + b"\0")
                k = t.n_texts + len(new_entries[toff])
                new_entries[toff].append(pos)
                for x in xs:
                    off, size = text_index_field(t, x["row"], x["col"])
                    struct.pack_into("<I" if size == 4 else "<Q", buf, off, k)
                    allowed.append((off, off + size))
                    methods[x["e"]["id"]] = (f"новая запись текста #{k}; прежняя #{idx} осталась у "
                                             f"{len(users - edited)} других ячеек")
    for toff, ptrs in new_entries.items():
        t = tables[toff]
        p_old = text_ptr_table(data, t)
        _check(sum(1 for o in tables.values() if o.n_texts and text_ptr_table(data, o) == p_old) == 1,
               f"таблица @0x{toff:x}: массив указателей текстов общий с другой таблицей")
        cur = bytes(buf[p_old:p_old + 4 * t.n_texts])          # includes re-pointed entries
        pos = append(cur + b"".join(struct.pack("<I", p) for p in ptrs), align=8)
        struct.pack_into("<i", buf, toff + 0x08, t.n_texts + len(ptrs))
        struct.pack_into("<I", buf, toff + 0x24, pos)
        allowed += [(toff + 0x08, toff + 0x0C), (toff + 0x24, toff + 0x28)]
    out = bytes(buf) + bytes(tail)
    return out, {"allowed": allowed, "methods": methods, "appended": len(tail),
                 "new_entries": {hex(k): len(v) for k, v in new_entries.items()}}
