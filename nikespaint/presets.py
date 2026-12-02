"""Fertige Start-Designs ("Vorlagen"), die im Editor mit einem Klick geladen werden.

Eine Vorlage ist eine Liste von Zeichen-Operationen. Koordinaten sind immer
relativ zur jeweiligen UV-Fläche (0,0 = linke obere Ecke der Fläche).

Operationen
    fill    – ganze Zielfläche füllen
    rect    – Rechteck
    ellipse – Ellipse
    bars    – wiederholte waagerechte Streifen
Ziel ("target")
    "all" | Gruppen-Id ("torso", "right", "left") | Flächen-Id ("torso_front")
    | Liste davon
"""

from __future__ import annotations

SKIN = "#d5a06a"
JEANS = "#3f6ea8"
JEANS_DARK = "#2d5280"


def _f(target, color):
    return {"t": "fill", "target": target, "color": color}


def _r(target, x, y, w, h, color):
    return {"t": "rect", "target": target, "x": x, "y": y, "w": w, "h": h, "color": color}


def _e(target, x, y, w, h, color):
    return {"t": "ellipse", "target": target, "x": x, "y": y, "w": w, "h": h, "color": color}


def _bars(target, y, h, gap, count, color, x=None, w=None):
    op = {
        "t": "bars",
        "target": target,
        "y": y,
        "h": h,
        "gap": gap,
        "count": count,
        "color": color,
    }
    if x is not None:
        op["x"] = x
    if w is not None:
        op["w"] = w
    return op


PRESETS: list[dict] = [
    # ----------------------------------------------------------------- SHIRTS
    {
        "id": "plain",
        "type": "shirt",
        "label": "Einfarbig",
        "desc": "Sauberer Grundanstrich auf allen Flächen – idealer Startpunkt.",
        "ops": [_f("all", "#e94b3c")],
    },
    {
        "id": "tee",
        "type": "shirt",
        "label": "T-Shirt + Haut",
        "desc": "Kurze Ärmel: Oberarm im Stoff, Unterarm in Hautfarbe.",
        "ops": [
            _f("all", SKIN),
            _f("torso", "#f2f2f2"),
            _r("torso_up", 0, 0, 128, 64, SKIN),
            _r(["right_f", "right_b", "right_l", "right_r"], 0, 0, 64, 46, "#f2f2f2"),
            _r(["left_f", "left_b", "left_l", "left_r"], 0, 0, 64, 46, "#f2f2f2"),
            _f(["right_u", "left_u"], "#f2f2f2"),
            _r("torso_front", 44, 0, 40, 14, SKIN),
        ],
    },
    {
        "id": "hoodie",
        "type": "shirt",
        "label": "Hoodie",
        "desc": "Kapuzenpulli mit Bauchtasche, Kordeln und Bündchen.",
        "ops": [
            _f("all", "#2f3640"),
            _r("torso_front", 0, 0, 128, 26, "#262b33"),
            _r("torso_back", 0, 0, 128, 34, "#262b33"),
            _r("torso_up", 0, 0, 128, 64, "#262b33"),
            _r("torso_front", 56, 18, 4, 34, "#dcdde1"),
            _r("torso_front", 70, 18, 4, 30, "#dcdde1"),
            _r("torso_front", 26, 74, 76, 32, "#242931"),
            _r("torso_front", 26, 74, 76, 3, "#1b1f25"),
            _r("torso_front", 0, 112, 128, 16, "#20242b"),
            _r("torso_back", 0, 112, 128, 16, "#20242b"),
            _r(["torso_l", "torso_r"], 0, 112, 64, 16, "#20242b"),
            _r(["right_f", "right_b", "right_l", "right_r"], 0, 108, 64, 20, "#20242b"),
            _r(["left_f", "left_b", "left_l", "left_r"], 0, 108, 64, 20, "#20242b"),
        ],
    },
    {
        "id": "suit",
        "type": "shirt",
        "label": "Anzug",
        "desc": "Sakko mit Hemd, Krawatte und Einstecktuch.",
        "ops": [
            _f("all", "#1e222a"),
            _r("torso_front", 46, 0, 36, 62, "#f5f6fa"),
            _r("torso_front", 58, 10, 12, 10, "#c23616"),
            _r("torso_front", 60, 20, 8, 44, "#c23616"),
            _r("torso_front", 40, 0, 8, 56, "#171a20"),
            _r("torso_front", 80, 0, 8, 56, "#171a20"),
            _r("torso_front", 16, 44, 14, 4, "#f5f6fa"),
            _r("torso_front", 0, 100, 128, 2, "#171a20"),
            _r(["right_f", "right_b", "right_l", "right_r"], 0, 116, 64, 12, "#f5f6fa"),
            _r(["left_f", "left_b", "left_l", "left_r"], 0, 116, 64, 12, "#f5f6fa"),
            _f(["right_d", "left_d"], SKIN),
        ],
    },
    {
        "id": "stripes",
        "type": "shirt",
        "label": "Streifen-Pulli",
        "desc": "Durchgehende Ringel über Torso und Arme.",
        "ops": [
            _f("all", "#f5f6fa"),
            _bars(["torso_front", "torso_back"], 8, 14, 14, 5, "#273c75"),
            _bars(["torso_l", "torso_r"], 8, 14, 14, 5, "#273c75"),
            _bars(
                ["right_f", "right_b", "right_l", "right_r", "left_f", "left_b", "left_l", "left_r"],
                8,
                14,
                14,
                5,
                "#273c75",
            ),
            _r("torso_front", 44, 0, 40, 10, "#273c75"),
        ],
    },
    {
        "id": "jersey",
        "type": "shirt",
        "label": "Sport-Trikot",
        "desc": "Trikot mit Nummernfeld auf Brust und Rücken.",
        "ops": [
            _f("all", "#e1b12c"),
            _f(["right_f", "right_b", "right_l", "right_r", "left_f", "left_b", "left_l", "left_r"], "#2f3640"),
            _r(["right_f", "right_b", "right_l", "right_r"], 0, 0, 64, 10, "#e1b12c"),
            _r(["left_f", "left_b", "left_l", "left_r"], 0, 0, 64, 10, "#e1b12c"),
            _r("torso_front", 44, 0, 40, 12, "#2f3640"),
            _r("torso_front", 40, 34, 48, 56, "#2f3640"),
            _r("torso_back", 32, 24, 64, 72, "#2f3640"),
            _r(["torso_l", "torso_r"], 24, 0, 16, 128, "#2f3640"),
        ],
    },
    {
        "id": "jacket",
        "type": "shirt",
        "label": "Lederjacke",
        "desc": "Offene Jacke mit Reißverschluss über weißem Shirt.",
        "ops": [
            _f("all", "#20232a"),
            _r("torso_front", 48, 0, 32, 128, "#ecf0f1"),
            _r("torso_front", 44, 0, 6, 128, "#3d4450"),
            _r("torso_front", 78, 0, 6, 128, "#3d4450"),
            _r("torso_front", 62, 0, 4, 128, "#8d95a5"),
            _r("torso_front", 10, 60, 24, 6, "#3d4450"),
            _r("torso_front", 94, 60, 24, 6, "#3d4450"),
            _r(["right_f", "right_b", "right_l", "right_r"], 0, 112, 64, 16, "#3d4450"),
            _r(["left_f", "left_b", "left_l", "left_r"], 0, 112, 64, 16, "#3d4450"),
        ],
    },
    # ------------------------------------------------------------------ PANTS
    {
        "id": "jeans",
        "type": "pants",
        "label": "Jeans",
        "desc": "Blaue Jeans mit Gürtel, Taschen und Turnschuhen.",
        "ops": [
            _f("all", JEANS),
            _r("torso_front", 0, 0, 128, 10, "#2b2b2b"),
            _r("torso_back", 0, 0, 128, 10, "#2b2b2b"),
            _r(["torso_l", "torso_r"], 0, 0, 64, 10, "#2b2b2b"),
            _r("torso_front", 58, 0, 12, 10, "#c9a227"),
            _r("torso_front", 10, 18, 26, 22, JEANS_DARK),
            _r("torso_front", 92, 18, 26, 22, JEANS_DARK),
            _r("torso_front", 62, 14, 4, 114, JEANS_DARK),
            _r(["right_f", "right_b", "right_l", "right_r"], 0, 100, 64, 28, "#f5f6fa"),
            _r(["left_f", "left_b", "left_l", "left_r"], 0, 100, 64, 28, "#f5f6fa"),
            _r(["right_f", "right_b", "right_l", "right_r"], 0, 100, 64, 5, "#2f3640"),
            _r(["left_f", "left_b", "left_l", "left_r"], 0, 100, 64, 5, "#2f3640"),
            _f(["right_d", "left_d"], "#2f3640"),
        ],
    },
    {
        "id": "jogger",
        "type": "pants",
        "label": "Jogginghose",
        "desc": "Trainingshose mit Seitenstreifen und Bündchen.",
        "ops": [
            _f("all", "#4b545f"),
            _r("torso_front", 0, 0, 128, 8, "#353c45"),
            _r("torso_back", 0, 0, 128, 8, "#353c45"),
            _r(["torso_l", "torso_r"], 0, 0, 64, 8, "#353c45"),
            _r("torso_front", 54, 6, 20, 4, "#f5f6fa"),
            _r("torso_r", 24, 8, 14, 120, "#f5f6fa"),
            _r("torso_l", 24, 8, 14, 120, "#f5f6fa"),
            _r("right_r", 24, 0, 14, 110, "#f5f6fa"),
            _r("left_l", 24, 0, 14, 110, "#f5f6fa"),
            _r(["right_f", "right_b", "right_l", "right_r"], 102, 0, 64, 10, "#353c45"),
            _r(["right_f", "right_b", "right_l", "right_r"], 0, 100, 64, 10, "#353c45"),
            _r(["left_f", "left_b", "left_l", "left_r"], 0, 100, 64, 10, "#353c45"),
            _r(["right_f", "right_b", "right_l", "right_r"], 0, 110, 64, 18, "#1e2228"),
            _r(["left_f", "left_b", "left_l", "left_r"], 0, 110, 64, 18, "#1e2228"),
            _f(["right_d", "left_d"], "#1e2228"),
        ],
    },
    {
        "id": "shorts",
        "type": "pants",
        "label": "Shorts",
        "desc": "Kurze Hose mit nackten Beinen und Schuhen.",
        "ops": [
            _f("all", SKIN),
            _f("torso", "#7f8fa6"),
            _r(["right_f", "right_b", "right_l", "right_r"], 0, 0, 64, 42, "#7f8fa6"),
            _r(["left_f", "left_b", "left_l", "left_r"], 0, 0, 64, 42, "#7f8fa6"),
            _f(["right_u", "left_u"], "#7f8fa6"),
            _r(["right_f", "right_b", "right_l", "right_r"], 0, 40, 64, 3, "#5d6b7e"),
            _r(["left_f", "left_b", "left_l", "left_r"], 0, 40, 64, 3, "#5d6b7e"),
            _r(["right_f", "right_b", "right_l", "right_r"], 0, 106, 64, 22, "#c23616"),
            _r(["left_f", "left_b", "left_l", "left_r"], 0, 106, 64, 22, "#c23616"),
            _f(["right_d", "left_d"], "#2f3640"),
        ],
    },
    {
        "id": "suitpants",
        "type": "pants",
        "label": "Anzughose",
        "desc": "Passend zum Anzug: Bügelfalte und schwarze Schuhe.",
        "ops": [
            _f("all", "#1e222a"),
            _r("torso_front", 0, 0, 128, 8, "#15181e"),
            _r("torso_front", 36, 10, 2, 118, "#2a2f38"),
            _r("torso_front", 90, 10, 2, 118, "#2a2f38"),
            _r("right_f", 30, 0, 2, 112, "#2a2f38"),
            _r("left_f", 30, 0, 2, 112, "#2a2f38"),
            _r(["right_f", "right_b", "right_l", "right_r"], 0, 112, 64, 16, "#0d0f12"),
            _r(["left_f", "left_b", "left_l", "left_r"], 0, 112, 64, 16, "#0d0f12"),
            _f(["right_d", "left_d"], "#0d0f12"),
        ],
    },
    # ---------------------------------------------------------------- T-SHIRT
    {
        "id": "badge",
        "type": "tshirt",
        "label": "Button / Badge",
        "desc": "Runder Aufnäher in der Mitte – Platz für dein Logo.",
        "ops": [
            _f("all", "#00000000"),
            _e("decal_front", 96, 96, 320, 320, "#e94b3c"),
            _e("decal_front", 126, 126, 260, 260, "#f5f6fa"),
            _e("decal_front", 156, 156, 200, 200, "#e94b3c"),
        ],
    },
    {
        "id": "frame",
        "type": "tshirt",
        "label": "Rahmen",
        "desc": "Rahmen mit freier Fläche – gut für Text oder Pixelart.",
        "ops": [
            _f("all", "#f5f6fa"),
            _r("decal_front", 24, 24, 464, 464, "#2f3640"),
            _r("decal_front", 48, 48, 416, 416, "#f5f6fa"),
            _r("decal_front", 48, 400, 416, 64, "#2f3640"),
        ],
    },
]


