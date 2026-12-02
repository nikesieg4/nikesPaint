/* nikesPaint – 3D-Vorschau eines R6-Avatars.
   Jede Würfelseite ist unter axonometrischer Projektion ein Parallelogramm,
   also lässt sie sich mit einer affinen Canvas-Transformation exakt texturieren. */
'use strict';

const Preview3D = (() => {

  const BODY = '#f5cd30';          // klassisches Roblox-Gelb
  const HEAD = '#f5cd30';

  /* Körperteile in Studs: hw/hh/hd = halbe Breite/Höhe/Tiefe, c = Mittelpunkt */
  const PARTS = [
    { id: 'head',  hw: 0.65, hh: 0.60, hd: 0.65, c: [0, 1.60, 0], src: null },
    { id: 'torso', hw: 1.00, hh: 1.00, hd: 0.50, c: [0, 0, 0], src: 'torso' },
    { id: 'rarm',  hw: 0.50, hh: 1.00, hd: 0.50, c: [-1.5, 0, 0], src: 'right', wear: 'shirt' },
    { id: 'larm',  hw: 0.50, hh: 1.00, hd: 0.50, c: [1.5, 0, 0], src: 'left', wear: 'shirt' },
    { id: 'rleg',  hw: 0.50, hh: 1.00, hd: 0.50, c: [-0.5, -2, 0], src: 'right', wear: 'pants' },
    { id: 'lleg',  hw: 0.50, hh: 1.00, hd: 0.50, c: [0.5, -2, 0], src: 'left', wear: 'pants' },
  ];

  /* Eckpunkte je Würfelseite: p00 = Textur (0,0), p10 = (w,0), p01 = (0,h) */
  const FACES = {
    FRONT: (w, h, d) => [[-w, h, d], [w, h, d], [-w, -h, d]],
    BACK:  (w, h, d) => [[w, h, -d], [-w, h, -d], [w, -h, -d]],
    L:     (w, h, d) => [[w, h, d], [w, h, -d], [w, -h, d]],
    R:     (w, h, d) => [[-w, h, -d], [-w, h, d], [-w, -h, -d]],
    UP:    (w, h, d) => [[-w, h, -d], [w, h, -d], [-w, h, d]],
    DOWN:  (w, h, d) => [[-w, -h, d], [w, -h, d], [-w, -h, -d]],
  };
  const NORMALS = {
    FRONT: [0, 0, 1], BACK: [0, 0, -1], L: [1, 0, 0],
    R: [-1, 0, 0], UP: [0, 1, 0], DOWN: [0, -1, 0],
  };
  /* Flächenkürzel des Torsos vs. der Gliedmaßen in der Roblox-Vorlage */
  const TORSO_IDS = { FRONT: 'torso_front', BACK: 'torso_back', L: 'torso_l', R: 'torso_r',
                      UP: 'torso_up', DOWN: 'torso_down' };
  const LIMB_IDS = g => ({ FRONT: `${g}_f`, BACK: `${g}_b`, L: `${g}_l`, R: `${g}_r`,
                           UP: `${g}_u`, DOWN: `${g}_d` });

  const LIGHT = (() => { const v = [-0.35, 0.86, 0.38]; const n = Math.hypot(...v);
                         return v.map(x => x / n); })();

  function shade(face) {
    const n = NORMALS[face];
    const d = n[0] * LIGHT[0] + n[1] * LIGHT[1] + n[2] * LIGHT[2];
    return 0.62 + 0.38 * Math.max(0, d);
  }

  /* Welt → Bildschirm */
  function makeProjector(yaw, pitch, scale, ox, oy) {
    const cy = Math.cos(yaw), sy = Math.sin(yaw);
    const cp = Math.cos(pitch), sp = Math.sin(pitch);
    return ([x, y, z]) => {
      const x1 = x * cy + z * sy;
      const z1 = -x * sy + z * cy;
      const y2 = y * cp - z1 * sp;
      const z2 = y * sp + z1 * cp;
      return [ox + x1 * scale, oy - y2 * scale, z2];
    };
  }

  /**
   * @param {HTMLCanvasElement} canvas  Ziel
   * @param {object} opt
   *   textures: { shirt: {canvas, template}|null, pants: {canvas, template}|null }
   *   yaw, pitch (rad), bodyColor
   */
  function render(canvas, opt = {}) {
    const ctx = canvas.getContext('2d');
    const W = canvas.width, H = canvas.height;
    const yaw = opt.yaw ?? -0.6, pitch = opt.pitch ?? 0.28;
    const tex = opt.textures || {};
    const body = opt.bodyColor || BODY;

    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.clearRect(0, 0, W, H);
    ctx.imageSmoothingEnabled = false;

    /* Der Avatar reicht von y = +2.2 (Kopfoberkante) bis y = -3 (Fußsohle),
       dazu kommt unten der Schatten (~0.52 Studs hoch). */
    const scale = Math.min(W / 5.4, H / 6.2);
    const project = makeProjector(yaw, pitch, scale, W / 2, H / 2 - 0.685 * scale);

    /* Bodenschatten */
    const foot = project([0, -3.05, 0]);
    ctx.save();
    ctx.globalAlpha = 0.33;
    ctx.fillStyle = '#000';
    ctx.beginPath();
    ctx.ellipse(foot[0], foot[1] + scale * 0.1, scale * 1.35, scale * 0.42, 0, 0, 7);
    ctx.fill();
    ctx.restore();

    /* Alle sichtbaren Flächen sammeln */
    const quads = [];
    for (const part of PARTS) {
      for (const face of Object.keys(FACES)) {
        const [a, b, c] = FACES[face](part.hw, part.hh, part.hd);
        const off = part.c;
        const P00 = project([a[0] + off[0], a[1] + off[1], a[2] + off[2]]);
        const P10 = project([b[0] + off[0], b[1] + off[1], b[2] + off[2]]);
        const P01 = project([c[0] + off[0], c[1] + off[1], c[2] + off[2]]);
        const ux = P10[0] - P00[0], uy = P10[1] - P00[1];
        const vx = P01[0] - P00[0], vy = P01[1] - P00[1];
        if (ux * vy - uy * vx <= 0) continue;                      // Rückseite
        const depth = (P00[2] + P10[2] + P01[2]) / 3;
        quads.push({ part, face, P00, ux, uy, vx, vy, depth });
      }
    }
    quads.sort((p, q) => p.depth - q.depth);

    for (const q of quads) drawQuad(ctx, q, tex, body);

    /* Klassisches T-Shirt: Decal liegt vorne auf dem Torso */
    if (opt.decal && opt.decal.canvas) {
      const front = quads.find(q => q.part.id === 'torso' && q.face === 'FRONT');
      if (front) drawDecal(ctx, front, opt.decal.canvas);
    }

    /* Gesicht zuletzt, damit es nie verdeckt wirkt */
    const faceQuad = quads.find(q => q.part.id === 'head' && q.face === 'FRONT');
    if (faceQuad) drawSmiley(ctx, faceQuad);
    ctx.setTransform(1, 0, 0, 1, 0, 0);
  }

  function texFor(part, face, tex) {
    const which = part.src === 'torso' ? null : part.wear;
    const order = part.src === 'torso' ? ['pants', 'shirt'] : [which];
    const out = [];
    for (const key of order) {
      const t = tex[key];
      if (!t || !t.canvas || !t.template) continue;
      const id = part.src === 'torso' ? TORSO_IDS[face] : LIMB_IDS(part.src)[face];
      const r = t.template.faces.find(f => f.id === id);
      if (r) out.push({ canvas: t.canvas, r });
    }
    return out;
  }

  function drawQuad(ctx, q, tex, body) {
    const { P00, ux, uy, vx, vy, part, face } = q;
    const layers = part.src ? texFor(part, face, tex) : [];
    /* 1 Textur-Pixel Überstand verhindert Fugen zwischen den Flächen */
    const w = layers.length ? layers[0].r.w : 1;
    const h = layers.length ? layers[0].r.h : 1;
    const gx = 0.004, gy = 0.004;
    const ox = P00[0] - ux * gx - vx * gy;
    const oy = P00[1] - uy * gx - vy * gy;
    const sx = 1 + gx * 2, sy = 1 + gy * 2;

    ctx.setTransform(ux * sx / w, uy * sx / w, vx * sy / h, vy * sy / h, ox, oy);
    ctx.fillStyle = part.id === 'head' ? HEAD : body;
    ctx.fillRect(0, 0, w, h);
    for (const l of layers) {
      ctx.drawImage(l.canvas, l.r.x, l.r.y, l.r.w, l.r.h, 0, 0, w, h);
    }
    const s = shade(face);
    if (s < 1) {
      ctx.fillStyle = `rgba(0,0,0,${(1 - s).toFixed(3)})`;
      ctx.fillRect(0, 0, w, h);
    }
    ctx.setTransform(1, 0, 0, 1, 0, 0);
  }

  /* Das Decal bedeckt knapp 3/4 der Torso-Vorderseite, wie in Roblox. */
  function drawDecal(ctx, q, img) {
    const { P00, ux, uy, vx, vy } = q;
    const inset = 0.12, span = 1 - inset * 2;
    const ox = P00[0] + (ux + vx) * inset;
    const oy = P00[1] + (uy + vy) * inset;
    ctx.setTransform(ux * span / img.width, uy * span / img.width,
                     vx * span / img.height, vy * span / img.height, ox, oy);
    ctx.drawImage(img, 0, 0);
    ctx.setTransform(1, 0, 0, 1, 0, 0);
  }

  function drawSmiley(ctx, q) {
    const { P00, ux, uy, vx, vy } = q;
    ctx.setTransform(ux, uy, vx, vy, P00[0], P00[1]);  // lokale Koordinaten 0..1
    ctx.fillStyle = '#2b2118';
    ctx.fillRect(0.26, 0.38, 0.09, 0.14);
    ctx.fillRect(0.65, 0.38, 0.09, 0.14);
    ctx.beginPath();
    ctx.moveTo(0.28, 0.64); ctx.lineTo(0.72, 0.64);
    ctx.lineTo(0.63, 0.75); ctx.lineTo(0.37, 0.75);
    ctx.closePath();
    ctx.fill();
    ctx.setTransform(1, 0, 0, 1, 0, 0);
  }

  return { render, BODY };
})();
