"""Minimaler PNG-Encoder/Decoder – nur Python-Standardbibliothek.

Damit braucht nikesPaint auf Kali weder Pillow noch sonstige Pakete.
"""

from __future__ import annotations

import struct
import zlib
from pathlib import Path

_SIG = b"\x89PNG\r\n\x1a\n"


def _chunk(tag: bytes, data: bytes) -> bytes:
    return (
        struct.pack(">I", len(data))
        + tag
        + data
        + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    )


def write_rgba(path: str | Path, width: int, height: int, pixels: bytearray | bytes) -> None:
    """Schreibt RGBA8-Rohdaten (len == width*height*4) als PNG."""
    if len(pixels) != width * height * 4:
        raise ValueError("Pixelpuffer passt nicht zu den Maßen")
    raw = bytearray()
    stride = width * 4
    for y in range(height):
        raw.append(0)  # Filter 0 (None)
        raw += pixels[y * stride : (y + 1) * stride]
    out = bytearray(_SIG)
    out += _chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0))
    out += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    out += _chunk(b"IEND", b"")
    Path(path).write_bytes(bytes(out))


def read_size(path: str | Path) -> tuple[int, int]:
    """Liest Breite/Höhe aus dem IHDR, ohne das ganze Bild zu dekodieren."""
    data = Path(path).read_bytes()
    if not data.startswith(_SIG):
        raise ValueError("Keine PNG-Datei")
    w, h = struct.unpack(">II", data[16:24])
    return w, h


def _paeth(a: int, b: int, c: int) -> int:
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    if pb <= pc:
        return b
    return c


def decode_rgba(path: str | Path) -> tuple[int, int, bytearray]:
    """Dekodiert ein PNG nach RGBA8. Unterstützt Bittiefe 8/16, Farbtyp 0/2/3/4/6."""
    data = Path(path).read_bytes()
    if not data.startswith(_SIG):
        raise ValueError("Keine PNG-Datei")
    pos = 8
    idat = bytearray()
    palette = b""
    trns = b""
    width = height = depth = ctype = interlace = 0
    while pos < len(data):
        (length,) = struct.unpack(">I", data[pos : pos + 4])
        tag = data[pos + 4 : pos + 8]
        body = data[pos + 8 : pos + 8 + length]
        pos += 12 + length
        if tag == b"IHDR":
            width, height, depth, ctype, _comp, _filt, interlace = struct.unpack(
                ">IIBBBBB", body
            )
        elif tag == b"PLTE":
            palette = body
        elif tag == b"tRNS":
            trns = body
        elif tag == b"IDAT":
            idat += body
        elif tag == b"IEND":
            break
    if interlace:
        raise ValueError("Interlaced PNG wird nicht unterstützt – bitte neu speichern")
    if depth not in (8, 16):
        if not (ctype == 3 and depth in (1, 2, 4)):
            raise ValueError(f"Bittiefe {depth} wird nicht unterstützt")

    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ctype]
    raw = zlib.decompress(bytes(idat))

    if ctype == 3 and depth < 8:
        bpp = 1
        stride = (width * depth + 7) // 8
    else:
        bpp = channels * (depth // 8)
        stride = width * bpp

    lines: list[bytearray] = []
    prev = bytearray(stride)
    off = 0
    for _ in range(height):
        ftype = raw[off]
        off += 1
        line = bytearray(raw[off : off + stride])
        off += stride
        if ftype == 1:
            for i in range(bpp, stride):
                line[i] = (line[i] + line[i - bpp]) & 0xFF
        elif ftype == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif ftype == 3:
            for i in range(stride):
                left = line[i - bpp] if i >= bpp else 0
                line[i] = (line[i] + ((left + prev[i]) >> 1)) & 0xFF
        elif ftype == 4:
            for i in range(stride):
                left = line[i - bpp] if i >= bpp else 0
                up_left = prev[i - bpp] if i >= bpp else 0
                line[i] = (line[i] + _paeth(left, prev[i], up_left)) & 0xFF
        elif ftype != 0:
            raise ValueError(f"Unbekannter PNG-Filter {ftype}")
        lines.append(line)
        prev = line

    out = bytearray(width * height * 4)
    step = depth // 8 if depth >= 8 else 1
    for y, line in enumerate(lines):
        for x in range(width):
            if ctype == 3:
                if depth == 8:
                    idx = line[x]
                else:
                    per = 8 // depth
                    byte = line[x // per]
                    shift = 8 - depth * (x % per + 1)
                    idx = (byte >> shift) & ((1 << depth) - 1)
                r, g, b = palette[idx * 3 : idx * 3 + 3]
                a = trns[idx] if idx < len(trns) else 255
            else:
                base = x * channels * step
                vals = [line[base + c * step] for c in range(channels)]
                if ctype == 0:
                    r = g = b = vals[0]
                    a = 255
                elif ctype == 4:
                    r = g = b = vals[0]
                    a = vals[1]
                elif ctype == 2:
                    r, g, b = vals
                    a = 255
                else:
                    r, g, b, a = vals
            o = (y * width + x) * 4
            out[o : o + 4] = bytes((r, g, b, a))
    return width, height, out
