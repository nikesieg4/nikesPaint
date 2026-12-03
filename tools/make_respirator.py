#!/usr/bin/env python3
"""Baut eine Vollgesichtsmaske (Respirator) und rendert sie.

    python3 tools/make_respirator.py

Legt models/respirator.obj + .mtl an und rendert vier Ansichten.
Maßstab: 1.0 = 1 Roblox-Stud, Blickrichtung +Z, oben +Y.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import modelkit as mk          # noqa: E402
import render3d as r3          # noqa: E402

D = math.radians

# Maße des Zielkopfs, ausgelesen aus dem Rig (Part "Head" size (2,1,1),
# SpecialMesh MeshType=Head Scale 1.25, HatAttachment bei y=+0.6):
# gerendert ist der Kopf ein abgerundeter Block von 1.25 Studs Kantenlänge.
HEAD = 1.25
# In Roblox zeigt das Gesicht nach -Z (FaceFrontAttachment bei (0,0,-0.6)).
# Gebaut wird nach +Z, to_roblox() dreht am Ende.
FACE_FRONT = 0.6

# Grundform der Maske – Visier und Rahmen teilen sie, damit alles bündig sitzt
SHAPE = (1.26, 1.20, 0.92)
ROUND = 0.76
# Punkt, der auf dem FaceFrontAttachment des Kopfes liegen soll
MOUNT = (0.0, 0.0, -0.295)

RUBBER = mk.Material("gummi", (0.100, 0.106, 0.118), spec=0.22, shine=18)
RUBBER_D = mk.Material("gummi_dunkel", (0.058, 0.062, 0.070), spec=0.18, shine=15)
VISOR = mk.Material("visier", (0.78, 0.86, 0.92), spec=1.0, shine=140, alpha=0.16)
PLASTIC = mk.Material("kunststoff", (0.230, 0.246, 0.266), spec=0.42, shine=36)
INNER = mk.Material("innenmaske", (0.33, 0.35, 0.38), spec=0.30, shine=28)
CAVITY = mk.Material("hoehlung", (0.085, 0.090, 0.100), spec=0.12, shine=12)
METAL = mk.Material("metall", (0.58, 0.60, 0.63), spec=0.75, shine=80)
FILTER = mk.Material("filter", (0.900, 0.898, 0.878), spec=0.28, shine=26)
FILTER_B = mk.Material("filter_band", (0.60, 0.61, 0.60), spec=0.24, shine=22)
STRAP = mk.Material("gurt", (0.122, 0.127, 0.138), spec=0.20, shine=16)
HOOD = mk.Material("kapuze", (0.930, 0.928, 0.915), spec=0.42, shine=38)
HOOD_D = mk.Material("kapuze_dunkel", (0.775, 0.775, 0.765), spec=0.34, shine=30)

# Kopfmitte im Bauraum: MOUNT liegt auf dem FaceFrontAttachment,
# die Kopfmitte also 0.6 dahinter.
HEAD_C = (0.0, 0.0, MOUNT[2] - FACE_FRONT)


def facepiece() -> mk.Mesh:
    m = mk.rounded_box("maskenkoerper", SHAPE, ROUND, seg_u=24, seg_v=16, mat=RUBBER)
    v = m.verts
    back = v[:, 2] < 0
    v[back, 2] *= 0.38                                   # hinten anliegend
    t = np.clip((v[:, 1] + SHAPE[1] / 2) / SHAPE[1], 0, 1)
    v[:, 0] *= 0.70 + 0.34 * t                           # Kinn schmal, Stirn breit
    low = v[:, 1] < -0.20
    v[low, 2] -= 0.22 * (-v[low, 1] - 0.20)              # Kinn nach hinten
    v[:, 1] *= 1.0 + 0.04 * np.clip(v[:, 2], 0, None)
    m._normals = None
    return m


def lens_and_frame() -> list[mk.Mesh]:
    """Ovales Visier mit umlaufendem Rahmen, beide auf der Maskenoberfläche."""
    UR, VR, VC = 1.02, 0.52, 0.30
    lens = mk.ellipsoid_disc("visier", SHAPE, ROUND, UR, VR, VC,
                             swell=1.012, thickness=0.026,
                             seg_r=6, seg_t=28, mat=VISOR)
    frame = mk.ellipsoid_ring("visierrahmen", SHAPE, ROUND,
                              UR + 0.15, VR + 0.085, UR - 0.01, VR - 0.005, VC,
                              swell=1.042, thickness=0.062, seg_t=30, mat=RUBBER_D)
    for m in (lens, frame):
        _shape(m)
    return [frame, lens]


def _shape(m: mk.Mesh) -> None:
    """Dieselbe Verformung wie der Maskenkörper, damit nichts absteht."""
    v = m.verts
    t = np.clip((v[:, 1] + SHAPE[1] / 2) / SHAPE[1], 0, 1)
    v[:, 0] *= 0.70 + 0.34 * t
    low = v[:, 1] < -0.20
    v[low, 2] -= 0.22 * (-v[low, 1] - 0.20)
    v[:, 1] *= 1.0 + 0.04 * np.clip(v[:, 2], 0, None)
    m._normals = None


def valve() -> list[mk.Mesh]:
    tilt, y, z = D(22), -0.435, 0.325
    out = []
    h = mk.cylinder("ventilgehaeuse", 0.205, 0.178, 0.19, seg=24, mat=PLASTIC)
    h.rotate(rx=D(90) + tilt).translate(0, y, z)
    out.append(h)
    c = mk.cylinder("ventildeckel", 0.188, 0.158, 0.055, seg=24, mat=RUBBER_D)
    c.rotate(rx=D(90) + tilt).translate(0, y - 0.042, z + 0.103)
    out.append(c)
    for i, rad in enumerate((0.064, 0.119)):
        r = mk.torus(f"ventilring{i}", rad, 0.011, 20, 6, mat=METAL)
        r.rotate(rx=D(90) + tilt).translate(0, y - 0.055, z + 0.132)
        out.append(r)
    for i in range(6):
        sp = mk.rounded_box(f"ventilsteg{i}", (0.021, 0.021, 0.235), 0.5,
                            seg_u=6, seg_v=4, mat=METAL)
        sp.rotate(rx=D(90)).rotate(rz=i * math.pi / 3).rotate(rx=tilt)
        sp.translate(0, y - 0.053, z + 0.130)
        out.append(sp)
    cap = mk.cylinder("ventilkappe", 0.042, 0.034, 0.045, seg=18, mat=PLASTIC)
    cap.rotate(rx=D(90) + tilt).translate(0, y - 0.062, z + 0.148)
    out.append(cap)
    return out


def cartridges() -> list[mk.Mesh]:
    out = []
    for side, s in (("l", 1.0), ("r", -1.0)):
        ang = D(-s * 38)
        px, py, pz = s * 0.495, -0.235, 0.162

        port = mk.cylinder(f"bajonett_{side}", 0.178, 0.160, 0.155, seg=18, mat=PLASTIC)
        port.rotate(rz=D(90)).rotate(ry=ang).translate(px, py, pz)
        out.append(port)
        ring = mk.torus(f"bajonettring_{side}", 0.176, 0.022, 18, 6, mat=RUBBER_D)
        ring.rotate(rz=D(90)).rotate(ry=ang).translate(
            px + s * 0.062, py, pz - 0.047)
        out.append(ring)

        # flache Filterkassette, dünne Achse zur Maske hin
        fx, fz = px + s * 0.158, pz - 0.122
        cart = mk.rounded_box(f"filter_{side}", (0.175, 0.40, 0.445), 0.36,
                              seg_u=14, seg_v=10, mat=FILTER)
        cart.rotate(ry=ang).translate(fx, py, fz)
        out.append(cart)
        band = mk.rounded_box(f"filterband_{side}", (0.188, 0.060, 0.458), 0.36,
                              seg_u=12, seg_v=8, mat=FILTER_B)
        band.rotate(ry=ang).translate(fx, py - 0.132, fz)
        out.append(band)
        rim = mk.rounded_box(f"filterkante_{side}", (0.196, 0.415, 0.072), 0.4,
                             seg_u=12, seg_v=8, mat=FILTER_B)
        rim.rotate(ry=ang).translate(fx, py, fz + 0.203)
        out.append(rim)
    return out


def _hood_shell(name, size, round_, seg_u, seg_v, smooth=True) -> mk.Mesh:
    """Grundform der Haube: oben flacher, hinten ausgestellt, zum Hals hin
    enger. Das gibt die Silhouette einer Kapuze statt einer Kugel."""
    m = mk.rounded_box(name, size, round_, seg_u=seg_u, seg_v=seg_v, mat=HOOD)
    v = m.verts
    top = np.clip(v[:, 1] / (size[1] / 2), 0, 1)
    v[:, 1] -= 0.10 * size[1] / 2 * top ** 2          # Scheitel abflachen
    back = np.clip(-v[:, 2] / (size[2] / 2), 0, 1)
    v[:, 2] -= 0.13 * size[2] / 2 * back ** 2         # Hinterkopf ausstellen
    v[:, 1] -= 0.06 * size[1] / 2 * back ** 2
    low = np.clip(-v[:, 1] / (size[1] / 2), 0, 1)
    v[:, 0] *= 1.0 - 0.05 * low ** 2                  # nur leicht enger:
    v[:, 2] *= 1.0 - 0.03 * low ** 2                  # der Kopf muss drin bleiben
    if not smooth:
        # Unregelmäßige Facetten lesen sich wie zerknitterter Stoff,
        # gleichmäßige wie ein Polyeder. Fester Startwert, damit das
        # Modell reproduzierbar bleibt.
        rng = np.random.default_rng(7)
        r = np.linalg.norm(v, axis=1, keepdims=True)
        v += (v / np.maximum(r, 1e-9)) * rng.normal(0, 0.022, (len(v), 1))
        v += rng.normal(0, 0.012, v.shape)
    m._normals = None
    m.smooth = smooth
    return m


def _hood_common(hx, hy, hz, out, seam=True):
    """Nur noch die Nackennaht – Kragen und Nackenschutz sind entfallen."""
    if seam:
        sm = mk.arc_strap("nackennaht", (hx, hy + 0.70, hz - 0.30),
                          (hx, hy - 0.62, hz - 0.62),
                          bow=(0.0, 0.0, -0.34), width=0.055, thick=0.030,
                          seg=14, mat=HOOD_D)
        out.append(sm)


def hood(style: str = "falten") -> list[mk.Mesh]:
    """Weiße Schutzkapuze. style: 'glatt' | 'facetten' | 'falten'."""
    out: list[mk.Mesh] = []
    hx, hy, hz = HEAD_C

    if style == "facetten":
        shell = _hood_shell("kapuze", (1.44, 1.56, 1.50), 0.52,
                            seg_u=15, seg_v=10, smooth=False)
    else:
        shell = _hood_shell("kapuze", (1.44, 1.56, 1.50), 0.56,
                            seg_u=30, seg_v=19)
    shell.translate(hx, hy, hz)
    out.append(shell)

    # Schirm über der Gesichtsöffnung: harte Kante statt weicher Wölbung
    brim = mk.ellipsoid_ring("kapuzenschirm", (1.44, 1.56, 1.50), 0.56,
                             u_outer=0.88, v_outer=0.80,
                             u_inner=0.64, v_inner=0.56, v_center=0.05,
                             swell=1.07, thickness=0.11, seg_t=30, mat=HOOD)
    brim.translate(hx, hy, hz)
    brim.smooth = style != "facetten"
    out.append(brim)
    edge = mk.ellipsoid_ring("schirmkante", (1.44, 1.56, 1.50), 0.56,
                             u_outer=0.90, v_outer=0.82,
                             u_inner=0.84, v_inner=0.76, v_center=0.05,
                             swell=1.085, thickness=0.05, seg_t=30, mat=HOOD_D)
    edge.translate(hx, hy, hz)
    edge.smooth = style != "facetten"
    out.append(edge)

    if style == "falten":
        # Stofffalten: flache Wülste vom Schirm über den Scheitel nach hinten
        for i, (sx, y0, y1, bw) in enumerate((
                (1, 0.46, 0.10, 0.30), (-1, 0.46, 0.10, 0.30),
                (1, 0.10, -0.34, 0.26), (-1, 0.10, -0.34, 0.26),
                (0, 0.66, 0.28, 0.22))):
            f = mk.arc_strap(
                f"falte{i}",
                (hx + sx * 0.46, hy + y0, hz + 0.34),
                (hx + sx * 0.30, hy + y1, hz - 0.74),
                bow=(sx * bw, 0.10, 0.0), width=0.085, thick=0.034,
                seg=16, mat=HOOD)
            out.append(f)
        # Zugkordel-Kanal rund um die Öffnung
        for i in range(14):
            a = i / 14 * 2 * math.pi
            g = mk.rounded_box(f"raffung{i}", (0.07, 0.07, 0.10), 0.5,
                               seg_u=6, seg_v=5, mat=HOOD_D)
            g.translate(hx + 0.60 * math.cos(a), hy + 0.05 + 0.60 * math.sin(a),
                        hz + 0.60)
            out.append(g)

    _hood_common(hx, hy, hz, out, seam=style != "facetten")
    return out


def harness() -> list[mk.Mesh]:
    out = []
    # Kurze Gurte, die wie in der Referenz über der Kapuze liegen und
    # seitlich in einer Schnalle enden – kein Aufbau hinter dem Kopf mehr.
    runs = [
        ("oben", (0.38, 0.60, 0.06), (0.50, 0.50, -1.05), (0.40, 0.26, 0.0), 0.090),
        ("mitte", (0.62, 0.08, -0.04), (0.66, 0.10, -1.08), (0.26, 0.04, 0.0), 0.085),
        ("unten", (0.50, -0.42, -0.06), (0.56, -0.26, -1.02), (0.22, -0.10, 0.0), 0.080),
    ]
    for nm, a, b, bow, w in runs:
        for side, s in (("l", 1.0), ("r", -1.0)):
            st = mk.arc_strap(f"gurt_{nm}_{side}",
                              (s * a[0], a[1], a[2]), (s * b[0], b[1], b[2]),
                              bow=(s * bow[0], bow[1], bow[2]),
                              width=w, thick=0.050, seg=12, mat=STRAP)
            out.append(st)
            for tag, pt in (("v", a), ("h", b)):
                bk = mk.rounded_box(f"schnalle_{nm}_{tag}_{side}",
                                    (0.11, w + 0.06, 0.12), 0.4,
                                    seg_u=6, seg_v=5, mat=PLASTIC)
                bk.translate(s * (pt[0] + 0.03), pt[1], pt[2] - 0.04)
                out.append(bk)
    return out


# Mit Kapuze sitzt die Maske auf dem Stoff statt auf der Haut, muss also
# um die Stoffdicke nach vorn. Kapuzenoberfläche liegt 0.72 vor der
# Kopfmitte, die nackte Haut 0.625.
MASK_FWD = -0.30
HOOD_STYLE = "facetten"   # "glatt" | "facetten" | "falten"


def build_parts(with_hood: bool = True) -> tuple[list[mk.Mesh], list[mk.Mesh]]:
    """Gibt Maske und Kapuze getrennt zurück, beide im selben Koordinaten-
    system. Zusammengesetzt ergeben sie das Gesamtmodell."""
    mask = [facepiece()]
    mask += lens_and_frame()
    mask += [
        mk.rounded_box("maskenhoehlung", (0.96, 1.00, 0.30), 0.55,
                       seg_u=16, seg_v=12,
                       mat=CAVITY).translate(0, 0.10, -0.02),
        mk.rounded_box("innenmaske", (0.66, 0.46, 0.33), 0.52,
                       seg_u=12, seg_v=10,
                       mat=INNER).translate(0, -0.25, 0.185),
    ]
    mask += valve()
    mask += cartridges()
    if not with_hood:
        # Ohne Kapuze gehört die Kopfspinne dazu, sonst hält nichts.
        return mask + harness(), []
    for m in mask:
        m.translate(0, 0, MASK_FWD)
    return mask, hood(HOOD_STYLE)


def build(with_hood: bool = True) -> list[mk.Mesh]:
    a, b = build_parts(with_hood)
    return a + b


def to_roblox(parts: list[mk.Mesh]) -> list[mk.Mesh]:
    """Dreht das Modell in die Roblox-Ausrichtung (Gesicht nach -Z) und legt
    den Ursprung auf den Punkt, der am FaceFrontAttachment sitzt."""
    mx, my, mz = MOUNT
    for m in parts:
        m.rotate(ry=math.pi)              # +Z -> -Z
        m.translate(mx, -my, mz)          # gedrehter Montagepunkt -> Ursprung
    return parts


def head_block() -> list[mk.Mesh]:
    """Vergleichskopf im Stil des klassischen Roblox-Kopfs: abgerundeter
    Block, etwas breiter als hoch. Dient nur der Größenprobe und wird nicht
    mit exportiert."""
    skin = mk.Material("kopf", (0.92, 0.78, 0.22), spec=0.20, shine=18)
    h = mk.rounded_box("kopf", (HEAD, HEAD, HEAD), 0.46, seg_u=30, seg_v=20, mat=skin)
    h.translate(0, 0, FACE_FRONT)         # Kopfmitte 0.6 hinter dem Gesicht
    return [h]


def check_coverage(mask, hd, views=24, size=300) -> int:
    """Rendert den Kopf in Signalfarbe aus vielen Richtungen und zählt die
    Pixel, auf denen er zu sehen ist. 0 heißt: keine Haut mehr sichtbar."""
    import numpy as _np
    from PIL import Image

    head = head_block()
    head[0].material = mk.Material("probe", (1.0, 0.0, 1.0), spec=0.0, shine=1)
    tmp = Path("/tmp/_cov.png")
    worst, total = 0, 0
    for i in range(views):
        yaw = 2 * math.pi * i / views
        for pitch in (-0.55, 0.0, 0.55):
            r3.render(mask + hd + head, tmp, size=(size, size), yaw=yaw,
                      pitch=pitch, fov=32, samples=1, margin=1.02,
                      vignette=0.0)
            a = _np.asarray(Image.open(tmp).convert("RGB")).astype(int)
            hit = int(((a[:, :, 0] > 150) & (a[:, :, 1] < 90)
                       & (a[:, :, 2] > 150)).sum())
            total += hit
            worst = max(worst, hit)
    tmp.unlink(missing_ok=True)
    return total, worst


def _centre(meshes):
    lo, hi = mk.bounds(meshes)
    return (lo + hi) / 2


def main() -> int:
    mask, hd = build_parts()
    parts = to_roblox(mask + hd)
    out_dir = ROOT / "models"
    out_dir.mkdir(exist_ok=True)
    info = mk.write_obj(out_dir / "respirator.obj", parts)
    print(f"  Farbtafel       {info['texture'].name}")
    if info["flipped"]:
        print(f"  Normalen gedreht bei: {', '.join(info['flipped'])}")
    lo, hi = mk.bounds(parts)
    print(f"  respirator.obj  {info['tris']} Dreiecke, {info['verts']} Eckpunkte, "
          f"{info['materials']} Materialien")
    print(f"  Maße (Studs)    B {hi[0]-lo[0]:.2f}  H {hi[1]-lo[1]:.2f}  "
          f"T {hi[2]-lo[2]:.2f}")
    body = [m for m in parts if m.name == "maskenkoerper"][0]
    bl, bh = body.verts.min(axis=0), body.verts.max(axis=0)
    print(f"  Maskenkörper    B {bh[0]-bl[0]:.2f} ({(bh[0]-bl[0])/HEAD*100:.0f} % "
          f"der Kopfbreite)  H {bh[1]-bl[1]:.2f} "
          f"({(bh[1]-bl[1])/HEAD*100:.0f} % der Kopfhöhe)")
    print(f"  Ursprung        auf FaceFrontAttachment, Gesicht nach -Z")
    back = hi[2] - (FACE_FRONT + HEAD / 2)
    print(f"  Überstand hinten {back:+.3f} Studs hinter dem Kopf")

    P = math.pi                                   # Gesicht zeigt nach -Z
    # Einzelteile zum eigenen Ausrichten
    im = mk.write_obj(out_dir / "respirator_maske.obj", mask)
    ih = mk.write_obj(out_dir / "respirator_kapuze.obj", hd)
    cm, ch = _centre(mask), _centre(hd)
    d = cm - ch
    print(f"  respirator_maske.obj   {im['tris']} Dreiecke")
    print(f"  respirator_kapuze.obj  {ih['tris']} Dreiecke")
    print(f"  Versatz Maske gegenüber Kapuze (Mittelpunkte):")
    print(f"      x {d[0]:+.4f}   y {d[1]:+.4f}   z {d[2]:+.4f}  Studs")
    for nm, grp in (("maske", mask), ("kapuze", hd)):
        r3.render(grp, out_dir / f"respirator_teil_{nm}.png", size=(560, 560),
                  yaw=math.pi - 0.72, pitch=0.18, fov=30, samples=3, margin=1.05)

    views = [("front", P, 0.05), ("dreiviertel", P - 0.72, 0.18),
             ("seite", P - 1.50, 0.08), ("oben", P - 0.65, 0.72)]
    paths = []
    for nm, yaw, pitch in views:
        p = r3.render(parts, out_dir / f"respirator_{nm}.png", size=(620, 620),
                      yaw=yaw, pitch=pitch, fov=30, samples=3, margin=1.03)
        paths.append(p)
    r3.sheet(paths, out_dir / "respirator_uebersicht.png", cols=4)

    r3.render(parts, out_dir / "respirator_gross.png", size=(1000, 1000),
              yaw=P - 0.62, pitch=0.16, fov=26, samples=3, margin=1.06)
    for nm, yaw in (("am_kopf", P - 0.72), ("am_kopf_front", P - 0.08)):
        r3.render(parts + head_block(), out_dir / f"respirator_{nm}.png",
                  size=(700, 700), yaw=yaw, pitch=0.14, fov=28, samples=3,
                  margin=1.05)
    print("  4 Ansichten, respirator_uebersicht.png, respirator_gross.png, "
          "respirator_am_kopf.png")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