# ───────────────────────── CORVANE R&D Site 07 ─────────────────────────
# Dienstkleidung nach dem Zonenmodell des Personalhandbuchs:
#   Zone A  keine Containment-Stufe  -> Service Dress
#   Zone B  CL-2                     -> Gown, Handschuhe, FFP3
#   Zone C  CL-3                     -> Full Body Suit, doppelte Handschuhe
#   Zone D  CL-4                     -> Pressure Suit an Fremdluft
# Hausfarben weiß/rot, Ausweis sichtbar am Suit-Carrier (SC-3: weiß,
# dunkelgrauer Rand).

CRV_RED = "#c0392b"
CRV_RED_DARK = "#9e2b25"
CRV_SLATE = "#343a40"
CRV_SLATE_DK = "#232931"

# Gliedmaßen – dieselben Flächen-Ids gelten beim Shirt für die Arme
# und bei der Hose für die Beine.
LIMBS = ["right_f", "right_b", "right_l", "right_r",
         "left_f", "left_b", "left_l", "left_r"]
LIMB_TOP = ["right_u", "left_u"]
LIMB_BOTTOM = ["right_d", "left_d"]
TORSO_WALL = ["torso_front", "torso_back", "torso_l", "torso_r"]


def _badge(face, x, y, edge="#4a5159", card="#f2f4f6"):
    """Sichtbarer Ausweis: weiße Karte mit dunkelgrauem Rand (SC-3)."""
    return [
        _r(face, x, y, 26, 20, edge),
        _r(face, x + 2, y + 2, 22, 16, card),
        _r(face, x + 4, y + 5, 8, 8, "#8d959d"),
        _r(face, x + 14, y + 6, 8, 2, "#6c747c"),
        _r(face, x + 14, y + 10, 8, 2, "#6c747c"),
    ]


