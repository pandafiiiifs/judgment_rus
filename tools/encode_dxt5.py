"""Encode reviewed RGBA PNG text textures back to same-size DXT5 DDS files."""

import argparse
import struct
import zlib
from pathlib import Path


def read_rgba_png(path):
    data = Path(path).read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not PNG")
    pos, payload = 8, bytearray()
    width = height = None
    while pos < len(data):
        n = struct.unpack_from(">I", data, pos)[0]
        tag = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + n]
        if tag == b"IHDR":
            width, height, depth, kind, comp, filt, inter = struct.unpack(">IIBBBBB", body)
            if (depth, kind, comp, filt, inter) != (8, 6, 0, 0, 0):
                raise ValueError("expected noninterlaced RGBA8 PNG")
        elif tag == b"IDAT":
            payload += body
        elif tag == b"IEND":
            break
        pos += 12 + n
    raw = zlib.decompress(payload)
    stride = width * 4
    out = bytearray(width * height * 4)
    prev = bytearray(stride)
    pos = 0
    for row in range(height):
        filt = raw[pos]
        source = raw[pos + 1:pos + 1 + stride]
        pos += stride + 1
        cur = bytearray(stride)
        for i, value in enumerate(source):
            left = cur[i - 4] if i >= 4 else 0
            up = prev[i]
            upper_left = prev[i - 4] if i >= 4 else 0
            if filt == 0:
                predictor = 0
            elif filt == 1:
                predictor = left
            elif filt == 2:
                predictor = up
            elif filt == 3:
                predictor = (left + up) // 2
            elif filt == 4:
                p = left + up - upper_left
                choices = (abs(p - left), abs(p - up), abs(p - upper_left))
                predictor = (left, up, upper_left)[choices.index(min(choices))]
            else:
                raise ValueError(f"unsupported PNG row filter {filt}")
            cur[i] = (value + predictor) & 255
        out[row * stride:(row + 1) * stride] = cur
        prev = cur
    return width, height, out


def pack_565(rgb):
    r, g, b = rgb
    return (round(r * 31 / 255) << 11) | (round(g * 63 / 255) << 5) | round(b * 31 / 255)


def unpack_565(value):
    return ((value >> 11 & 31) * 255 // 31,
            (value >> 5 & 63) * 255 // 63,
            (value & 31) * 255 // 31)


def block(pixels):
    alphas = [p[3] for p in pixels]
    a0, a1 = max(alphas), min(alphas)
    if a0 == a1 and a0 > 0:
        a1 = max(0, a0 - 1)
    alpha = [a0, a1] + ([((7 - i) * a0 + i * a1) // 7 for i in range(1, 7)]
                          if a0 > a1 else
                          [((5 - i) * a0 + i * a1) // 5 for i in range(1, 5)] + [0, 255])
    a_indices = 0
    for i, p in enumerate(pixels):
        index = min(range(8), key=lambda j: abs(alpha[j] - p[3]))
        a_indices |= index << (3 * i)
    visible = [p[:3] for p in pixels if p[3] > 0] or [(0, 0, 0)]
    brightest = max(visible, key=lambda p: sum(p))
    darkest = min(visible, key=lambda p: sum(p))
    c0, c1 = pack_565(brightest), pack_565(darkest)
    if c0 <= c1:
        c0, c1 = max(c0, min(65535, c1 + 1)), min(c1, max(0, c0 - 1))
    v0, v1 = unpack_565(c0), unpack_565(c1)
    colors = [v0, v1, tuple((2 * v0[k] + v1[k]) // 3 for k in range(3)),
              tuple((v0[k] + 2 * v1[k]) // 3 for k in range(3))]
    c_indices = 0
    for i, p in enumerate(pixels):
        index = min(range(4), key=lambda j: sum((colors[j][k] - p[k]) ** 2 for k in range(3)))
        c_indices |= index << (2 * i)
    return bytes((a0, a1)) + a_indices.to_bytes(6, "little") + struct.pack("<HHI", c0, c1, c_indices)


def encode(reference, width, height, pixels):
    if reference[:4] != b"DDS " or reference[84:88] != b"DXT5":
        raise ValueError("reference must be DXT5 DDS")
    if (struct.unpack_from("<I", reference, 16)[0], struct.unpack_from("<I", reference, 12)[0]) != (width, height):
        raise ValueError("PNG and DDS dimensions differ")
    blocks_x, blocks_y = (width + 3) // 4, (height + 3) // 4
    if len(reference) != 128 + blocks_x * blocks_y * 16:
        raise ValueError("unexpected DDS size or mipmaps")
    result = bytearray(reference[:128])
    for by in range(blocks_y):
        for bx in range(blocks_x):
            rgba = []
            for y in range(4):
                for x in range(4):
                    px, py = min(width - 1, bx * 4 + x), min(height - 1, by * 4 + y)
                    at = (py * width + px) * 4
                    rgba.append(pixels[at:at + 4])
            result += block(rgba)
    return bytes(result)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("reference_dds")
    ap.add_argument("edited_png")
    ap.add_argument("output_dds")
    args = ap.parse_args()
    width, height, pixels = read_rgba_png(args.edited_png)
    result = encode(Path(args.reference_dds).read_bytes(), width, height, pixels)
    out = Path(args.output_dds)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(result)
    print(out, len(result))


if __name__ == "__main__":
    main()
