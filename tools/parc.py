"""Read-only reader for RGG PARC archives (.par) with SLLZ v1/v2 decompression."""
import struct, zlib


class ParEntry:
    def __init__(self, name, path, flags, size, csize, offset, record=None):
        self.name, self.path = name, path
        self.record = record  # absolute offset of the 32-byte file record
        self.flags, self.size, self.csize, self.offset = flags, size, csize, offset

    @property
    def compressed(self):
        return bool(self.flags & 0x80000000)


class ParArchive:
    def __init__(self, path):
        self.path = path
        with open(path, "rb") as f:
            self.raw = f.read()
        d = self.raw
        if d[:4] != b"PARC":
            raise ValueError(f"{path}: not a PARC archive")
        self.endian = e = ">" if d[5] == 1 else "<"
        nfold, foff, nfile, fioff = struct.unpack_from(e + "4I", d, 0x10)
        names = [d[0x20 + i * 64:0x20 + (i + 1) * 64].split(b"\0")[0].decode("ascii", "replace")
                 for i in range(nfold + nfile)]
        folders = []
        for i in range(nfold):
            sub_n, sub_i, fn, fi = struct.unpack_from(e + "4I", d, foff + i * 32)
            folders.append((names[i], sub_n, sub_i, fn, fi))
        files = []
        for i in range(nfile):
            fl, size, csize, off, attr, offhi = struct.unpack_from(e + "6I", d, fioff + i * 32)
            files.append((names[nfold + i], fl, size, csize, off | (offhi << 32)))
        self.entries = {}

        def walk(idx, prefix):
            name, sub_n, sub_i, fn, fi = folders[idx]
            p = prefix if name in (".", "") else (prefix + name + "/")
            for k in range(fi, fi + fn):
                n, fl, size, csize, off = files[k]
                self.entries[p + n] = ParEntry(n, p + n, fl, size, csize, off, fioff + k * 32)
            for k in range(sub_i, sub_i + sub_n):
                walk(k, p)
        walk(0, "")

    def read(self, path):
        ent = self.entries[path]
        blob = self.raw[ent.offset:ent.offset + ent.csize]
        if ent.compressed or blob[:4] == b"SLLZ":
            return sllz_decompress(blob)
        return blob


def sllz_decompress(blob):
    if blob[:4] != b"SLLZ":
        raise ValueError("no SLLZ magic")
    e = ">" if blob[4] == 1 else "<"
    ver = blob[5]
    hsize, = struct.unpack_from(e + "H", blob, 6)
    dsize, csize = struct.unpack_from(e + "2I", blob, 8)
    src = blob[hsize:csize]
    if ver == 1:
        return _sllz_v1(src, dsize)
    if ver == 2:
        return _sllz_v2(src, dsize)
    raise ValueError(f"unsupported SLLZ version {ver}")


def _sllz_v1(src, dsize):
    out = bytearray()
    ip = 0
    flag = src[ip]; ip += 1
    cnt = 8
    while len(out) < dsize:
        bit = flag & 0x80
        flag = (flag << 1) & 0xFF
        cnt -= 1
        if cnt == 0:
            flag = src[ip]; ip += 1
            cnt = 8
        if bit:
            cf = src[ip] | (src[ip + 1] << 8); ip += 2
            dist = 1 + (cf >> 4)
            n = 3 + (cf & 0xF)
            start = len(out) - dist
            for j in range(n):
                out.append(out[start + j])
        else:
            out.append(src[ip]); ip += 1
    return bytes(out[:dsize])


def _sllz_v2(src, dsize):
    out = bytearray()
    ip = 0
    while ip < len(src) and len(out) < dsize:
        b0 = src[ip]
        chunk = ((b0 & 0x7F) << 16) | (src[ip + 1] << 8) | src[ip + 2]
        dchunk = ((src[ip + 3] << 8) | src[ip + 4]) + 1
        body = src[ip + 5:ip + chunk]
        if b0 & 0x80:
            out += body
        else:
            out += zlib.decompress(body)
        ip += chunk
    return bytes(out[:dsize])


def _serialize_v1(items, n, endian):
    # Mirror of the decoder: a new flag byte is read right after the 8th bit
    # of the previous one is consumed, before that item's data.
    out = bytearray([0])
    flag_pos, cnt = 0, 8
    for it in items:
        if not isinstance(it, int):
            out[flag_pos] |= 0x80 >> (8 - cnt)
        cnt -= 1
        if cnt == 0:
            flag_pos = len(out)
            out.append(0)
            cnt = 8
        if isinstance(it, int):
            out.append(it)
        else:
            dist, length = it
            cf = ((dist - 1) << 4) | (length - 3)
            out += bytes((cf & 0xFF, cf >> 8))
    header = b"SLLZ" + bytes((0 if endian == "<" else 1, 1)) + struct.pack(endian + "H", 0x10)
    header += struct.pack(endian + "2I", n, 0x10 + len(out))
    return header + bytes(out)


def sllz_compress_v1(data, endian="<", chain=64):
    """SLLZ v1 compressor, the exact inverse of _sllz_v1.

    LZ77 with distance 1..4096 and length 3..18. For every position the
    longest match is found via hash chains, then a backward dynamic program
    picks the cheapest literal/match sequence (literal = 9 bits, match = 17).
    Returns a complete SLLZ blob (16-byte header + stream).
    """
    n = len(data)
    MAXD, MAXL = 4096, 18
    mlen = [0] * n
    mdist = [0] * n
    chains = {}
    for i in range(n - 2):
        key = data[i:i + 3]
        cand = chains.get(key)
        if cand:
            lim = min(MAXL, n - i)
            best_len = best_dist = 0
            for p in reversed(cand):
                dist = i - p
                if dist > MAXD:
                    break
                l = 3
                while l < lim and data[p + l] == data[i + l]:
                    l += 1
                if l > best_len:
                    best_len, best_dist = l, dist
                    if l == lim:
                        break
            mlen[i], mdist[i] = best_len, best_dist
            cand.append(i)
            if len(cand) > chain:
                del cand[0]
        else:
            chains[key] = [i]
    # Backward DP over bit cost.
    cost = [0] * (n + 1)
    choice = [0] * n
    for i in range(n - 1, -1, -1):
        best = 9 + cost[i + 1]
        bl = 1
        L = mlen[i]
        if L >= 3:
            for l in range(3, L + 1):
                c = 17 + cost[i + l]
                if c < best:
                    best, bl = c, l
        cost[i], choice[i] = best, bl
    items = []
    i = 0
    while i < n:
        l = choice[i]
        if l == 1:
            items.append(data[i])
        else:
            items.append((mdist[i], l))
        i += l
    return _serialize_v1(items, n, endian)
