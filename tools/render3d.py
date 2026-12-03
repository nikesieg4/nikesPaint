"""Software-Renderer für die Modelle aus modelkit.py.

Z-Buffer-Rasterizer mit perspektivisch korrekter Interpolation,
Blinn-Phong-Beleuchtung, Transparenz und Kantenglättung durch
Überabtastung. Braucht nur numpy und Pillow – kein OpenGL, kein Browser.
"""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
from PIL import Image

from modelkit import Mesh


# ───────────────────────── Beleuchtung ─────────────────────────
def _n(v):
    v = np.asarray(v, dtype=float)
    return v / np.linalg.norm(v)


LIGHTS = [
    # Richtung (zur Lichtquelle), Farbe, Stärke
    (_n([-0.55, 0.78, 0.70]), np.array([1.00, 0.97, 0.92]), 1.05),   # Führungslicht
    (_n([0.85, 0.12, 0.40]), np.array([0.62, 0.72, 0.86]), 0.42),    # Aufhellung
    (_n([0.10, -0.35, -0.95]), np.array([0.80, 0.86, 1.00]), 0.55),  # Kante hinten
]
SKY = np.array([0.42, 0.47, 0.55])
GROUND = np.array([0.13, 0.13, 0.15])


def _camera(yaw, pitch, dist, target):
    eye = np.array([
        target[0] + dist * math.cos(pitch) * math.sin(yaw),
        target[1] + dist * math.sin(pitch),
        target[2] + dist * math.cos(pitch) * math.cos(yaw),
    ])
    fwd = _n(np.array(target) - eye)
    right = _n(np.cross(fwd, [0, 1, 0]))
    up = np.cross(right, fwd)
    return eye, np.stack([right, up, fwd])


def fit_camera(meshes: list[Mesh], fov=30.0, margin=1.18):
    """Zielpunkt und Abstand so wählen, dass alles ins Bild passt."""
    allv = np.vstack([m.verts for m in meshes])
    lo, hi = allv.min(axis=0), allv.max(axis=0)
    target = (lo + hi) / 2
    radius = float(np.linalg.norm(hi - lo) / 2)
    dist = margin * radius / math.tan(math.radians(fov) / 2)
    return tuple(target), dist


def render(meshes: list[Mesh], out: str | Path, size=(760, 760), yaw=0.6,
           pitch=0.22, dist=None, fov=28.0, target=None, samples=3,
           bg_top=(0.16, 0.18, 0.22), bg_bottom=(0.07, 0.08, 0.10),
           vignette=0.55, margin=1.18) -> Path:
    if target is None or dist is None:
        t_auto, d_auto = fit_camera(meshes, fov, margin)
        target = t_auto if target is None else target
        dist = d_auto if dist is None else dist
    W, H = size
    SW, SH = W * samples, H * samples
    eye, basis = _camera(yaw, pitch, dist, target)
    focal = (SH / 2) / math.tan(math.radians(fov) / 2)

    # Hintergrundverlauf
    t = np.linspace(0, 1, SH)[:, None]
    col = (np.array(bg_top) * (1 - t) + np.array(bg_bottom) * t)
    color = np.repeat(col[:, None, :], SW, axis=1).astype(np.float32)
    zbuf = np.full((SH, SW), np.inf, dtype=np.float32)

    opaque, clear = [], []
    for m in meshes:
        (clear if (m.material and m.material.alpha < 0.999) else opaque).append(m)

    for m in opaque:
        _draw(m, color, zbuf, eye, basis, focal, SW, SH, write_z=True)
    # Durchsichtiges zuletzt, von hinten nach vorn
    for m in sorted(clear, key=lambda q: -float(
            np.dot(q.verts.mean(axis=0) - eye, basis[2]))):
        _draw(m, color, zbuf, eye, basis, focal, SW, SH, write_z=False)

    if vignette > 0:
        yy, xx = np.mgrid[0:SH, 0:SW]
        r = np.sqrt(((xx / SW - .5) * 2) ** 2 + ((yy / SH - .5) * 2) ** 2)
        color *= (1 - vignette * np.clip(r - 0.55, 0, None) ** 2)[:, :, None]

    img = np.clip(color, 0, 1)
    img = img ** (1 / 1.05)                                   # leichte Gammakurve
    out = Path(out)
    Image.fromarray((img * 255).astype(np.uint8)).resize((W, H), Image.LANCZOS).save(out)
    return out


