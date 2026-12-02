#!/usr/bin/env python3
"""Erzeugt die leeren Vorlagen-PNGs in templates/.

Die Flächen sitzen exakt auf den Koordinaten der offiziellen Roblox-Vorlage,
die Grafik selbst ist eigenständig gezeichnet. Nur Standardbibliothek nötig.

    python3 tools/generate_templates.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from nikespaint import pngtools, templates  # noqa: E402

# 5x7-Bitmapschrift (nur was für die Beschriftung gebraucht wird)
FONT = {
    'A': '01110 10001 10001 11111 10001 10001 10001',
    'B': '11110 10001 10001 11110 10001 10001 11110',
    'C': '01110 10001 10000 10000 10000 10001 01110',
    'D': '11110 10001 10001 10001 10001 10001 11110',
    'E': '11111 10000 10000 11110 10000 10000 11111',
    'F': '11111 10000 10000 11110 10000 10000 10000',
    'G': '01110 10001 10000 10111 10001 10001 01111',
    'H': '10001 10001 10001 11111 10001 10001 10001',
    'I': '11111 00100 00100 00100 00100 00100 11111',
    'J': '00111 00010 00010 00010 00010 10010 01100',
    'K': '10001 10010 10100 11000 10100 10010 10001',
    'L': '10000 10000 10000 10000 10000 10000 11111',
    'M': '10001 11011 10101 10101 10001 10001 10001',
    'N': '10001 11001 10101 10011 10001 10001 10001',
    'O': '01110 10001 10001 10001 10001 10001 01110',
    'P': '11110 10001 10001 11110 10000 10000 10000',
    'R': '11110 10001 10001 11110 10100 10010 10001',
    'S': '01111 10000 10000 01110 00001 00001 11110',
    'T': '11111 00100 00100 00100 00100 00100 00100',
    'U': '10001 10001 10001 10001 10001 10001 01110',
    'V': '10001 10001 10001 10001 10001 01010 00100',
    'W': '10001 10001 10001 10101 10101 11011 10001',
    'X': '10001 10001 01010 00100 01010 10001 10001',
    'Y': '10001 10001 01010 00100 00100 00100 00100',
    'Z': '11111 00001 00010 00100 01000 10000 11111',
    '0': '01110 10011 10101 10101 10101 11001 01110',
    '1': '00100 01100 00100 00100 00100 00100 01110',
    '2': '01110 10001 00001 00110 01000 10000 11111',
    '3': '11110 00001 00001 01110 00001 00001 11110',
    '4': '00010 00110 01010 10010 11111 00010 00010',
    '5': '11111 10000 11110 00001 00001 10001 01110',
    '6': '00110 01000 10000 11110 10001 10001 01110',
    '7': '11111 00001 00010 00100 01000 01000 01000',
    '8': '01110 10001 10001 01110 10001 10001 01110',
    '9': '01110 10001 10001 01111 00001 00010 01100',
    '-': '00000 00000 00000 11111 00000 00000 00000',
    '.': '00000 00000 00000 00000 00000 01100 01100',
    'x': '00000 00000 10001 01010 00100 01010 10001',
    ' ': '00000 00000 00000 00000 00000 00000 00000',
}


class Img:
    def __init__(self, w, h, bg=(227, 227, 227, 255)):
        self.w, self.h = w, h
        self.px = bytearray(bytes(bg) * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 4
            self.px[i:i + 4] = bytes(c)

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, c)

    def frame(self, x, y, w, h, c, t=1):
        self.rect(x, y, w, t, c); self.rect(x, y + h - t, w, t, c)
        self.rect(x, y, t, h, c); self.rect(x + w - t, y, t, h, c)

    def hline_dashed(self, x, y, w, c, on=4, off=4):
        i = 0
        while i < w:
            self.rect(x + i, y, min(on, w - i), 1, c)
            i += on + off

    def text(self, x, y, s, c, scale=2):
        cx = x
        for ch in s.upper() if s.upper() in FONT or True else s:
            rows = FONT.get(ch) or FONT.get(ch.upper()) or FONT[' ']
            for ry, row in enumerate(rows.split()):
                for rx, bit in enumerate(row):
                    if bit == '1':
                        self.rect(cx + rx * scale, y + ry * scale, scale, scale, c)
            cx += 6 * scale
        return cx - x

    def text_w(self, s, scale=2):
        return len(s) * 6 * scale - scale


def hex2rgba(h):
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def shade(c, f):
    return (int(c[0] * f), int(c[1] * f), int(c[2] * f), 255)


def build(template_id: str, out: Path) -> Path:
    tpl = templates.get(template_id)
    im = Img(tpl['width'], tpl['height'])
    white = (255, 255, 255, 255)
    dim = (150, 150, 150, 255)

    for f in tpl['faces']:
        col = hex2rgba(f['color'])
        im.rect(f['x'], f['y'], f['w'], f['h'], col)
        im.frame(f['x'], f['y'], f['w'], f['h'], shade(col, 0.82), 1)
        sc = 3 if min(f['w'], f['h']) >= 100 else 2
        label = f['face']
        tw = im.text_w(label, sc)
        im.text(f['x'] + (f['w'] - tw) // 2, f['y'] + (f['h'] - 7 * sc) // 2, label, white, sc)

    for g in tpl.get('guides', []):
        im.hline_dashed(g['x'], g['y'], g['w'], (255, 255, 255, 255))

    # Gruppen-Beschriftung und Kopfzeile
    if template_id in ('shirt', 'pants'):
        labels = tpl['groupLabels']
        im.text(372, 24, 'TORSO', dim, 3)
        name = labels['right'].replace('RECHTER ', '').replace('RECHTES ', '')
        im.text(19, 505, labels['right'].upper(), dim, 2)
        im.text(390, 505, labels['left'].upper(), dim, 2)
        im.text(372, 220, 'ROBLOX ' + template_id.upper(), (90, 90, 90, 255), 2)
        im.text(372, 240, f"{tpl['width']}x{tpl['height']} PIXEL", dim, 2)
        im.text(372, 258, 'NIKESPAINT', dim, 2)
        im.text(19, 292, 'GESTRICHELT.', dim, 2)
        im.text(19, 312, 'R15 GRENZE', dim, 2)
        _ = name
    else:
        im.text(14, 14, 'T-SHIRT 512x512', (255, 255, 255, 255), 3)
        im.text(14, 44, 'NIKESPAINT VORLAGE', (255, 255, 255, 255), 2)

    out.parent.mkdir(parents=True, exist_ok=True)
    pngtools.write_rgba(out, im.w, im.h, im.px)
    return out


def main() -> int:
    root = Path(__file__).resolve().parent.parent / 'templates'
    for tid in templates.TEMPLATES:
        p = build(tid, root / f'{tid}-template.png')
        w, h = pngtools.read_size(p)
        print(f'  {p.name:<22} {w}x{h}')
    print(f'\nFertig – {root}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
