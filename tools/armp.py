"""Minimal read-only parser for Dragon Engine ARMP v2 tables (Judgment db.*.par).

Supports row/column names, the text table and both storage modes:
  mode 1 (per entry): member info gives each column's type and byte position;
  mode 0 (per column): each column is an array; only string (uint32 text index)
          and subtable (uint64 pointer) columns are read, numbers return None.
Out-of-range text indices raise ValueError instead of being guessed.
"""
import struct

# Member type IDs observed in Judgment ARMP member info -> (struct fmt, size)
MEMBER_FMT = {
    1: ("<b", 1), 2: ("<h", 2), 3: ("<H", 2), 4: ("<B", 1),
    5: ("<i", 4), 6: ("<q", 8), 7: ("<f", 4), 8: ("<d", 8),
    9: ("<I", 4), 10: ("<I", 4), 11: ("<Q", 8),
}
MT_STRING = 12
MT_TABLE = 13

# Column data type IDs (p_types), used by column storage (mode 0).
# Only these two are read; numeric columns in mode 0 are reported as None.
CT_STRING = 13   # uint32 index into the text table
CT_TABLE = 9     # uint64 pointer to a nested table
CT_NONE = 255


def _u32(d, o):
    return struct.unpack_from("<I", d, o)[0]


def _cstr(d, o):
    return d[o:d.index(b"\0", o)]


class ArmpTable:
    def __init__(self, data, offset):
        self.d = d = data
        self.offset = offset
        (self.n_rows, self.n_cols, self.n_texts, _rv, p_rownames, self.p_rowvalid,
         p_types, self.p_contents, idmode, p_text, p_colnames, _cv, p_rowidx, p_colidx,
         p_colvalid, p_sub, _x40, _x44, p_meta, _nil) = struct.unpack_from("<4i4I4I4I3Ii", d, offset)
        self.table_id = idmode & 0xFFFFFF
        self.storage = idmode >> 24
        self.row_names = ([_cstr(d, _u32(d, p_rownames + 4 * i)).decode("utf-8", "replace")
                           for i in range(self.n_rows)] if p_rownames else [None] * self.n_rows)
        self.col_names = ([_cstr(d, _u32(d, p_colnames + 4 * i)).decode("utf-8", "replace")
                           for i in range(self.n_cols)] if p_colnames else [None] * self.n_cols)
        self.texts = ([_cstr(d, _u32(d, p_text + 4 * i)) for i in range(self.n_texts)]
                      if p_text and self.n_texts else [])
        self.row_index = ([struct.unpack_from("<i", d, p_rowidx + 4 * i)[0] for i in range(self.n_rows)]
                          if p_rowidx else list(range(self.n_rows)))
        self.types = list(d[p_types:p_types + self.n_cols]) if p_types else []
        self.meta = ([struct.unpack_from("<4i", d, p_meta + 16 * i) for i in range(self.n_cols)]
                     if p_meta else [])
        if self.storage == 1:
            if not self.meta:
                raise NotImplementedError(f"table @0x{offset:x}: per-entry storage without member info")
        elif self.storage == 0:
            if not p_types and self.n_cols:
                raise NotImplementedError(f"table @0x{offset:x}: column storage without column types")
            self.col_ptrs = list(struct.unpack_from(f"<{self.n_cols}I", d, self.p_contents)) if self.n_cols else []
        else:
            raise NotImplementedError(f"table @0x{offset:x}: storage mode {self.storage} not supported")
        if not (0 <= self.n_rows < 1_000_000 and 0 <= self.n_cols < 10_000 and 0 <= self.n_texts < 10_000_000):
            raise ValueError(f"table @0x{offset:x}: implausible header")

    def entry_ptr(self, row):
        return _u32(self.d, self.p_contents + 4 * row)

    def col_kind(self, col):
        """'string', 'table', 'other' or None (column not stored)."""
        if self.storage == 0:
            t, p = self.types[col], self.col_ptrs[col]
            if t == CT_NONE or not p:
                return None
            return {CT_STRING: "string", CT_TABLE: "table"}.get(t, "other")
        mtype, pos = self.meta[col][:2]
        if pos < 0:
            return None
        return {MT_STRING: "string", MT_TABLE: "table"}.get(mtype, "other")

    def _raw_columnar(self, row, col):
        kind = self.col_kind(col)
        base = self.col_ptrs[col] if kind else 0
        if kind == "string":
            idx = struct.unpack_from("<I", self.d, base + 4 * row)[0]
            if not self.texts and idx in (0, 0xFFFFFFFF):
                return b""          # table without texts: 0 / -1 mean "no string"
            if idx >= len(self.texts):
                raise ValueError(f"table @0x{self.offset:x}: text index {idx} out of range")
            return self.texts[idx]
        if kind == "table":
            p = struct.unpack_from("<Q", self.d, base + 8 * row)[0]
            return ArmpTable(self.d, p) if p else None
        return None

    def raw(self, row, col):
        """Value of a cell: int for numbers, bytes for text, ArmpTable for subtables."""
        if self.storage == 0:
            return self._raw_columnar(row, col)
        mtype, pos = self.meta[col][0], self.meta[col][1]
        if pos < 0:
            return None
        base = self.entry_ptr(row) + pos
        if mtype == MT_STRING:
            idx = struct.unpack_from("<Q", self.d, base)[0]
            if idx < len(self.texts) or (idx == 0 and not self.texts):
                return self.texts[idx] if self.texts else b""
            raise ValueError(f"table @0x{self.offset:x}: text index {idx} out of range")
        if mtype == MT_TABLE:
            p = struct.unpack_from("<Q", self.d, base)[0]
            return ArmpTable(self.d, p) if p else None
        if mtype in MEMBER_FMT:
            fmt, _ = MEMBER_FMT[mtype]
            return struct.unpack_from(fmt, self.d, base)[0]
        return ("?", mtype, self.d[base:base + 8])

    def string_columns(self):
        return [c for c in range(self.n_cols) if self.col_kind(c) == "string"]


def load(data):
    if data[:4] != b"armp":
        raise ValueError("not an armp file")
    return ArmpTable(data, _u32(data, 0x10))
