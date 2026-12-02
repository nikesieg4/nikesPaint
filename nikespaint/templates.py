"""Vorlagen-Definitionen für klassische Roblox-Kleidung.

Alle Koordinaten wurden aus den offiziellen Roblox-Vorlagen
(Classic-Clothing-Templates.zip, create.roblox.com) pixelgenau ausgemessen:

    Template-Shirts-R15.png  585 x 559
    Template-Pants-R15.png   585 x 559

Flächengrößen laut Roblox-Doku:
    128 x 128  FRONT / BACK          (grosses Quadrat)
     64 x 128  Seiten von Torso/Arm/Bein (R, L, B, F)
    128 x  64  UP / DOWN des Torsos  (breites Rechteck)
     64 x  64  U / D von Arm/Bein    (kleines Quadrat)

Ein Stud entspricht in der Vorlage exakt 64 Pixeln.
"""

from __future__ import annotations

PIXELS_PER_STUD = 64

# Farbcode der offiziellen Vorlage – wird auch im Editor-Overlay benutzt.
FACE_COLORS = {
    "FRONT": "#e2231a",
    "BACK": "#0074bd",
    "R": "#02b757",
    "L": "#f6b702",
    "UP": "#00a2ff",
    "DOWN": "#f68802",
    "U": "#00a2ff",
    "D": "#f68802",
    "F": "#e2231a",
    "B": "#0074bd",
}

FACE_NAMES_DE = {
    "FRONT": "Vorne",
    "BACK": "Hinten",
    "R": "Rechts",
    "L": "Links",
    "UP": "Oben",
    "DOWN": "Unten",
    "U": "Oben",
    "D": "Unten",
    "F": "Vorne",
    "B": "Hinten",
}

# (gruppe, face, x, y, w, h) – identisch für Shirt und Pants.
_CLASSIC_FACES = [
    ("torso", "UP", 231, 8, 128, 64),
    ("torso", "R", 165, 74, 64, 128),
    ("torso", "FRONT", 231, 74, 128, 128),
    ("torso", "L", 361, 74, 64, 128),
    ("torso", "BACK", 427, 74, 128, 128),
    ("torso", "DOWN", 231, 204, 128, 64),
    ("right", "U", 217, 289, 64, 64),
    ("right", "L", 19, 355, 64, 128),
    ("right", "B", 85, 355, 64, 128),
    ("right", "R", 151, 355, 64, 128),
    ("right", "F", 217, 355, 64, 128),
    ("right", "D", 217, 485, 64, 64),
    ("left", "U", 308, 289, 64, 64),
    ("left", "F", 308, 355, 64, 128),
    ("left", "L", 374, 355, 64, 128),
    ("left", "B", 440, 355, 64, 128),
    ("left", "R", 506, 355, 64, 128),
    ("left", "D", 308, 485, 64, 64),
]

# Gestrichelte R15-Hilfslinien der Original-Vorlage (absolute y-Werte).
_GUIDE_LINES = [
    {"y": 170, "x": 165, "w": 390, "label": "R15-Grenze Torso"},
    {"y": 407, "x": 19, "w": 262, "label": "R15-Grenze"},
    {"y": 446, "x": 19, "w": 262, "label": "R15-Grenze"},
    {"y": 407, "x": 308, "w": 262, "label": "R15-Grenze"},
    {"y": 446, "x": 308, "w": 262, "label": "R15-Grenze"},
]


def _faces(group_labels: dict[str, str]) -> list[dict]:
    out = []
    for group, face, x, y, w, h in _CLASSIC_FACES:
        out.append(
            {
                "id": f"{group}_{face}".lower(),
                "group": group,
                "groupLabel": group_labels[group],
                "face": face,
                "faceLabel": FACE_NAMES_DE[face],
                "label": f"{group_labels[group]} · {FACE_NAMES_DE[face]}",
                "x": x,
                "y": y,
                "w": w,
                "h": h,
                "color": FACE_COLORS[face],
            }
        )
    return out


TEMPLATES: dict[str, dict] = {
    "shirt": {
        "id": "shirt",
        "label": "Shirt (Torso + Arme)",
        "hint": "Klassisches Roblox-Shirt – wickelt sich um Torso und beide Arme.",
        "width": 585,
        "height": 559,
        "groupOrder": ["torso", "right", "left"],
        "groupLabels": {"torso": "Torso", "right": "Rechter Arm", "left": "Linker Arm"},
        "faces": _faces({"torso": "Torso", "right": "Rechter Arm", "left": "Linker Arm"}),
        "guides": _GUIDE_LINES,
        "mirror": [("right", "left")],
    },
    "pants": {
        "id": "pants",
        "label": "Hose (Torso + Beine)",
        "hint": "Klassische Roblox-Hose – Hüfte am Torso plus beide Beine.",
        "width": 585,
        "height": 559,
        "groupOrder": ["torso", "right", "left"],
        "groupLabels": {"torso": "Torso", "right": "Rechtes Bein", "left": "Linkes Bein"},
        "faces": _faces({"torso": "Torso", "right": "Rechtes Bein", "left": "Linkes Bein"}),
        "guides": _GUIDE_LINES,
        "mirror": [("right", "left")],
    },
    "tshirt": {
        "id": "tshirt",
        "label": "T-Shirt (Decal, 512x512)",
        "hint": "Quadratisches Bild, wird vorne auf den Torso gelegt.",
        "width": 512,
        "height": 512,
        "groupOrder": ["decal"],
        "groupLabels": {"decal": "T-Shirt"},
        "faces": [
            {
                "id": "decal_front",
                "group": "decal",
                "groupLabel": "T-Shirt",
                "face": "FRONT",
                "faceLabel": "Vorne",
                "label": "T-Shirt · Vorne",
                "x": 0,
                "y": 0,
                "w": 512,
                "h": 512,
                "color": "#e2231a",
            }
        ],
        "guides": [],
        "mirror": [],
    },
}

DEFAULT_TYPE = "shirt"


def get(template_id: str) -> dict:
    try:
        return TEMPLATES[template_id]
    except KeyError:
        raise KeyError(
            f"Unbekannter Vorlagentyp '{template_id}'. Verfügbar: {', '.join(TEMPLATES)}"
        ) from None


def region(template_id: str, face_id: str) -> dict:
    for f in get(template_id)["faces"]:
        if f["id"] == face_id:
            return f
    raise KeyError(face_id)
