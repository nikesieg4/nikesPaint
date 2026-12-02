#!/usr/bin/env python3
"""Wandelt ein Logo in einen pixeligen Aufnäher und schreibt nikespaint/logo.py.

    python3 tools/make_logo_patch.py bild.png [name]

Die Vorlagen zeichnen den Aufnäher mit der Operation "pix"; die Bilddaten
stecken als indizierte Pixelzeilen in der Datei, damit nichts nachgeladen
werden muss und alles offline funktioniert.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

DIGITS = "0123456789abcdefghijklmnopqrstuvwxyz"


def build(src: Path, size: int, ring: str = "#46637d", ring_w: int = 2) -> dict:
    from PIL import Image

    im = Image.open(src).convert("RGBA")
    # Rand ohne Motiv abschneiden
    px = im.load()
    bg = px[2, 2]
    w, h = im.size

    def differs(c):
        return sum(abs(a - b) for a, b in zip(c[:3], bg[:3])) > 24

    xs = [x for x in range(0, w, 3) for y in range(0, h, 3) if differs(px[x, y])]
    ys = [y for y in range(0, h, 3) for x in range(0, w, 3) if differs(px[x, y])]
    if xs and ys:
        m = 6
        im = im.crop((max(0, min(xs) - m), max(0, min(ys) - m),
                      min(w, max(xs) + m), min(h, max(ys) + m)))

    im = im.resize((size, size), Image.LANCZOS).convert("RGB")
    im = im.quantize(colors=10, method=Image.MEDIANCUT, dither=Image.NONE).convert("RGB")

    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    op = out.load()
    ip = im.load()
    r = size / 2 - 0.5
    cx = cy = (size - 1) / 2
    rr = tuple(int(ring[i:i + 2], 16) for i in (1, 3, 5))
    for y in range(size):
        for x in range(size):
            d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            if d > r:
                continue
            op[x, y] = (rr + (255,)) if d > r - ring_w else ip[x, y] + (255,)

    palette: list[str] = ["#00000000"]
    rows: list[str] = []
    for y in range(size):
        line = ""
        for x in range(size):
            px4 = op[x, y]
            key = "#00000000" if px4[3] == 0 else "#%02x%02x%02x" % px4[:3]
            if key not in palette:
                palette.append(key)
            idx = palette.index(key)
            if idx >= len(DIGITS):
                raise SystemExit("zu viele Farben – colors= verringern")
            line += DIGITS[idx]
        rows.append(line)
    return {"w": size, "h": size, "palette": palette, "rows": rows}


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    src = Path(sys.argv[1]).expanduser()
    name = sys.argv[2] if len(sys.argv) > 2 else "science"
    big = build(src, 36)
    small = build(src, 22, ring_w=1)

    def block(key, d):
        rows = ",\n            ".join(f'"{r}"' for r in d["rows"])
        pal = ", ".join(f'"{c}"' for c in d["palette"])
        return (f'    "{key}": {{\n'
                f'        "w": {d["w"]},\n        "h": {d["h"]},\n'
                f'        "palette": [{pal}],\n'
                f'        "rows": [\n            {rows},\n        ],\n    }},\n')

    out = ROOT / "nikespaint" / "logo.py"
    out.write_text(
        '"""Aufnäher für die Vorlagen – indizierte Pixeldaten, kein Nachladen nötig.\n\n'
        'Erzeugt von tools/make_logo_patch.py. Jede Zeile ist ein Pixelstreifen,\n'
        'jedes Zeichen ein Index in "palette" (Basis 36).\n"""\n\n'
        "LOGOS: dict[str, dict] = {\n"
        + block(name, big) + block(name + "_sm", small)
        + "}\n",
        encoding="utf-8")
    print(f"{out}  –  {name}: {big['w']}x{big['h']} / {len(big['palette'])} Farben, "
          f"{name}_sm: {small['w']}x{small['h']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