def _flat(*groups):
    out = []
    for g in groups:
        out.extend(g)
    return out


GRP = "CORVANE R&D · Site 07"

# ── Zeichenhilfen für die detaillierten Uniformen ──────────────────────
def _poly(target, pts, color):
    return {"t": "poly", "target": target, "pts": pts, "color": color}


def _line(target, pts, color, lw=2, cap="butt", dash=None):
    op = {"t": "line", "target": target, "pts": pts, "color": color, "lw": lw, "cap": cap}
    if dash:
        op["dash"] = dash
    return op


def _ring(target, x, y, w, h, color, lw=2):
    return {"t": "ring", "target": target, "x": x, "y": y, "w": w, "h": h,
            "color": color, "lw": lw}


def _stitch(target, x, y, length, color, dir="h", on=3, off=3, lw=1):
    return {"t": "stitch", "target": target, "x": x, "y": y, "len": length,
            "color": color, "dir": dir, "on": on, "off": off, "lw": lw}


def _grad(target, x, y, w, h, stops, frm, to):
    return {"t": "grad", "target": target, "x": x, "y": y, "w": w, "h": h,
            "stops": stops, "from": frm, "to": to}


def _vbars(target, x, y, w, h, gap, count, color):
    return {"t": "vbars", "target": target, "x": x, "y": y, "w": w, "h": h,
            "gap": gap, "count": count, "color": color}


def _ao(target, color="#00000030", d=12):
    """Weiche Kantenabdunklung – gibt jeder Fläche Tiefe."""
    return {"t": "ao", "target": target, "color": color, "d": d}


def _shadeV(target, w, h, top="#ffffff12", bottom="#00000026"):
    return _grad(target, 0, 0, w, h, [(0.0, top), (0.45, "#00000000"), (1.0, bottom)],
                 (0, 0), (0, h))


def _folds(target, ys, w=128, color="#00000014"):
    """Angedeutete Stofffalten als weiche Querschatten."""
    return [_grad(target, 0, y, w, 6, [(0, "#00000000"), (0.5, color), (1, "#00000000")],
                  (0, y), (0, y + 6)) for y in ys]


def _badge(face, x, y, edge="#3f464e", card="#f3f5f7"):
    """Sichtbarer Dienstausweis, SC-3: weiße Karte mit dunkelgrauer Kante."""
    return [
        _r(face, x + 11, y - 4, 6, 4, "#5b6671"),          # Clip
        _r(face, x, y, 28, 24, edge),
        _r(face, x + 1, y + 1, 26, 22, card),
        _r(face, x + 3, y + 3, 10, 12, "#aeb7c0"),         # Lichtbild
        _r(face, x + 5, y + 4, 6, 5, "#7c8894"),
        _r(face, x + 4, y + 10, 8, 4, "#7c8894"),
        _r(face, x + 15, y + 4, 10, 2, "#69737d"),         # Zeilen
        _r(face, x + 15, y + 8, 10, 2, "#69737d"),
        _r(face, x + 15, y + 12, 7, 2, "#9aa4ae"),
        _vbars(face, x + 3, y + 17, 1, 4, 1, 11, "#2c3239"),  # Strichcode
        _r(face, x, y + 21, 28, 3, "#2f353c"),             # dunkelgraue Kante
    ]


def _zonemark(face, x, y, color, letter_bars):
    """Zonenmarke: farbiges Schild, weißes Feld, Zonenbuchstabe."""
    out = [
        _r(face, x, y, 30, 30, "#2b3138"),
        _r(face, x + 1, y + 1, 28, 28, color),
        _r(face, x + 4, y + 4, 22, 22, "#f4f6f8"),
    ]
    for bx, by, bw, bh in letter_bars:
        out.append(_r(face, x + 7 + bx, y + 7 + by, bw, bh, color))
    return out


# Buchstabenbalken auf 16x16 für die Zonenmarken
L_A = [(0, 4, 4, 12), (12, 4, 4, 12), (3, 0, 10, 4), (4, 7, 8, 3)]
L_B = [(0, 0, 4, 16), (3, 0, 10, 4), (3, 6, 9, 3), (3, 12, 10, 4),
       (11, 3, 5, 4), (11, 9, 5, 4)]
L_C = [(0, 0, 4, 16), (3, 0, 13, 4), (3, 12, 13, 4)]
L_D = [(0, 0, 4, 16), (3, 0, 10, 4), (3, 12, 10, 4), (11, 3, 5, 10)]

SKIN_HAND = "#d8a878"

# ── Farbwelten ─────────────────────────────────────────────────────────
SD = "#3b434b"          # Service Dress, Sakkostoff
SD_D = "#2a3036"
SD_L = "#474f58"
SHIRT_W = "#f4f6f8"
TIE = "#9e2b25"

GOWN = "#e3c25f"        # Isolationskittel, klassisch gelb
GOWN_D = "#c29b3a"
GOWN_L = "#f0d78c"
KNIT = "#f2e8c6"
GLOVE_B = "#4a90c4"     # Nitril, blau
GLOVE_B_D = "#35719f"
SCRUB = "#4f7f8c"       # Kasack darunter
SCRUB_D = "#3c646f"

CS = "#eef0f1"          # CL-3 Vollschutzanzug, weiß
CS_D = "#d3d8da"
CS_DD = "#b9c0c3"
TAPE_Y = "#e9c93c"      # Klebeband am Handgelenk (siehe Referenz)
TAPE_Y_D = "#c7a824"
PAPR = "#464e55"        # Gebläseeinheit

PS = "#79b4d6"          # CL-4 Überdruckanzug, hellblau
PS_D = "#5c97ba"
PS_L = "#a2cde6"
PS_ZIP = "#2b3238"
GLOVE_Y = "#e8c23c"     # Handschuhe am Spannring
GLOVE_Y_D = "#c29c22"
CUFF_RING = "#b9c2c8"
BOOT = "#1c2025"