def _draw(mesh: Mesh, color, zbuf, eye, basis, focal, SW, SH, write_z):
    mat = mesh.material
    base = np.array(mat.color, dtype=float)
    alpha = mat.alpha
    spec, shine = mat.spec, mat.shine

    v = mesh.verts
    nrm = mesh.normals()
    rel = v - eye
    cam = rel @ basis.T                                        # x rechts, y oben, z vorn
    depth = cam[:, 2]
    safe = np.maximum(depth, 1e-4)
    sx = SW / 2 + cam[:, 0] / safe * focal
    sy = SH / 2 - cam[:, 1] / safe * focal

    view_dir_all = -rel / np.maximum(
        np.linalg.norm(rel, axis=1, keepdims=True), 1e-9)

    for tri in mesh.faces:
        i0, i1, i2 = tri
        if depth[i0] <= 0.02 or depth[i1] <= 0.02 or depth[i2] <= 0.02:
            continue
        x0, y0 = sx[i0], sy[i0]
        x1, y1 = sx[i1], sy[i1]
        x2, y2 = sx[i2], sy[i2]
        area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(area) < 1e-9:
            continue
        minx = max(int(math.floor(min(x0, x1, x2))), 0)
        maxx = min(int(math.ceil(max(x0, x1, x2))), SW - 1)
        miny = max(int(math.floor(min(y0, y1, y2))), 0)
        maxy = min(int(math.ceil(max(y0, y1, y2))), SH - 1)
        if minx > maxx or miny > maxy:
            continue

        px = np.arange(minx, maxx + 1) + 0.5
        py = np.arange(miny, maxy + 1) + 0.5
        gx, gy = np.meshgrid(px, py)
        w0 = ((x1 - gx) * (y2 - gy) - (x2 - gx) * (y1 - gy)) / area
        w1 = ((x2 - gx) * (y0 - gy) - (x0 - gx) * (y2 - gy)) / area
        w2 = 1.0 - w0 - w1
        inside = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
        if not inside.any():
            continue

        iz = w0 / depth[i0] + w1 / depth[i1] + w2 / depth[i2]
        zz = 1.0 / np.maximum(iz, 1e-9)
        sub = zbuf[miny:maxy + 1, minx:maxx + 1]
        hit = inside & (zz < sub - 1e-5)
        if not hit.any():
            continue

        # perspektivisch korrekte Gewichte
        b0 = (w0 / depth[i0]) * zz
        b1 = (w1 / depth[i1]) * zz
        b2 = (w2 / depth[i2]) * zz
        hb0, hb1, hb2 = b0[hit], b1[hit], b2[hit]

        if mesh.smooth:
            nn = (hb0[:, None] * nrm[i0] + hb1[:, None] * nrm[i1]
                  + hb2[:, None] * nrm[i2])
        else:
            fn = np.cross(v[i1] - v[i0], v[i2] - v[i0])
            fn = fn / max(np.linalg.norm(fn), 1e-12)
            nn = np.repeat(fn[None, :], hb0.size, axis=0)
        nn = nn / np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)

        vd = (hb0[:, None] * view_dir_all[i0] + hb1[:, None] * view_dir_all[i1]
              + hb2[:, None] * view_dir_all[i2])
        vd = vd / np.maximum(np.linalg.norm(vd, axis=1, keepdims=True), 1e-9)
        # Normalen immer zur Kamera drehen (offene Flächen bleiben beleuchtet)
        flip = (nn * vd).sum(axis=1) < 0
        nn[flip] *= -1

        up = np.clip(nn[:, 1:2], -1, 1)
        shaded = base * (SKY * (0.5 + 0.5 * up) + GROUND * (0.5 - 0.5 * up))
        for ldir, lcol, lint in LIGHTS:
            ndl = np.clip(nn @ ldir, 0, None)[:, None]
            shaded = shaded + base * lcol * (lint * ndl)
            if spec > 0:
                hv = ldir + vd
                hv = hv / np.maximum(np.linalg.norm(hv, axis=1, keepdims=True), 1e-9)
                ndh = np.clip((nn * hv).sum(axis=1), 0, None)[:, None]
                shaded = shaded + lcol * (spec * lint * ndh ** shine)
        if mat.emissive:
            shaded = shaded + base * mat.emissive

        tgt = color[miny:maxy + 1, minx:maxx + 1]
        if alpha >= 0.999:
            tgt[hit] = shaded
        else:
            # Durchsicht wird an flachen Winkeln dichter (Fresnel-Näherung)
            fres = (1 - np.abs((nn * vd).sum(axis=1)))[:, None] ** 3
            a = np.clip(alpha + (1 - alpha) * fres * 0.9, 0, 1)
            tgt[hit] = tgt[hit] * (1 - a) + shaded * a
        if write_z:
            sub[hit] = zz[hit]


def sheet(paths: list[str | Path], out: str | Path, cols: int = None) -> Path:
    """Mehrere Renderings zu einer Übersicht zusammenfügen."""
    ims = [Image.open(p).convert("RGB") for p in paths]
    cols = cols or len(ims)
    rows = (len(ims) + cols - 1) // cols
    w, h = ims[0].size
    out_img = Image.new("RGB", (w * cols, h * rows), (18, 20, 24))
    for i, im in enumerate(ims):
        out_img.paste(im, ((i % cols) * w, (i // cols) * h))
    out = Path(out)
    out_img.save(out)
    return out
