"""Decode DXT5 DDS entries for visual review. Never writes to the PAR source."""

import argparse
import struct
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from parc import ParArchive


def _color565(value):
    return ((value >> 11 & 31) * 255 // 31,
            (value >> 5 & 63) * 255 // 63,
            (value & 31) * 255 // 31)


def decode(blob):
    if blob[:4] != b"DDS " or blob[84:88] != b"DXT5":
        raise ValueError("expected DXT5 DDS")
    width, height = struct.unpack_from("<II", blob, 16)[0], struct.unpack_from("<I", blob, 12)[0]
    pixels = bytearray(width * height * 4)
    blocks_x = (width + 3) // 4
    for by in range((height + 3) // 4):
        for bx in range(blocks_x):
            offset = 128 + (by * blocks_x + bx) * 16
            alpha0, alpha1 = blob[offset:offset + 2]
            alpha_bits = int.from_bytes(blob[offset + 2:offset + 8], "little")
            alpha = [alpha0, alpha1] + (
                [((7 - i) * alpha0 + i * alpha1) // 7 for i in range(1, 7)]
                if alpha0 > alpha1 else
                [((5 - i) * alpha0 + i * alpha1) // 5 for i in range(1, 5)] + [0, 255])
            c0, c1 = struct.unpack_from("<HH", blob, offset + 8)
            color0, color1 = _color565(c0), _color565(c1)
            colors = [color0, color1,
                      tuple((2 * color0[i] + color1[i]) // 3 for i in range(3)),
                      tuple((color0[i] + 2 * color1[i]) // 3 for i in range(3))]
            color_bits = struct.unpack_from("<I", blob, offset + 12)[0]
            for i in range(16):
                x, y = bx * 4 + i % 4, by * 4 + i // 4
                if x < width and y < height:
                    pixels[(y * width + x) * 4:(y * width + x) * 4 + 4] = bytes(
                        (*colors[(color_bits >> (2 * i)) & 3], alpha[(alpha_bits >> (3 * i)) & 7]))
    return width, height, pixels


def png_chunk(tag, data):
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)


def write_png(path, width, height, pixels):
    rows = b"".join(b"\0" + pixels[y * width * 4:(y + 1) * width * 4] for y in range(height))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" +
                     png_chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)) +
                     png_chunk(b"IDAT", zlib.compress(rows, 9)) + png_chunk(b"IEND", b""))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("archive")
    ap.add_argument("entry")
    ap.add_argument("output")
    args = ap.parse_args()
    width, height, pixels = decode(ParArchive(args.archive).read(args.entry))
    write_png(Path(args.output), width, height, pixels)
    print(args.output, width, height)


if __name__ == "__main__":
    main()
