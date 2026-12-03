"""Minimaler Leser für Roblox-Modelldateien (.rbxm, Binärformat).

Liest Klassen, Instanzen und die Eigenschaften, die für Maßnahmen am
Modell gebraucht werden: Vector3, CFrame, Float, String, Bool, Enum.
Reicht aus, um Größen und Anbaupunkte eines Rigs auszumessen.
"""

from __future__ import annotations

import struct
import sys
from pathlib import Path

MAGIC = b"<roblox!\x89\xff\r\n\x1a\n"


def lz4_block(src: bytes, out_len: int) -> bytes:
    dst = bytearray()
    i = 0
    while i < len(src) and len(dst) < out_len:
        tok = src[i]; i += 1
        ln = tok >> 4
        if ln == 15:
            while True:
                b = src[i]; i += 1; ln += b
                if b != 255:
                    break
        dst += src[i:i + ln]; i += ln
        if i + 1 >= len(src):
            break
        off = src[i] | (src[i + 1] << 8); i += 2
        ml = tok & 0xF
        if ml == 15:
            while True:
                b = src[i]; i += 1; ml += b
                if b != 255:
                    break
        ml += 4
        start = len(dst) - off
        for k in range(ml):
            dst.append(dst[start + k])
    return bytes(dst)


def _deinterleave(data: bytes, n: int, width: int = 4) -> list[int]:
    out = []
    for i in range(n):
        val = 0
        for b in range(width):
            val = (val << 8) | data[b * n + i]
        out.append(val)
    return out


def _rbxfloat(bits: int) -> float:
    bits = ((bits >> 1) | ((bits & 1) << 31)) & 0xFFFFFFFF
    return struct.unpack(">f", struct.pack(">I", bits))[0]


def _untag_int(v: int) -> int:
    v &= 0xFFFFFFFF
    return (v >> 1) ^ (-(v & 1))


class Reader:
    def __init__(self, data: bytes):
        self.d = data
        self.p = 0

    def take(self, n: int) -> bytes:
        b = self.d[self.p:self.p + n]; self.p += n
        return b

    def u32(self) -> int:
        return struct.unpack("<I", self.take(4))[0]

    def i32(self) -> int:
        return struct.unpack("<i", self.take(4))[0]

    def u8(self) -> int:
        return self.take(1)[0]

    def string(self) -> str:
        return self.take(self.u32()).decode("utf-8", "replace")


def parse(path: str | Path) -> dict:
    raw = Path(path).read_bytes()
    if not raw.startswith(MAGIC):
        raise ValueError("keine binäre .rbxm-Datei")
    pos = len(MAGIC)
    _ver, n_cls, n_inst = struct.unpack("<HII", raw[pos:pos + 10])
    pos += 10 + 8

    classes: dict[int, dict] = {}
    instances: dict[int, dict] = {}

    while pos < len(raw):
        name = raw[pos:pos + 4]
        clen, ulen = struct.unpack("<II", raw[pos + 4:pos + 12])
        pos += 16
        body = raw[pos:pos + (clen if clen else ulen)]
        pos += clen if clen else ulen
        if clen:
            body = lz4_block(body, ulen)
        if name == b"INST":
            r = Reader(body)
            idx = r.u32(); cname = r.string(); r.u8()
            cnt = r.u32()
            ids = _deinterleave(r.take(cnt * 4), cnt)
            ref = 0; refs = []
            for v in ids:
                ref += _untag_int(v); refs.append(ref)
            classes[idx] = {"name": cname, "refs": refs}
            for rr in refs:
                instances[rr] = {"class": cname, "props": {}}
        elif name == b"PROP":
            r = Reader(body)
            cidx = r.u32(); pname = r.string(); ptype = r.u8()
            cls = classes.get(cidx)
            if not cls:
                continue
            refs = cls["refs"]; cnt = len(refs)
            try:
                vals = _read_prop(r, ptype, cnt)
            except Exception:
                continue
            if vals is None:
                continue
            for rr, v in zip(refs, vals):
                instances[rr]["props"][pname] = v
        elif name == b"PRNT":
            r = Reader(body)
            r.u8(); cnt = r.u32()
            ch = _deinterleave(r.take(cnt * 4), cnt)
            pa = _deinterleave(r.take(cnt * 4), cnt)
            c = p = 0
            for a, b in zip(ch, pa):
                c += _untag_int(a); p += _untag_int(b)
                if c in instances:
                    instances[c]["parent"] = p
        elif name == b"END\x00":
            break
    return {"classes": classes, "instances": instances}


def _read_prop(r: Reader, ptype: int, cnt: int):
    if ptype == 0x01:                                   # String
        return [r.string() for _ in range(cnt)]
    if ptype == 0x02:                                   # Bool
        return [bool(r.u8()) for _ in range(cnt)]
    if ptype == 0x03:                                   # Int32
        return [_untag_int(v) for v in _deinterleave(r.take(cnt * 4), cnt)]
    if ptype == 0x04:                                   # Float32
        return [_rbxfloat(v) for v in _deinterleave(r.take(cnt * 4), cnt)]
    if ptype == 0x05:                                   # Float64
        return list(struct.unpack("<" + "d" * cnt, r.take(cnt * 8)))
    if ptype == 0x0E:                                   # Vector3
        ax = [[_rbxfloat(v) for v in _deinterleave(r.take(cnt * 4), cnt)]
              for _ in range(3)]
        return list(zip(*ax))
    if ptype == 0x10:                                   # CFrame
        rots, p0 = [], r.p
        for _ in range(cnt):
            kind = r.u8()
            rots.append(None if kind else
                        [struct.unpack("<f", r.take(4))[0] for _ in range(9)])
        ax = [[_rbxfloat(v) for v in _deinterleave(r.take(cnt * 4), cnt)]
              for _ in range(3)]
        _ = p0
        return [{"pos": p, "rot": q} for p, q in zip(zip(*ax), rots)]
    if ptype == 0x12:                                   # Enum / Token
        return _deinterleave(r.take(cnt * 4), cnt)
    return None


def dump(path):
    doc = parse(path)
    for ref, inst in doc["instances"].items():
        print(f"\n=== {inst['class']}  (ref {ref})")
        for k, v in sorted(inst["props"].items()):
            if isinstance(v, tuple):
                v = "(" + ", ".join(f"{x:.4f}" for x in v) + ")"
            elif isinstance(v, dict):
                v = "pos (" + ", ".join(f"{x:.4f}" for x in v["pos"]) + ")"
            elif isinstance(v, float):
                v = f"{v:.4f}"
            s = str(v)
            if len(s) > 70:
                s = s[:70] + "…"
            print(f"    {k:<28}{s}")


if __name__ == "__main__":
    dump(sys.argv[1])