CORVANE_PRESETS: list[dict] = [
    # ═══════════════════ Zone A · Service Dress ════════════════════════
    {
        "id": "crv_service",
        "type": "shirt",
        "group": GRP,
        "label": "Service Dress · Zone A",
        "desc": "Dienstkleidung ohne Containment: Zweireiher-Revers, Hemd mit "
                "Krawatte, Brusttasche, Ausweis am Revers.",
        "ops": _flat(
            [
                _f("all", SD),
                _f("torso_up", SD_L),
                _f("torso_down", SD_D),
                _shadeV("torso_front", 128, 128),
                # Hemd im Revers-V
                _poly("torso_front", [[46, 0], [82, 0], [74, 60], [64, 74], [54, 60]], SHIRT_W),
                _grad("torso_front", 46, 0, 36, 74,
                      [(0, "#00000000"), (1, "#0000001f")], (0, 0), (0, 74)),
                _poly("torso_front", [[46, 0], [58, 0], [53, 13], [46, 9]], "#e4e9ee"),
                _poly("torso_front", [[82, 0], [70, 0], [75, 13], [82, 9]], "#e4e9ee"),
                # Krawatte mit Streifen
                _poly("torso_front", [[56, 3], [72, 3], [74, 17], [54, 17]], TIE),
                _poly("torso_front", [[56, 17], [72, 17], [69, 66], [59, 66]], TIE),
                _poly("torso_front", [[59, 66], [69, 66], [64, 74]], "#7e211c"),
                _poly("torso_front", [[56, 24], [71, 19], [71, 24], [56, 29]], "#83231e"),
                _poly("torso_front", [[56, 38], [70, 33], [70, 38], [56, 43]], "#83231e"),
                _poly("torso_front", [[57, 52], [69, 47], [69, 52], [57, 57]], "#83231e"),
                _r("torso_front", 55, 15, 19, 3, "#7e211c"),
                # Revers
                _poly("torso_front", [[28, 0], [47, 0], [63, 42], [57, 68], [32, 26]], SD_D),
                _poly("torso_front", [[100, 0], [81, 0], [65, 42], [71, 68], [96, 26]], SD_D),
                _poly("torso_front", [[32, 20], [47, 13], [47, 24], [34, 29]], SD),
                _poly("torso_front", [[96, 20], [81, 13], [81, 24], [94, 29]], SD),
                _line("torso_front", [[47, 0], [63, 42]], "#1d2227", 2),
                _line("torso_front", [[81, 0], [65, 42]], "#1d2227", 2),
                _stitch("torso_front", 30, 4, 60, "#454c54", dir="v", on=4, off=4),
                _stitch("torso_front", 98, 4, 60, "#454c54", dir="v", on=4, off=4),
                # Verschluss unterhalb des Revers
                _line("torso_front", [[64, 70], [64, 128]], SD_D, 2),
                _e("torso_front", 58, 72, 9, 9, "#20252a"),
                _e("torso_front", 59, 73, 7, 7, "#2d333a"),
                _e("torso_front", 58, 96, 9, 9, "#20252a"),
                _e("torso_front", 59, 97, 7, 7, "#2d333a"),
                # Brusttasche und Pattentaschen
                _r("torso_front", 16, 44, 26, 4, SD_D),
                _stitch("torso_front", 16, 43, 26, "#4a515a", on=3, off=2),
                _poly("torso_front", [[8, 88], [46, 88], [46, 100], [8, 99]], SD_D),
                _stitch("torso_front", 9, 90, 36, "#4a515a", on=3, off=3),
                _poly("torso_front", [[120, 88], [82, 88], [82, 100], [120, 99]], SD_D),
                _stitch("torso_front", 83, 90, 36, "#4a515a", on=3, off=3),
                _r("torso_front", 0, 120, 128, 8, SD_D),
                _stitch("torso_front", 2, 119, 124, "#4a515a", on=4, off=4),
                # Anstecker in den Hausfarben am Revers
                _r("torso_front", 36, 32, 11, 11, "#1f242a"),
                _r("torso_front", 37, 33, 9, 9, CRV_RED),
                _r("torso_front", 37, 33, 9, 4, "#f2f4f6"),
            ],
            _badge("torso_front", 90, 46),
            _folds("torso_front", [104]),
            [
                # Rücken
                _shadeV("torso_back", 128, 128),
                _r("torso_back", 0, 0, 128, 28, SD_L),
                _stitch("torso_back", 2, 28, 124, "#484f57", on=4, off=4),
                _poly("torso_back", [[38, 0], [90, 0], [86, 12], [42, 12]], SD_D),
                _line("torso_back", [[64, 12], [64, 128]], "#2b3137", 2),
                _r("torso_back", 60, 84, 6, 44, SD_D),
                _r("torso_back", 56, 82, 14, 3, SD_D),
                _r("torso_back", 0, 120, 128, 8, SD_D),
                # Seiten
                _shadeV("torso_l", 64, 128),
                _shadeV("torso_r", 64, 128),
                _stitch("torso_l", 30, 6, 112, "#454c54", dir="v", on=4, off=4),
                _stitch("torso_r", 34, 6, 112, "#454c54", dir="v", on=4, off=4),
                _r(["torso_l", "torso_r"], 0, 120, 64, 8, SD_D),
                # Schulterstück
                _r("torso_up", 36, 0, 56, 12, SD_D),
                _stitch("torso_up", 4, 14, 120, "#484f57", on=4, off=4),
                # Ärmel
                _shadeV(LIMBS, 64, 128),
                _stitch(LIMBS, 2, 6, 60, "#484f57", on=4, off=4),
                _r(LIMBS, 0, 16, 64, 8, CRV_RED),
                _r(LIMBS, 0, 24, 64, 2, SHIRT_W),
                _r(LIMBS, 0, 14, 64, 2, "#7e211c"),
            ],
            _folds(["right_f", "right_b", "left_f", "left_b"], [58, 70], 64),
            [
                _stitch(LIMBS, 2, 110, 60, "#484f57", on=4, off=4),
                _r(LIMBS, 0, 112, 64, 14, SHIRT_W),
                _r(LIMBS, 0, 112, 64, 2, "#d7dde3"),
                _r(LIMBS, 0, 126, 64, 2, "#cdd4da"),
                _e(["right_r", "left_l"], 46, 102, 6, 6, "#20252a"),
                _e(["right_r", "left_l"], 46, 93, 6, 6, "#20252a"),
                _f(LIMB_BOTTOM, SKIN_HAND),
                _f(LIMB_TOP, SD_L),
                _ao("all", "#00000038", 11),
            ],
        ),
    },
    {
        "id": "crv_service_pants",
        "type": "pants",
        "group": GRP,
        "label": "Service Dress · Hose",
        "desc": "Anzughose mit Gürtel, Schlaufen, Bügelfalte und schwarzen "
                "Schnürschuhen mit Sohle.",
        "ops": _flat(
            [
                _f("all", SD),
                _f("torso_up", SD_L),
                _shadeV("torso_front", 128, 128),
                _shadeV("torso_back", 128, 128),
                # Bund und Gürtel
                _r(TORSO_WALL, 0, 0, 128, 14, SD_L),
                _r(TORSO_WALL, 0, 2, 128, 10, "#1b1f24"),
                _vbars(TORSO_WALL, 8, 0, 5, 14, 22, 5, SD_D),
                _r("torso_front", 54, 0, 20, 14, "#a7b0b8"),
                _r("torso_front", 58, 3, 12, 8, SD_D),
                _r("torso_front", 63, 1, 3, 12, "#c6ced5"),
                # Schlitz und Taschen
                _line("torso_front", [[64, 14], [64, 46]], SD_D, 2),
                _stitch("torso_front", 69, 16, 30, "#4a515a", dir="v", on=3, off=3),
                _poly("torso_front", [[8, 18], [30, 16], [34, 44], [8, 40]], SD_L),
                _poly("torso_front", [[10, 20], [28, 18], [31, 41], [10, 38]], SD),
                _poly("torso_front", [[120, 18], [98, 16], [94, 44], [120, 40]], SD_L),
                _poly("torso_front", [[118, 20], [100, 18], [97, 41], [118, 38]], SD),
                _poly("torso_back", [[18, 30], [52, 30], [52, 40], [18, 40]], SD_D),
                _poly("torso_back", [[76, 30], [110, 30], [110, 40], [76, 40]], SD_D),
                # Beine
                _shadeV(LIMBS, 64, 128),
                _line(["right_f", "left_f"], [[31, 0], [31, 96]], "#5a636d", 2),
                _line(["right_f", "left_f"], [[33, 0], [33, 96]], "#2a3036", 1),
                _line(["right_b", "left_b"], [[32, 0], [32, 96]], SD_D, 2),
                _stitch(["right_l", "left_r"], 32, 0, 96, "#525a63", dir="v", on=5, off=4),
                _stitch(["right_r", "left_l"], 32, 0, 96, "#454c54", dir="v", on=5, off=4),
            ],
            _folds(LIMBS, [44, 56, 84], 64),
            [
                _stitch(LIMBS, 2, 96, 60, "#4a515a", on=4, off=4),
                # Schuhe
                _r(LIMBS, 0, 100, 64, 28, "#16181b"),
                _grad(LIMBS, 0, 100, 64, 28, [(0, "#ffffff1a"), (1, "#00000033")],
                      (0, 100), (0, 128)),
                _poly(["right_f", "left_f"], [[6, 106], [58, 106], [60, 122], [4, 122]], "#1e2126"),
                _r(["right_f", "left_f"], 20, 100, 24, 8, "#101216"),
                _line(["right_f", "left_f"], [[22, 103], [42, 103]], "#3a4046", 1),
                _line(["right_f", "left_f"], [[24, 106], [40, 106]], "#3a4046", 1),
                _r(LIMBS, 0, 122, 64, 6, "#0b0c0e"),
                _r(LIMBS, 0, 121, 64, 1, "#44494f"),
                _f(LIMB_BOTTOM, "#0b0c0e"),
                _r(LIMB_BOTTOM, 0, 44, 64, 20, "#141619"),
                _ao("all", "#00000038", 11),
            ],
        ),
    },

    # ═══════════════════ Zone B · Gown ═════════════════════════════════
    {
        "id": "crv_gown",
        "type": "shirt",
        "group": GRP,
        "label": "Gown · Zone B",
        "desc": "Isolationskittel CL-2: hinten offen mit Bindebändern, "
                "Strickbündchen, blaue Nitrilhandschuhe, Zonenmarke B.",
        "ops": _flat(
            [
                _f("all", GOWN),
                _f("torso_up", GOWN_L),
                _shadeV("torso_front", 128, 128, "#ffffff18", "#00000022"),
                # Halsausschnitt und Binding
                _poly("torso_front", [[40, 0], [88, 0], [80, 14], [48, 14]], GOWN_D),
                _poly("torso_front", [[46, 0], [82, 0], [76, 10], [52, 10]], "#b8903a"),
                # Vorderteil mit Falten
                _grad("torso_front", 22, 10, 4, 112,
                      [(0, "#00000000"), (0.5, "#0000001c"), (1, "#00000000")], (22, 0), (26, 0)),
                _grad("torso_front", 102, 10, 4, 112,
                      [(0, "#00000000"), (0.5, "#0000001c"), (1, "#00000000")], (102, 0), (106, 0)),
                _grad("torso_front", 60, 20, 8, 100,
                      [(0, "#00000000"), (0.5, "#ffffff16"), (1, "#00000000")], (60, 0), (68, 0)),
                _r("torso_front", 0, 116, 128, 12, GOWN_D),
                _stitch("torso_front", 2, 115, 124, "#a8822e", on=4, off=4),
            ],
            _zonemark("torso_front", 12, 22, CRV_RED, L_B),
            _badge("torso_front", 88, 40),
            _folds("torso_front", [66, 92]),
            [
                # Rücken: offen, Kasack sichtbar, Bindebänder
                _f("torso_back", SCRUB),
                _shadeV("torso_back", 128, 128, "#ffffff10", "#00000026"),
                _r("torso_back", 0, 0, 46, 128, GOWN),
                _r("torso_back", 82, 0, 46, 128, GOWN),
                _grad("torso_back", 40, 0, 10, 128, [(0, "#00000000"), (1, "#00000033")],
                      (40, 0), (50, 0)),
                _grad("torso_back", 78, 0, 10, 128, [(0, "#00000033"), (1, "#00000000")],
                      (78, 0), (88, 0)),
                _poly("torso_back", [[40, 0], [48, 0], [46, 128], [40, 128]], GOWN_D),
                _poly("torso_back", [[88, 0], [80, 0], [82, 128], [88, 128]], GOWN_D),
                # Nackenband
                _line("torso_back", [[44, 6], [64, 12], [84, 6]], GOWN_D, 3),
                # Taillenbänder mit Schleife
                _r("torso_back", 0, 58, 46, 7, GOWN_D),
                _r("torso_back", 82, 58, 46, 7, GOWN_D),
                _poly("torso_back", [[46, 58], [64, 62], [82, 58], [82, 65], [64, 69], [46, 65]], "#b8903a"),
                _poly("torso_back", [[52, 56], [64, 64], [52, 74]], GOWN_D),
                _poly("torso_back", [[76, 56], [64, 64], [76, 74]], GOWN_D),
                _e("torso_back", 59, 59, 10, 10, "#b8903a"),
                _line("torso_back", [[58, 68], [52, 86]], GOWN_D, 3),
                _line("torso_back", [[70, 68], [76, 86]], GOWN_D, 3),
                # Seiten
                _shadeV("torso_l", 64, 128, "#ffffff14", "#00000022"),
                _shadeV("torso_r", 64, 128, "#ffffff14", "#00000022"),
                _r(["torso_l", "torso_r"], 0, 116, 64, 12, GOWN_D),
                _stitch("torso_l", 44, 6, 110, "#c7a04a", dir="v", on=5, off=4),
                _stitch("torso_r", 18, 6, 110, "#c7a04a", dir="v", on=5, off=4),
                # Ärmel
                _shadeV(LIMBS, 64, 128, "#ffffff16", "#00000022"),
                _r(LIMBS, 0, 10, 64, 3, GOWN_D),
                _stitch(LIMBS, 2, 8, 60, "#c7a04a", on=4, off=4),
            ],
            _folds(LIMBS, [52, 72, 88], 64),
            [
                _stitch(["right_r", "left_l"], 32, 14, 76, "#c7a04a", dir="v", on=5, off=4),
                _stitch(["right_l", "left_r"], 32, 14, 76, "#c7a04a", dir="v", on=5, off=4),
                # Strickbündchen
                _r(LIMBS, 0, 92, 64, 14, KNIT),
                _vbars(LIMBS, 0, 92, 2, 14, 2, 16, "#ddd0a4"),
                _r(LIMBS, 0, 92, 64, 2, "#c8bb90"),
                _r(LIMBS, 0, 104, 64, 2, "#c8bb90"),
                # Nitrilhandschuhe
                _r(LIMBS, 0, 106, 64, 22, GLOVE_B),
                _r(LIMBS, 0, 106, 64, 4, GLOVE_B_D),
                _grad(LIMBS, 0, 106, 64, 22, [(0, "#ffffff22"), (1, "#00000022")],
                      (0, 106), (0, 128)),
                _f(LIMB_BOTTOM, GLOVE_B),
                _e(LIMB_BOTTOM, 14, 14, 36, 36, GLOVE_B_D),
                _f(LIMB_TOP, GOWN_L),
                _ao("all", "#00000030", 11),
            ],
        ),
    },
    {
        "id": "crv_gown_pants",
        "type": "pants",
        "group": GRP,
        "label": "Gown · Scrubs",
        "desc": "Kasackhose mit Kordelzug und Beintasche, dazu weiße "
                "Überschuhe mit Gummizug.",
        "ops": _flat(
            [
                _f("all", SCRUB),
                _f("torso_up", "#5c8f9d"),
                _shadeV("torso_front", 128, 128, "#ffffff14", "#00000026"),
                _shadeV("torso_back", 128, 128, "#ffffff10", "#00000026"),
                _r(TORSO_WALL, 0, 0, 128, 12, SCRUB_D),
                _vbars(TORSO_WALL, 0, 0, 3, 12, 3, 22, "#456f7a"),
                # Kordelzug
                _line("torso_front", [[46, 10], [56, 20], [64, 14]], "#eef1f1", 3, cap="round"),
                _line("torso_front", [[82, 10], [72, 20], [64, 14]], "#eef1f1", 3, cap="round"),
                _e("torso_front", 59, 10, 10, 10, "#dfe6e6"),
                _line("torso_front", [[64, 20], [60, 40]], "#eef1f1", 2),
                _line("torso_front", [[64, 20], [70, 38]], "#eef1f1", 2),
                _line("torso_front", [[64, 24], [64, 128]], SCRUB_D, 2),
            ],
            _folds("torso_front", [60, 90]),
            [
                # Beine mit Seitentasche
                _shadeV(LIMBS, 64, 128, "#ffffff14", "#00000026"),
                _r(["right_r", "left_l"], 10, 26, 44, 34, "#48737f"),
                _r(["right_r", "left_l"], 10, 26, 44, 8, SCRUB_D),
                _stitch(["right_r", "left_l"], 12, 36, 40, "#6fa0ac", dir="h", on=3, off=3),
                _stitch(["right_r", "left_l"], 11, 34, 26, "#6fa0ac", dir="v", on=3, off=3),
                _stitch(["right_r", "left_l"], 53, 34, 26, "#6fa0ac", dir="v", on=3, off=3),
                _line(["right_f", "left_f"], [[30, 0], [30, 92]], "#5e8f9b", 1),
            ],
            _folds(LIMBS, [46, 62, 80], 64),
            [
                # Überschuhe
                _r(LIMBS, 0, 94, 64, 34, "#eef1f1"),
                _r(LIMBS, 0, 94, 64, 7, "#d3dada"),
                _vbars(LIMBS, 0, 94, 2, 7, 2, 16, "#c2cbcb"),
                _grad(LIMBS, 0, 101, 64, 27, [(0, "#ffffff00"), (1, "#00000026")],
                      (0, 101), (0, 128)),
                _stitch(LIMBS, 2, 118, 60, "#c2cbcb", on=4, off=4),
                _f(LIMB_BOTTOM, "#d3dada"),
                _e(LIMB_BOTTOM, 10, 10, 44, 44, "#bcc5c5"),
                _ao("all", "#00000030", 11),
            ],
        ),
    },

    # ═══════════════════ Zone C · Full Body Suit ═══════════════════════
    {
        "id": "crv_fullbody",
        "type": "shirt",
        "group": GRP,
        "label": "Full Body Suit · Zone C",
        "desc": "Vollschutzanzug CL-3 nach Referenz: abgedeckter Frontzipper, "
                "Gebläseeinheit am Rücken, blaue Handschuhe mit gelbem "
                "Klebeband am Handgelenk.",
        "ops": _flat(
            [
                _f("all", CS),
                _f("torso_up", "#f4f6f6"),
                _shadeV("torso_front", 128, 128, "#ffffff1a", "#00000020"),
                # Abgedeckter Reißverschluss
                _r("torso_front", 54, 0, 20, 128, "#e6e9ea"),
                _stitch("torso_front", 54, 2, 124, CS_DD, dir="v", on=5, off=4),
                _stitch("torso_front", 74, 2, 124, CS_DD, dir="v", on=5, off=4),
                _r("torso_front", 62, 0, 4, 128, CS_D),
                _r("torso_front", 58, 2, 12, 12, "#9aa1a6"),
                _r("torso_front", 61, 12, 6, 8, "#7f878c"),
                # Schulter- und Seitennähte
                _stitch("torso_front", 2, 18, 50, CS_DD, on=4, off=4),
                _stitch("torso_front", 76, 18, 50, CS_DD, on=4, off=4),
                # Trageriemen für den Ausweis
                _poly("torso_front", [[86, 0], [96, 0], [92, 44], [84, 44]], "#cbd1d3"),
                _r("torso_front", 82, 42, 20, 6, "#b3babd"),
                # Gummizug in der Taille
                _r(TORSO_WALL, 0, 98, 128, 10, CS_D),
                _vbars(TORSO_WALL, 0, 98, 2, 10, 2, 32, CS_DD),
            ],
            _zonemark("torso_front", 14, 24, CRV_RED, L_C),
            _badge("torso_front", 82, 48),
            _folds("torso_front", [64, 84, 112]),
            [
                # Rücken mit Gebläseeinheit (PAPR)
                _shadeV("torso_back", 128, 128, "#ffffff16", "#00000022"),
                _stitch("torso_back", 2, 20, 124, CS_DD, on=4, off=4),
                _line("torso_back", [[64, 0], [64, 74]], CS_D, 2),
                # Faltenschlauch zur Haube
                _r("torso_back", 56, 0, 16, 74, "#9aa2a8"),
                _bars("torso_back", 0, 4, 3, 11, "#747d84", x=56, w=16),
                _r("torso_back", 56, 0, 2, 74, "#6c757c"),
                _r("torso_back", 70, 0, 2, 74, "#6c757c"),
                # Tragegurt und Gebläsekasten
                _r("torso_back", 0, 86, 128, 14, PAPR),
                _r("torso_back", 0, 86, 128, 2, "#5b646c"),
                _r("torso_back", 34, 74, 60, 30, "#394147"),
                _r("torso_back", 34, 74, 60, 3, "#525b63"),
                _vbars("torso_back", 40, 80, 3, 18, 3, 8, "#262c31"),
                _e("torso_back", 14, 76, 22, 26, "#4a525a"),
                _e("torso_back", 18, 80, 14, 18, "#2f363c"),
                _e("torso_back", 92, 76, 22, 26, "#4a525a"),
                _e("torso_back", 96, 80, 14, 18, "#2f363c"),
                _e("torso_back", 56, 84, 16, 16, "#596169"),
                _ring("torso_back", 58, 86, 12, 12, "#22282d", 2),
                # Haube auf den Schultern
                _r("torso_up", 0, 0, 128, 22, "#e4e7e8"),
                _poly("torso_up", [[40, 0], [88, 0], [80, 22], [48, 22]], "#d7dcde"),
                _stitch("torso_up", 4, 24, 120, CS_DD, on=4, off=4),
                _r("torso_up", 56, 0, 16, 14, "#9aa2a8"),
                # Seiten
                _shadeV("torso_l", 64, 128, "#ffffff16", "#00000022"),
                _shadeV("torso_r", 64, 128, "#ffffff16", "#00000022"),
                _stitch("torso_l", 40, 4, 92, CS_DD, dir="v", on=5, off=4),
                _stitch("torso_r", 22, 4, 92, CS_DD, dir="v", on=5, off=4),
                # Ärmel
                _shadeV(LIMBS, 64, 128, "#ffffff1a", "#00000020"),
                _stitch(LIMBS, 2, 10, 60, CS_DD, on=4, off=4),
                _r(LIMBS, 0, 16, 64, 7, CRV_RED),
                _r(LIMBS, 0, 23, 64, 2, "#f4f6f8"),
            ],
            _folds(LIMBS, [48, 62, 78], 64),
            [
                _stitch(LIMBS, 2, 58, 60, CS_DD, on=4, off=3),
                _stitch(LIMBS, 2, 72, 60, CS_DD, on=4, off=3),
                _stitch(["right_r", "left_l"], 30, 24, 68, CS_DD, dir="v", on=5, off=4),
                # Gelbes Klebeband über dem Handschuhbund (siehe Referenz)
                _r(LIMBS, 0, 94, 64, 12, TAPE_Y),
                _r(LIMBS, 0, 94, 64, 2, TAPE_Y_D),
                _r(LIMBS, 0, 104, 64, 2, TAPE_Y_D),
                _grad(LIMBS, 0, 94, 64, 12, [(0, "#ffffff26"), (1, "#00000018")],
                      (0, 94), (0, 106)),
                # Nitrilhandschuhe darunter
                _r(LIMBS, 0, 106, 64, 22, GLOVE_B),
                _grad(LIMBS, 0, 106, 64, 22, [(0, "#ffffff1e"), (1, "#00000026")],
                      (0, 106), (0, 128)),
                _f(LIMB_BOTTOM, GLOVE_B),
                _e(LIMB_BOTTOM, 12, 12, 40, 40, GLOVE_B_D),
                _f(LIMB_TOP, "#f4f6f6"),
                _ao("all", "#0000002e", 11),
            ],
        ),
    },
    {
        "id": "crv_fullbody_pants",
        "type": "pants",
        "group": GRP,
        "label": "Full Body Suit · Beine",
        "desc": "Beinteil des CL-3-Anzugs mit verklebten Knöcheln und "
                "Überstiefeln.",
        "ops": _flat(
            [
                _f("all", CS),
                _f("torso_up", "#f4f6f6"),
                _shadeV("torso_front", 128, 128, "#ffffff1a", "#00000020"),
                _shadeV("torso_back", 128, 128, "#ffffff16", "#00000022"),
                _r("torso_front", 54, 0, 20, 128, "#e6e9ea"),
                _stitch("torso_front", 54, 2, 124, CS_DD, dir="v", on=5, off=4),
                _stitch("torso_front", 74, 2, 124, CS_DD, dir="v", on=5, off=4),
                _r("torso_front", 62, 0, 4, 128, CS_D),
                _r(TORSO_WALL, 0, 0, 128, 10, CS_D),
                _vbars(TORSO_WALL, 0, 0, 2, 10, 2, 32, CS_DD),
                _shadeV(LIMBS, 64, 128, "#ffffff1a", "#00000020"),
                _stitch(["right_r", "left_l"], 32, 0, 86, CS_DD, dir="v", on=5, off=4),
                _stitch(["right_f", "left_f"], 30, 0, 86, CS_DD, dir="v", on=6, off=5),
            ],
            _folds(LIMBS, [36, 52, 68], 64),
            [
                _r(LIMBS, 0, 84, 64, 12, TAPE_Y),
                _r(LIMBS, 0, 84, 64, 2, TAPE_Y_D),
                _r(LIMBS, 0, 94, 64, 2, TAPE_Y_D),
                _grad(LIMBS, 0, 84, 64, 12, [(0, "#ffffff26"), (1, "#00000018")],
                      (0, 84), (0, 96)),
                _r(LIMBS, 0, 96, 64, 32, "#e4e7e8"),
                _grad(LIMBS, 0, 96, 64, 32, [(0, "#ffffff00"), (1, "#00000028")],
                      (0, 96), (0, 128)),
                _stitch(LIMBS, 2, 118, 60, CS_DD, on=4, off=4),
                _f(LIMB_BOTTOM, CS_D),
                _e(LIMB_BOTTOM, 10, 10, 44, 44, CS_DD),
                _ao("all", "#0000002e", 11),
            ],
        ),
    },

    # ═══════════════════ Zone D · Pressure Suit ════════════════════════
    {
        "id": "crv_pressure",
        "type": "shirt",
        "group": GRP,
        "label": "Pressure Suit · Zone D",
        "desc": "Überdruckanzug CL-4 nach Referenz: diagonaler Einstiegs-"
                "Reißverschluss, Rundplakette, Luftkupplung am Rücken, "
                "Spannringe mit gelben Handschuhen.",
        "ops": _flat(
            [
                _f("all", PS),
                _f("torso_up", PS_L),
                _shadeV("torso_front", 128, 128, "#ffffff22", "#0000001e"),
                # Glanz des beschichteten Gewebes
                _grad("torso_front", 14, 0, 18, 128,
                      [(0, "#ffffff00"), (0.5, "#ffffff40"), (1, "#ffffff00")], (14, 0), (32, 0)),
                _grad("torso_front", 96, 0, 12, 128,
                      [(0, "#ffffff00"), (0.5, "#ffffff28"), (1, "#ffffff00")], (96, 0), (108, 0)),
                # Diagonaler Einstiegsreißverschluss
                _line("torso_front", [[6, 108], [116, 16]], "#4f6472", 10),
                _line("torso_front", [[6, 108], [116, 16]], PS_ZIP, 6),
                _line("torso_front", [[6, 108], [116, 16]], "#56606a", 2, dash=[2, 2]),
                _poly("torso_front", [[100, 20], [116, 8], [122, 18], [108, 30]], "#8d969d"),
                _r("torso_front", 110, 6, 7, 12, "#6b747b"),
                # Rundplakette des Herstellers
                _e("torso_front", 18, 56, 34, 34, "#f2f4f6"),
                _ring("torso_front", 18, 56, 34, 34, CRV_RED, 3),
                _ring("torso_front", 22, 60, 26, 26, "#d8dde1", 1),
                _poly("torso_front", [[35, 64], [44, 78], [26, 78]], CRV_RED),
                _r("torso_front", 28, 80, 14, 3, "#2b3138"),
                _vbars("torso_front", 27, 84, 2, 2, 2, 4, "#6b747b"),
                # Größenkennzeichnung
                _r("torso_front", 86, 52, 4, 14, "#2b3238"),
                _r("torso_front", 86, 62, 11, 4, "#2b3238"),
                # Gurtlaschen in der Taille
                _r("torso_front", 16, 112, 12, 12, "#3b4750"),
                _r("torso_front", 100, 112, 12, 12, "#3b4750"),
                _r("torso_front", 18, 116, 8, 4, "#7d868d"),
                _r("torso_front", 102, 116, 8, 4, "#7d868d"),
            ],
            _badge("torso_front", 80, 86, edge="#2b3238"),
            [
                # Rücken mit Luftkupplung
                _shadeV("torso_back", 128, 128, "#ffffff1c", "#00000022"),
                _grad("torso_back", 90, 0, 14, 128,
                      [(0, "#ffffff00"), (0.5, "#ffffff2a"), (1, "#ffffff00")], (90, 0), (104, 0)),
                _e("torso_back", 44, 6, 40, 40, "#9fb6c4"),
                _ring("torso_back", 44, 6, 40, 40, "#55636d", 3),
                _e("torso_back", 52, 14, 24, 24, "#4a545c"),
                _e("torso_back", 57, 19, 14, 14, "#22282d"),
                _vbars("torso_back", 44, 46, 3, 10, 5, 6, "#55636d"),
                _line("torso_back", [[64, 56], [64, 118]], PS_D, 3),
                _r("torso_back", 16, 112, 12, 12, "#3b4750"),
                _r("torso_back", 100, 112, 12, 12, "#3b4750"),
                # Seiten
                _shadeV("torso_l", 64, 128, "#ffffff1c", "#0000001e"),
                _shadeV("torso_r", 64, 128, "#ffffff1c", "#0000001e"),
                _grad("torso_l", 10, 0, 12, 128,
                      [(0, "#ffffff00"), (0.5, "#ffffff2e"), (1, "#ffffff00")], (10, 0), (22, 0)),
                _grad("torso_r", 42, 0, 12, 128,
                      [(0, "#ffffff00"), (0.5, "#ffffff2e"), (1, "#ffffff00")], (42, 0), (54, 0)),
                # Halsring auf den Schultern
                _ring("torso_up", 38, 14, 52, 40, "#cfd8dd", 5),
                _e("torso_up", 46, 20, 36, 28, "#5d6a74"),
                _stitch("torso_up", 4, 6, 120, "#5f9cbf", on=5, off=4),
                _stitch("torso_up", 4, 58, 120, "#5f9cbf", on=5, off=4),
                _stitch("torso_l", 44, 4, 120, "#5f9cbf", dir="v", on=6, off=5),
                _stitch("torso_r", 18, 4, 120, "#5f9cbf", dir="v", on=6, off=5),
                _r(["torso_l", "torso_r"], 0, 112, 64, 2, PS_D),
                _r("torso_l", 8, 112, 12, 12, "#3b4750"),
                _r("torso_r", 44, 112, 12, 12, "#3b4750"),
                _vbars("torso_back", 108, 54, 3, 28, 4, 4, "#5f9cbf"),
                _vbars("torso_back", 8, 54, 3, 28, 4, 4, "#5f9cbf"),
                # Ärmel
                _shadeV(LIMBS, 64, 128, "#ffffff22", "#0000001e"),
                _grad(LIMBS, 10, 0, 12, 128,
                      [(0, "#ffffff00"), (0.5, "#ffffff30"), (1, "#ffffff00")], (10, 0), (22, 0)),
                _r(LIMBS, 0, 14, 64, 8, CRV_RED),
                _r(LIMBS, 0, 22, 64, 2, "#f2f4f6"),
                _r(LIMBS, 0, 12, 64, 2, "#8c261f"),
            ],
            _folds(LIMBS, [54, 70], 64),
            [
                _line(LIMBS, [[0, 60], [64, 60]], "#5f9cbf", 1),
                _line(LIMBS, [[0, 74], [64, 74]], "#5f9cbf", 1),
                _stitch(["right_r", "left_l"], 30, 26, 62, "#5f9cbf", dir="v", on=5, off=4),
                # Spannring und Handschuh
                _r(LIMBS, 0, 90, 64, 12, CUFF_RING),
                _r(LIMBS, 0, 90, 64, 2, "#8c959b"),
                _r(LIMBS, 0, 100, 64, 2, "#8c959b"),
                _grad(LIMBS, 0, 90, 64, 12, [(0, "#ffffff2e"), (1, "#00000022")],
                      (0, 90), (0, 102)),
                _r(LIMBS, 0, 102, 64, 26, GLOVE_Y),
                _r(LIMBS, 0, 102, 64, 4, GLOVE_Y_D),
                _grad(LIMBS, 0, 102, 64, 26, [(0, "#ffffff22"), (1, "#00000026")],
                      (0, 102), (0, 128)),
                _f(LIMB_BOTTOM, GLOVE_Y),
                _e(LIMB_BOTTOM, 12, 12, 40, 40, GLOVE_Y_D),
                _f(LIMB_TOP, PS_L),
                _ao("all", "#00000030", 11),
            ],
        ),
    },
    {
        "id": "crv_pressure_pants",
        "type": "pants",
        "group": GRP,
        "label": "Pressure Suit · Beine",
        "desc": "Beinteil des CL-4-Anzugs mit angesetzten Stiefeln, "
                "Spannlaschen und Reflexband.",
        "ops": _flat(
            [
                _f("all", PS),
                _f("torso_up", PS_L),
                _shadeV("torso_front", 128, 128, "#ffffff22", "#0000001e"),
                _shadeV("torso_back", 128, 128, "#ffffff1c", "#00000022"),
                _grad("torso_front", 14, 0, 16, 128,
                      [(0, "#ffffff00"), (0.5, "#ffffff38"), (1, "#ffffff00")], (14, 0), (30, 0)),
                _r(TORSO_WALL, 0, 0, 128, 10, PS_D),
                _r("torso_front", 16, 2, 12, 12, "#3b4750"),
                _r("torso_front", 100, 2, 12, 12, "#3b4750"),
                _line("torso_front", [[64, 14], [64, 128]], PS_D, 2),
                _shadeV(LIMBS, 64, 128, "#ffffff22", "#0000001e"),
                _grad(LIMBS, 10, 0, 12, 128,
                      [(0, "#ffffff00"), (0.5, "#ffffff30"), (1, "#ffffff00")], (10, 0), (22, 0)),
                _r(LIMBS, 0, 30, 64, 7, "#dfe8ed"),
                _r(LIMBS, 0, 37, 64, 2, "#b6c6cf"),
            ],
            _folds(LIMBS, [56, 72], 64),
            [
                # Stiefel
                _r(LIMBS, 0, 88, 64, 40, BOOT),
                _r(LIMBS, 0, 88, 64, 4, "#2f353b"),
                _grad(LIMBS, 0, 92, 64, 36, [(0, "#ffffff16"), (1, "#00000033")],
                      (0, 92), (0, 128)),
                _r(LIMBS, 0, 98, 64, 6, "#3b4750"),
                _r(LIMBS, 0, 120, 64, 8, "#0e1114"),
                _r(LIMBS, 0, 119, 64, 1, "#48515a"),
                _vbars(LIMBS, 2, 122, 3, 5, 4, 9, "#262b30"),
                _f(LIMB_BOTTOM, "#0e1114"),
                _r(LIMB_BOTTOM, 0, 40, 64, 24, "#181c21"),
                _vbars(LIMB_BOTTOM, 4, 6, 4, 30, 5, 7, "#1c2127"),
                _ao("all", "#00000030", 11),
            ],
        ),
    },
]

