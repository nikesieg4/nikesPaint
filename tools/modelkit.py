"""Kleines Mesh-Werkzeug: Grundkörper, Transformationen, OBJ/MTL-Export.

Alles in Studs (1.0 = 1 Roblox-Stud), Blickrichtung des Trägers ist +Z,
oben ist +Y. Nur numpy nötig.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np


# ───────────────────────────── Material ─────────────────────────────
@dataclass
class Material:
    name: str
    color: tuple[float, float, float] = (0.8, 0.8, 0.8)
    spec: float = 0.3          # Glanzstärke
    shine: float = 24.0        # Glanzhärte
    alpha: float = 1.0
    emissive: float = 0.0

    def mtl(self) -> str:
        r, g, b = self.color
        s = self.spec
        return (f"newmtl {self.name}\n"
                f"Kd {r:.4f} {g:.4f} {b:.4f}\n"
                f"Ka {r*0.12:.4f} {g*0.12:.4f} {b*0.12:.4f}\n"
                f"Ks {s:.4f} {s:.4f} {s:.4f}\n"
                f"Ns {self.shine:.1f}\n"
                f"d {self.alpha:.3f}\n"
                f"illum 2\n")


# ───────────────────────────── Mesh ─────────────────────────────
@dataclass
class Mesh:
    name: str
    verts: np.ndarray                      # (N,3)
    faces: np.ndarray                      # (M,3) int
    material: Material = None              # type: ignore[assignment]
    smooth: bool = True
    _normals: np.ndarray | None = field(default=None, repr=False)

    def copy(self) -> "Mesh":
        return Mesh(self.name, self.verts.copy(), self.faces.copy(),
                    self.material, self.smooth)

    # ── Transformationen (geben self zurück, damit sie sich ketten lassen) ──
    def translate(self, x=0.0, y=0.0, z=0.0) -> "Mesh":
        self.verts = self.verts + np.array([x, y, z], dtype=float)
        self._normals = None
        return self

    def scale(self, x=1.0, y=None, z=None) -> "Mesh":
        y = x if y is None else y
        z = x if z is None else z
        self.verts = self.verts * np.array([x, y, z], dtype=float)
        self._normals = None
        return self

    def rotate(self, rx=0.0, ry=0.0, rz=0.0) -> "Mesh":
        for axis, ang in (("x", rx), ("y", ry), ("z", rz)):
            if abs(ang) < 1e-12:
                continue
            c, s = math.cos(ang), math.sin(ang)
            if axis == "x":
                m = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
            elif axis == "y":
                m = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
            else:
                m = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
            self.verts = self.verts @ m.T
        self._normals = None
        return self

    def bend_z(self, amount: float) -> "Mesh":
        """Wölbt das Netz um die Y-Achse nach vorn – für Visier und Gurte."""
        x = self.verts[:, 0]
        self.verts[:, 2] = self.verts[:, 2] - amount * x * x
        self._normals = None
        return self

    # ── Normalen ──
    def normals(self) -> np.ndarray:
        if self._normals is not None:
            return self._normals
        v, f = self.verts, self.faces
        fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
        ln = np.linalg.norm(fn, axis=1, keepdims=True)
        fn = fn / np.maximum(ln, 1e-12)
        if not self.smooth:
            self._normals = fn
            return fn
        vn = np.zeros_like(v)
        for i in range(3):
            np.add.at(vn, f[:, i], fn)
        ln = np.linalg.norm(vn, axis=1, keepdims=True)
        self._normals = vn / np.maximum(ln, 1e-12)
        return self._normals

    @property
    def tri_count(self) -> int:
        return len(self.faces)


# ───────────────────────────── Grundkörper ─────────────────────────────
def _pw(x: np.ndarray, e: float) -> np.ndarray:
    """Vorzeichenerhaltende Potenz – Basis der Superellipsoide."""
    return np.sign(x) * (np.abs(x) ** e)


def rounded_box(name, size=(1, 1, 1), round_=0.35, seg_u=28, seg_v=16,
                mat: Material = None) -> Mesh:
    """Superellipsoid: round_=1 ergibt eine Kugel, gegen 0 einen Quader."""
    u = np.linspace(-math.pi, math.pi, seg_u + 1)
    v = np.linspace(-math.pi / 2, math.pi / 2, seg_v + 1)
    uu, vv = np.meshgrid(u, v)
    cv, su = _pw(np.cos(vv), round_), _pw(np.sin(uu), round_)
    cu, sv = _pw(np.cos(uu), round_), _pw(np.sin(vv), round_)
    x = size[0] / 2 * cv * cu
    y = size[1] / 2 * sv
    z = size[2] / 2 * cv * su
    verts = np.stack([x.ravel(), y.ravel(), z.ravel()], axis=1)
    faces = _grid_faces(seg_v + 1, seg_u + 1, wrap_u=True)
    return _dedupe(Mesh(name, verts, faces, mat))


def cylinder(name, r_bottom=0.5, r_top=0.5, height=1.0, seg=24,
             caps=True, mat: Material = None) -> Mesh:
    """Zylinder/Kegelstumpf entlang der Y-Achse, Mittelpunkt im Ursprung."""
    ang = np.linspace(0, 2 * math.pi, seg, endpoint=False)
    rings = []
    for t, r in ((-0.5, r_bottom), (0.5, r_top)):
        rings.append(np.stack([r * np.cos(ang), np.full(seg, t * height),
                               r * np.sin(ang)], axis=1))
    verts = np.vstack(rings)
    faces = []
    for i in range(seg):
        j = (i + 1) % seg
        a, b, c, d = i, j, seg + j, seg + i
        faces += [[a, c, b], [a, d, c]]
    if caps:
        bi = len(verts)
        verts = np.vstack([verts, [[0, -height / 2, 0], [0, height / 2, 0]]])
        for i in range(seg):
            j = (i + 1) % seg
            faces.append([bi, i, j])
            faces.append([bi + 1, seg + j, seg + i])
    return Mesh(name, verts, np.array(faces, dtype=int), mat)


def torus(name, radius=1.0, tube=0.15, seg_major=32, seg_minor=12,
          mat: Material = None) -> Mesh:
    u = np.linspace(0, 2 * math.pi, seg_major, endpoint=False)
    v = np.linspace(0, 2 * math.pi, seg_minor, endpoint=False)
    uu, vv = np.meshgrid(u, v)
    x = (radius + tube * np.cos(vv)) * np.cos(uu)
    z = (radius + tube * np.cos(vv)) * np.sin(uu)
    y = tube * np.sin(vv)
    verts = np.stack([x.ravel(), y.ravel(), z.ravel()], axis=1)
    faces = _grid_faces(seg_minor, seg_major, wrap_u=True, wrap_v=True)
    return Mesh(name, verts, faces, mat)


def shell_patch(name, size=(1.0, 1.0), bulge=0.25, thickness=0.0,
                seg_u=24, seg_v=16, mat: Material = None) -> Mesh:
    """Gewölbte Platte in der XY-Ebene, nach +Z gewölbt – Visier, Blenden."""
    sx, sy = size
    u = np.linspace(-1, 1, seg_u + 1)
    v = np.linspace(-1, 1, seg_v + 1)
    uu, vv = np.meshgrid(u, v)
    x = uu * sx / 2
    y = vv * sy / 2
    z = bulge * (1 - uu ** 2) * (1 - 0.45 * vv ** 2)
    front = np.stack([x.ravel(), y.ravel(), z.ravel()], axis=1)
    if thickness <= 0:
        return Mesh(name, front, _grid_faces(seg_v + 1, seg_u + 1), mat)
    back = front.copy()
    back[:, 2] -= thickness
    n = len(front)
    verts = np.vstack([front, back])
    f1 = _grid_faces(seg_v + 1, seg_u + 1)
    f2 = _grid_faces(seg_v + 1, seg_u + 1)[:, ::-1] + n
    rim = []
    w = seg_u + 1
    for i in range(seg_u):
        t0, t1 = i, i + 1
        b0, b1 = n + i, n + i + 1
        rim += [[t0, b0, b1], [t0, b1, t1]]
        t0, t1 = (seg_v) * w + i, (seg_v) * w + i + 1
        b0, b1 = n + t0, n + t1
        rim += [[t1, b1, b0], [t1, b0, t0]]
    for j in range(seg_v):
        l0, l1 = j * w, (j + 1) * w
        r0, r1 = l0 + seg_u, l1 + seg_u
        rim += [[l1, n + l1, n + l0], [l1, n + l0, l0]]
        rim += [[r0, n + r0, n + r1], [r0, n + r1, r1]]
    faces = np.vstack([f1, f2, np.array(rim, dtype=int)])
    return Mesh(name, verts, faces, mat)


def ellipsoid_patch(name, size=(1, 1, 1), round_=0.6, u_span=(-1.0, 1.0),
                    v_span=(-0.6, 0.9), swell=1.0, thickness=0.0,
                    seg_u=26, seg_v=18, mat: Material = None) -> Mesh:
    """Ausschnitt aus einem Superellipsoid – schmiegt sich an einen Körper
    derselben Form an. u ist der Winkel um die Y-Achse (0 = +Z = vorn),
    v die Höhe im Bogenmaß. swell schiebt die Schale nach außen."""
    u = np.linspace(math.pi / 2 + u_span[0], math.pi / 2 + u_span[1], seg_u + 1)
    v = np.linspace(v_span[0], v_span[1], seg_v + 1)
    uu, vv = np.meshgrid(u, v)

    def surf(k):
        a, b, c = (size[0] / 2 * k, size[1] / 2 * k, size[2] / 2 * k)
        cv, sv = _pw(np.cos(vv), round_), _pw(np.sin(vv), round_)
        cu, su = _pw(np.cos(uu), round_), _pw(np.sin(uu), round_)
        return np.stack([(a * cv * cu).ravel(), (b * sv).ravel(),
                         (c * cv * su).ravel()], axis=1)

    outer = surf(swell)
    if thickness <= 0:
        return Mesh(name, outer, _grid_faces(seg_v + 1, seg_u + 1), mat)
    inner = surf(swell - thickness)
    n = len(outer)
    verts = np.vstack([outer, inner])
    faces = [_grid_faces(seg_v + 1, seg_u + 1),
             _grid_faces(seg_v + 1, seg_u + 1)[:, ::-1] + n]
    rim, w = [], seg_u + 1
    for i in range(seg_u):
        a0, a1 = i, i + 1
        rim += [[a0, n + a0, n + a1], [a0, n + a1, a1]]
        b0, b1 = seg_v * w + i, seg_v * w + i + 1
        rim += [[b1, n + b1, n + b0], [b1, n + b0, b0]]
    for j in range(seg_v):
        l0, l1 = j * w, (j + 1) * w
        r0, r1 = l0 + seg_u, l1 + seg_u
        rim += [[l1, n + l1, n + l0], [l1, n + l0, l0]]
        rim += [[r0, n + r0, n + r1], [r0, n + r1, r1]]
    return Mesh(name, verts, np.vstack(faces + [np.array(rim, dtype=int)]), mat)


def _se_point(size, round_, u, v, k):
    """Punkt auf dem Superellipsoid; u = 0 zeigt nach +Z (vorn)."""
    a, b, c = size[0] / 2 * k, size[1] / 2 * k, size[2] / 2 * k
    uu = u + math.pi / 2
    cv, sv = _pw(np.cos(v), round_), _pw(np.sin(v), round_)
    cu, su = _pw(np.cos(uu), round_), _pw(np.sin(uu), round_)
    return np.stack([a * cv * cu, b * sv, c * cv * su], axis=-1)


def ellipsoid_disc(name, size=(1, 1, 1), round_=0.7, u_rad=1.0, v_rad=0.5,
                   v_center=0.3, swell=1.0, thickness=0.0, seg_r=9, seg_t=30,
                   mat: Material = None) -> Mesh:
    """Ovale Scheibe auf der Oberfläche eines Superellipsoids – z. B. ein Visier."""
    th = np.linspace(0, 2 * math.pi, seg_t, endpoint=False)
    rr = np.linspace(0, 1, seg_r + 1)[1:]
    pts, faces = [], []

    def shell(k):
        out = [_se_point(size, round_, 0.0, v_center, k)]
        for r in rr:
            u = r * u_rad * np.cos(th)
            v = v_center + r * v_rad * np.sin(th)
            out.append(_se_point(size, round_, u, v, k))
        return np.vstack([np.atleast_2d(out[0])] + [np.atleast_2d(o) for o in out[1:]])

    outer = shell(swell)
    n = len(outer)
    for i in range(seg_t):
        j = (i + 1) % seg_t
        faces.append([0, 1 + j, 1 + i])
    for r in range(seg_r - 1):
        b0 = 1 + r * seg_t
        b1 = 1 + (r + 1) * seg_t
        for i in range(seg_t):
            j = (i + 1) % seg_t
            faces += [[b0 + i, b1 + j, b1 + i], [b0 + i, b0 + j, b1 + j]]
    if thickness <= 0:
        return Mesh(name, outer, np.array(faces, dtype=int), mat)
    inner = shell(swell - thickness)
    verts = np.vstack([outer, inner])
    f = np.array(faces, dtype=int)
    rim = []
    last = 1 + (seg_r - 1) * seg_t
    for i in range(seg_t):
        j = (i + 1) % seg_t
        a, b = last + i, last + j
        rim += [[a, n + b, n + a], [a, b, n + b]]
    return Mesh(name, verts, np.vstack([f, f[:, ::-1] + n,
                                        np.array(rim, dtype=int)]), mat)


def ellipsoid_ring(name, size=(1, 1, 1), round_=0.7, u_outer=1.1, v_outer=0.6,
                   u_inner=1.0, v_inner=0.5, v_center=0.3, swell=1.0,
                   thickness=0.05, seg_t=34, mat: Material = None) -> Mesh:
    """Ovaler Rahmen auf der Oberfläche – der Rand um das Visier."""
    th = np.linspace(0, 2 * math.pi, seg_t, endpoint=False)
    loops = []
    for k in (swell, swell - thickness):
        for ur, vr in ((u_outer, v_outer), (u_inner, v_inner)):
            loops.append(_se_point(size, round_, ur * np.cos(th),
                                   v_center + vr * np.sin(th), k))
    verts = np.vstack(loops)
    faces = []

    def band(a0, b0, flip=False):
        for i in range(seg_t):
            j = (i + 1) % seg_t
            q = [[a0 + i, b0 + i, b0 + j], [a0 + i, b0 + j, a0 + j]]
            faces.extend([t[::-1] for t in q] if flip else q)

    o_out, o_in, i_out, i_in = 0, seg_t, 2 * seg_t, 3 * seg_t
    band(o_out, o_in)                 # Vorderseite
    band(i_out, i_in, flip=True)      # Rückseite
    band(o_out, i_out, flip=True)     # Außenkante
    band(o_in, i_in)                  # Innenkante
    return Mesh(name, verts, np.array(faces, dtype=int), mat)


def arc_strap(name, p0, p1, bow=(0.0, 0.3, 0.0), width=0.09, thick=0.045,
              seg=20, mat: Material = None) -> Mesh:
    """Gurt entlang einer Bezierkurve von p0 nach p1, nach bow ausgebeult."""
    p0 = np.asarray(p0, dtype=float)
    p1 = np.asarray(p1, dtype=float)
    ctrl = (p0 + p1) / 2 + np.asarray(bow, dtype=float)
    t = np.linspace(0, 1, seg + 1)[:, None]
    path = (1 - t) ** 2 * p0 + 2 * (1 - t) * t * ctrl + t ** 2 * p1
    tang = np.gradient(path, axis=0)
    tang /= np.maximum(np.linalg.norm(tang, axis=1, keepdims=True), 1e-9)
    ref = np.array([0.0, 1.0, 0.0])
    side = np.cross(tang, ref)
    bad = np.linalg.norm(side, axis=1) < 1e-6
    side[bad] = np.cross(tang[bad], np.array([1.0, 0.0, 0.0]))
    side /= np.maximum(np.linalg.norm(side, axis=1, keepdims=True), 1e-9)
    upv = np.cross(side, tang)
    ring = [(-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)]
    verts = []
    for i in range(seg + 1):
        for (a, b) in ring:
            verts.append(path[i] + side[i] * a * width + upv[i] * b * thick)
    verts = np.asarray(verts)
    faces = []
    for i in range(seg):
        for k in range(4):
            k2 = (k + 1) % 4
            a = i * 4 + k
            b = i * 4 + k2
            c = (i + 1) * 4 + k2
            d = (i + 1) * 4 + k
            faces += [[a, c, b], [a, d, c]]
    for k in (1, 2):
        faces.append([0, k, k + 1])
        base = seg * 4
        faces.append([base, base + k + 1, base + k])
    return Mesh(name, verts, np.array(faces, dtype=int), mat)


def punch_hole(mesh: Mesh, rx: float, ry: float, cx: float = 0.0,
               cy: float = 0.0, front: float = 0.0) -> Mesh:
    """Entfernt die Flächen, deren Mitte vorn (z > front) in einer Ellipse
    liegt – ergibt eine Öffnung, zum Beispiel für ein Gesicht."""
    v, f = mesh.verts, mesh.faces
    mid = v[f].mean(axis=1)
    inside = (((mid[:, 0] - cx) / rx) ** 2 + ((mid[:, 1] - cy) / ry) ** 2 < 1.0)
    mesh.faces = f[~(inside & (mid[:, 2] > front))]
    mesh._normals = None
    return mesh


def bounds(meshes: list[Mesh]) -> tuple[np.ndarray, np.ndarray]:
    allv = np.vstack([m.verts for m in meshes])
    return allv.min(axis=0), allv.max(axis=0)


def _grid_faces(rows, cols, wrap_u=False, wrap_v=False) -> np.ndarray:
    faces = []
    for r in range(rows if wrap_v else rows - 1):
        r2 = (r + 1) % rows
        for c in range(cols if wrap_u else cols - 1):
            c2 = (c + 1) % cols
            a = r * cols + c
            b = r * cols + c2
            d = r2 * cols + c
            e = r2 * cols + c2
            faces += [[a, e, b], [a, d, e]]
    return np.array(faces, dtype=int)


def _dedupe(mesh: Mesh, tol=1e-6) -> Mesh:
    """Doppelte Eckpunkte verschmelzen, damit die Normalen glatt werden."""
    key = np.round(mesh.verts / tol).astype(np.int64)
    _, idx, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    mesh.verts = mesh.verts[idx]
    f = inv[mesh.faces]
    ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])
    mesh.faces = f[ok]
    mesh._normals = None
    return mesh


# ───────────────────────────── Export ─────────────────────────────
def signed_volume(mesh: Mesh) -> float:
    v, f = mesh.verts, mesh.faces
    return float(np.einsum("ij,ij->i", v[f[:, 0]],
                           np.cross(v[f[:, 1]], v[f[:, 2]])).sum() / 6)


def orient_outward(mesh: Mesh) -> bool:
    """Dreht die Flächen eines geschlossenen Netzes nach außen.
    Gibt True zurück, wenn gedreht wurde."""
    if signed_volume(mesh) >= 0:
        return False
    mesh.faces = mesh.faces[:, ::-1].copy()
    mesh._normals = None
    return True


def write_atlas(path: str | Path, mats: list[Material], cell: int = 64,
                cols: int = 4) -> tuple[Path, dict[str, tuple[float, float]]]:
    """Schreibt eine Farbtafel: pro Material ein einfarbiges Feld.
    Gibt die UV-Mitte jedes Feldes zurück, damit das Netz sie treffen kann."""
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from nikespaint import pngtools

    rows = max(1, (len(mats) + cols - 1) // cols)
    W, H = cols * cell, rows * cell
    px = bytearray(W * H * 4)
    uv: dict[str, tuple[float, float]] = {}
    for i, m in enumerate(mats):
        cx, cy = i % cols, i // cols
        r, g, b = (max(0, min(255, int(round(c * 255)))) for c in m.color)
        for y in range(cy * cell, (cy + 1) * cell):
            o = (y * W + cx * cell) * 4
            px[o:o + cell * 4] = bytes((r, g, b, 255)) * cell
        u = (cx + 0.5) * cell / W
        v = 1.0 - (cy + 0.5) * cell / H          # OBJ zählt v von unten
        uv[m.name] = (u, v)
    path = Path(path)
    pngtools.write_rgba(path, W, H, px)
    return path, uv


def write_obj(path: str | Path, meshes: list[Mesh], scale: float = 1.0,
              check: bool = True, atlas: bool = True) -> dict:
    path = Path(path)
    mtl_path = path.with_suffix(".mtl")
    lines = [f"# {path.stem} – erzeugt mit modelkit.py",
             f"mtllib {mtl_path.name}", ""]
    off = 1
    uv_off = 1
    seen: dict[str, Material] = {}
    tris = 0
    flipped = [m.name for m in meshes if check and orient_outward(m)]
    for m in meshes:
        seen.setdefault((m.material or Material("default")).name,
                        m.material or Material("default"))
    tex_path, uv = (None, {})
    if atlas:
        tex_path, uv = write_atlas(path.with_name(path.stem + "_textur.png"),
                                   list(seen.values()))
        lines.insert(2, f"# Farbtafel: {tex_path.name}")
    for m in meshes:
        mat = m.material or Material("default")
        seen.setdefault(mat.name, mat)
        n = m.normals()
        if not m.smooth:
            n = np.repeat(n, 3, axis=0)
        lines.append(f"o {m.name}")
        lines.append(f"usemtl {mat.name}")
        for v in m.verts * scale:
            lines.append(f"v {v[0]:.5f} {v[1]:.5f} {v[2]:.5f}")
        if uv:
            tu, tv = uv[mat.name]
            lines.append(f"vt {tu:.6f} {tv:.6f}")
        vn = m.normals() if m.smooth else None
        if vn is not None:
            for q in vn:
                lines.append(f"vn {q[0]:.5f} {q[1]:.5f} {q[2]:.5f}")
        lines.append("s 1" if m.smooth else "s off")
        t_idx = uv_off if uv else None
        for f in m.faces:
            a, b, c = f + off
            if vn is not None and t_idx:
                lines.append(f"f {a}/{t_idx}/{a} {b}/{t_idx}/{b} {c}/{t_idx}/{c}")
            elif vn is not None:
                lines.append(f"f {a}//{a} {b}//{b} {c}//{c}")
            else:
                lines.append(f"f {a} {b} {c}")
        off += len(m.verts)
        if uv:
            uv_off += 1
        tris += len(m.faces)
        lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")
    mtl_body = []
    for m in seen.values():
        block = m.mtl()
        if tex_path:
            block += f"map_Kd {tex_path.name}\n"
        mtl_body.append(block)
    mtl_path.write_text("\n".join(mtl_body), encoding="utf-8")
    return {"obj": path, "mtl": mtl_path, "tris": tris, "texture": tex_path,
            "verts": off - 1, "materials": len(seen), "flipped": flipped}
