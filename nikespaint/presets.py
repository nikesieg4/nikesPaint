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


def _bars(target, y, h, gap, count, color):
    return {
        "t": "bars",
        "target": target,
        "y": y,
        "h": h,
        "gap": gap,
        "count": count,
        "color": color,
    }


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