for _p in PRESETS:
    _p.setdefault("group", "Basis")
PRESETS.extend(CORVANE_PRESETS)


def for_type(template_id: str) -> list[dict]:
    return [p for p in PRESETS if p["type"] == template_id]


# Klassische Roblox-BrickColor-Palette (Auswahl) für die Farbleiste.
PALETTE = [
    ("#f8f8f8", "Weiß"),
    ("#cdcdcd", "Hellgrau"),
    ("#a3a2a5", "Mittelgrau"),
    ("#636366", "Dunkelgrau"),
    ("#2b2b2b", "Fast Schwarz"),
    ("#111111", "Schwarz"),
    ("#c4281c", "Rot"),
    ("#e94b3c", "Hellrot"),
    ("#da8541", "Orange"),
    ("#f5cd30", "Gelb"),
    ("#e7ac58", "Sand-Gelb"),
    ("#4b974b", "Grün"),
    ("#a1c48c", "Hellgrün"),
    ("#0d69ac", "Blau"),
    ("#2a6dc0", "Mittelblau"),
    ("#7bb6e8", "Hellblau"),
    ("#6c396c", "Lila"),
    ("#c470a0", "Pink"),
    ("#7c5c46", "Braun"),
    ("#d5a06a", "Hautton"),
    ("#f3cfa3", "Hell-Haut"),
    ("#3f6ea8", "Jeans"),
    ("#2f3640", "Anthrazit"),
    ("#00000000", "Transparent"),
]
