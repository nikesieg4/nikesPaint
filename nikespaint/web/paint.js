/* nikesPaint – Mal-Engine: Dokument, Ebenen, Werkzeuge, Historie.
   Alles arbeitet pixelgenau auf RGBA-Puffern, damit nichts weichgezeichnet wird. */
'use strict';

const Paint = (() => {

  /* ───────────────────────── Farbhilfen ───────────────────────── */
  function hexToRGBA(hex) {
    let h = String(hex || '').trim().replace(/^#/, '');
    if (h.length === 3) h = h.split('').map(c => c + c).join('');
    if (h.length === 6) h += 'ff';
    if (h.length !== 8 || /[^0-9a-f]/i.test(h)) return [0, 0, 0, 255];
    return [parseInt(h.slice(0, 2), 16), parseInt(h.slice(2, 4), 16),
            parseInt(h.slice(4, 6), 16), parseInt(h.slice(6, 8), 16)];
  }
  const b2 = n => n.toString(16).padStart(2, '0');
  function rgbaToHex(r, g, b, a) {
    return '#' + b2(r) + b2(g) + b2(b) + (a === 255 ? '' : b2(a));
  }

  function makeCanvas(w, h) {
    const c = document.createElement('canvas');
    c.width = w; c.height = h;
    const ctx = c.getContext('2d', { willReadFrequently: true });
    ctx.imageSmoothingEnabled = false;
    return c;
  }

  /* ───────────────────────── Ebene ───────────────────────── */
  class Layer {
    constructor(w, h, name) {
      this.name = name || 'Ebene';
      this.visible = true;
      this.opacity = 1;
      this.canvas = makeCanvas(w, h);
      this.ctx = this.canvas.getContext('2d', { willReadFrequently: true });
    }
    get data() { return this.ctx.getImageData(0, 0, this.canvas.width, this.canvas.height); }
    set data(d) { this.ctx.putImageData(d, 0, 0); }
    clear() { this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height); }
    toDataURL() { return this.canvas.toDataURL('image/png'); }
  }

  /* ───────────────────────── Dokument ───────────────────────── */
  class Doc {
    constructor(name, type, template) {
      this.name = name;
      this.type = type;
      this.template = template;
      this.width = template.width;
      this.height = template.height;
      this.layers = [];
      this.activeIndex = 0;
      this.dirty = false;
      this.history = [];
      this.future = [];
      this.maxHistory = 32;
      this.flat = makeCanvas(this.width, this.height);
      this.flatCtx = this.flat.getContext('2d');
      this.flatCtx.imageSmoothingEnabled = false;
      this.mirrorMap = buildMirrorMap(template);
    }

    static blank(name, type, template) {
      const d = new Doc(name, type, template);
      d.layers.push(new Layer(d.width, d.height, 'Ebene 1'));
      return d;
    }

    get active() { return this.layers[this.activeIndex]; }

    addLayer(name, afterActive = true) {
      const l = new Layer(this.width, this.height, name || `Ebene ${this.layers.length + 1}`);
      const at = afterActive ? this.activeIndex + 1 : this.layers.length;
      this.layers.splice(at, 0, l);
      this.activeIndex = at;
      this.dirty = true;
      return l;
    }
    removeLayer(i) {
      if (this.layers.length <= 1) return false;
      this.layers.splice(i, 1);
      this.activeIndex = Math.max(0, Math.min(this.activeIndex, this.layers.length - 1));
      this.dirty = true;
      return true;
    }
    moveLayer(i, dir) {
      const j = i + dir;
      if (j < 0 || j >= this.layers.length) return false;
      [this.layers[i], this.layers[j]] = [this.layers[j], this.layers[i]];
      this.activeIndex = j;
      this.dirty = true;
      return true;
    }

    /* Flaches Bild für Anzeige, Vorschau und Export */
    composite() {
      const c = this.flatCtx;
      c.clearRect(0, 0, this.width, this.height);
      for (const l of this.layers) {
        if (!l.visible || l.opacity <= 0) continue;
        c.globalAlpha = l.opacity;
        c.drawImage(l.canvas, 0, 0);
      }
      c.globalAlpha = 1;
      return this.flat;
    }

    /* ── UV-Flächen ── */
    regionAt(x, y) {
      for (const f of this.template.faces) {
        if (x >= f.x && y >= f.y && x < f.x + f.w && y < f.y + f.h) return f;
      }
      return null;
    }
    regionById(id) { return this.template.faces.find(f => f.id === id) || null; }

    /* ── Historie ── */
    pushHistory(entry) {
      this.history.push(entry);
      if (this.history.length > this.maxHistory) this.history.shift();
      this.future.length = 0;
      this.dirty = true;
    }
    snapshotAll() {
      return {
        activeIndex: this.activeIndex,
        layers: this.layers.map(l => ({
          name: l.name, visible: l.visible, opacity: l.opacity,
          data: l.ctx.getImageData(0, 0, this.width, this.height)
        }))
      };
    }
    restoreAll(snap) {
      this.layers = snap.layers.map(s => {
        const l = new Layer(this.width, this.height, s.name);
        l.visible = s.visible; l.opacity = s.opacity;
        l.ctx.putImageData(s.data, 0, 0);
        return l;
      });
      this.activeIndex = Math.min(snap.activeIndex, this.layers.length - 1);
    }
    undo() {
      const e = this.history.pop();
      if (!e) return false;
      this.future.push(this._apply(e, 'before'));
      this.dirty = true;
      return true;
    }
    redo() {
      const e = this.future.pop();
      if (!e) return false;
      this.history.push(this._apply(e, 'after'));
      this.dirty = true;
      return true;
    }
    _apply(entry, which) {
      if (entry.kind === 'layer') {
        const l = this.layers[entry.index];
        if (l) l.ctx.putImageData(which === 'before' ? entry.before : entry.after, 0, 0);
        this.activeIndex = Math.min(entry.index, this.layers.length - 1);
      } else {
        this.restoreAll(which === 'before' ? entry.before : entry.after);
      }
      return entry;
    }
    get canUndo() { return this.history.length > 0; }
    get canRedo() { return this.future.length > 0; }
  }

  /* Spiegel-Zuordnung: welche Fläche entspricht welcher auf der anderen Seite? */
  function buildMirrorMap(template) {
    const map = {};
    const pair = (a, b) => { map[a] = b; map[b] = a; };
    const has = id => template.faces.some(f => f.id === id);
    ['torso_front', 'torso_back', 'torso_up', 'torso_down'].forEach(id => { if (has(id)) map[id] = id; });
    if (has('torso_l') && has('torso_r')) pair('torso_l', 'torso_r');
    if (has('right_f')) {
      pair('right_f', 'left_f');
      pair('right_b', 'left_b');
      pair('right_l', 'left_r');
      pair('right_r', 'left_l');
      pair('right_u', 'left_u');
      pair('right_d', 'left_d');
    }
    if (has('decal_front')) map['decal_front'] = 'decal_front';
    return map;
  }

  /* ───────────────────── Pixel-Operationen ───────────────────── */
  class Brush {
    /* Arbeitet auf einem ImageData-Puffer; clip = UV-Fläche oder null. */
    constructor(doc, imgData, opts) {
      this.doc = doc;
      this.d = imgData.data;
      this.w = imgData.width;
      this.h = imgData.height;
      this.color = opts.color;              // [r,g,b,a]
      this.alpha = opts.alpha ?? 1;         // 0..1
      this.size = Math.max(1, opts.size | 0);
      this.erase = !!opts.erase;
      this.clip = opts.clip || null;        // {x,y,w,h}
      this.mirror = !!opts.mirror;
      /* Beim Spiegeln gilt für die Gegenseite die gespiegelte Fläche als Clip,
         sonst würde der Clip der Ausgangsfläche jeden Spiegelpunkt verwerfen. */
      this.clipMirror = null;
      if (this.mirror && this.clip) {
        const src = doc.regionAt(this.clip.x, this.clip.y);
        const tgt = src && doc.regionById(doc.mirrorMap[src.id]);
        if (tgt) this.clipMirror = { x: tgt.x, y: tgt.y, w: tgt.w, h: tgt.h };
      }
    }

    inClip(x, y, clip = this.clip) {
      if (x < 0 || y < 0 || x >= this.w || y >= this.h) return false;
      const c = clip;
      return !c || (x >= c.x && y >= c.y && x < c.x + c.w && y < c.y + c.h);
    }

    /* Ein einzelnes Pixel mit Alpha-Blending setzen */
    px(x, y, clip = this.clip) {
      if (!this.inClip(x, y, clip)) return;
      const i = (y * this.w + x) * 4, d = this.d;
      if (this.erase) {
        const keep = 1 - this.alpha;
        d[i + 3] = Math.round(d[i + 3] * keep);
        return;
      }
      const [r, g, b, ca] = this.color;
      const sa = (ca / 255) * this.alpha;
      if (sa >= 1) { d[i] = r; d[i + 1] = g; d[i + 2] = b; d[i + 3] = 255; return; }
      if (sa <= 0) return;
      const da = d[i + 3] / 255;
      const oa = sa + da * (1 - sa);
      if (oa <= 0) { d[i + 3] = 0; return; }
      d[i]     = Math.round((r * sa + d[i]     * da * (1 - sa)) / oa);
      d[i + 1] = Math.round((g * sa + d[i + 1] * da * (1 - sa)) / oa);
      d[i + 2] = Math.round((b * sa + d[i + 2] * da * (1 - sa)) / oa);
      d[i + 3] = Math.round(oa * 255);
    }

    /* Pixel inkl. Spiegelung auf die Gegenseite */
    dot(x, y) {
      this.px(x, y);
      if (!this.mirror) return;
      const m = this.mirrorOf(x, y);
      if (m) this.px(m[0], m[1], this.clipMirror);
    }

    mirrorOf(x, y) {
      const f = this.doc.regionAt(x, y);
      if (!f) return null;
      const tid = this.doc.mirrorMap[f.id];
      if (!tid) return null;
      const t = this.doc.regionById(tid);
      if (!t) return null;
      return [t.x + (t.w - 1 - (x - f.x)), t.y + (y - f.y)];
    }

    /* Pinselabdruck (quadratisch, auf Pixelraster zentriert) */
    stamp(cx, cy) {
      const s = this.size;
      if (s === 1) { this.dot(cx, cy); return; }
      const o = Math.floor((s - 1) / 2);
      for (let y = 0; y < s; y++) for (let x = 0; x < s; x++) this.dot(cx - o + x, cy - o + y);
    }

    line(x0, y0, x1, y1) {
      x0 |= 0; y0 |= 0; x1 |= 0; y1 |= 0;
      const dx = Math.abs(x1 - x0), sx = x0 < x1 ? 1 : -1;
      const dy = -Math.abs(y1 - y0), sy = y0 < y1 ? 1 : -1;
      let err = dx + dy;
      for (;;) {
        this.stamp(x0, y0);
        if (x0 === x1 && y0 === y1) break;
        const e2 = 2 * err;
        if (e2 >= dy) { err += dy; x0 += sx; }
        if (e2 <= dx) { err += dx; y0 += sy; }
      }
    }

    rect(x0, y0, x1, y1, filled) {
      const ax = Math.min(x0, x1), bx = Math.max(x0, x1);
      const ay = Math.min(y0, y1), by = Math.max(y0, y1);
      if (filled) {
        for (let y = ay; y <= by; y++) for (let x = ax; x <= bx; x++) this.dot(x, y);
      } else {
        this.line(ax, ay, bx, ay); this.line(ax, by, bx, by);
        this.line(ax, ay, ax, by); this.line(bx, ay, bx, by);
      }
    }

    ellipse(x0, y0, x1, y1, filled) {
      const ax = Math.min(x0, x1), bx = Math.max(x0, x1);
      const ay = Math.min(y0, y1), by = Math.max(y0, y1);
      const rx = (bx - ax) / 2, ry = (by - ay) / 2;
      const cx = ax + rx, cy = ay + ry;
      if (rx < .5 || ry < .5) { this.line(ax, ay, bx, by); return; }
      const inside = (x, y) => {
        const u = (x - cx) / (rx + .0001), v = (y - cy) / (ry + .0001);
        return u * u + v * v <= 1.0;
      };
      for (let y = ay; y <= by; y++) {
        for (let x = ax; x <= bx; x++) {
          if (!inside(x, y)) continue;
          if (filled) { this.dot(x, y); continue; }
          if (!inside(x - 1, y) || !inside(x + 1, y) || !inside(x, y - 1) || !inside(x, y + 1)) {
            this.stamp(x, y);
          }
        }
      }
    }

    /* Scanline-Flood-Fill innerhalb des Clips */
    fill(sx, sy, tolerance = 0) {
      if (!this.inClip(sx, sy)) return;
      const { d, w } = this;
      const at = (x, y) => (y * w + x) * 4;
      const t = at(sx, sy);
      const tgt = [d[t], d[t + 1], d[t + 2], d[t + 3]];
      const same = i => Math.abs(d[i] - tgt[0]) <= tolerance &&
                        Math.abs(d[i + 1] - tgt[1]) <= tolerance &&
                        Math.abs(d[i + 2] - tgt[2]) <= tolerance &&
                        Math.abs(d[i + 3] - tgt[3]) <= tolerance;
      const c = this.clip || { x: 0, y: 0, w: this.w, h: this.h };
      const x0 = c.x, x1 = c.x + c.w - 1, y0 = c.y, y1 = c.y + c.h - 1;
      const seen = new Uint8Array(this.w * this.h);
      const stack = [[sx, sy]];
      const touched = [];
      while (stack.length) {
        let [x, y] = stack.pop();
        if (y < y0 || y > y1) continue;
        while (x >= x0 && !seen[y * w + x] && same(at(x, y))) x--;
        x++;
        let up = false, dn = false;
        while (x <= x1 && !seen[y * w + x] && same(at(x, y))) {
          seen[y * w + x] = 1;
          touched.push(x, y);
          if (y > y0) {
            const o = !seen[(y - 1) * w + x] && same(at(x, y - 1));
            if (o && !up) { stack.push([x, y - 1]); up = true; } else if (!o) up = false;
          }
          if (y < y1) {
            const o = !seen[(y + 1) * w + x] && same(at(x, y + 1));
            if (o && !dn) { stack.push([x, y + 1]); dn = true; } else if (!o) dn = false;
          }
          x++;
        }
      }
      const sizeBefore = this.size;
      this.size = 1;
      for (let i = 0; i < touched.length; i += 2) this.dot(touched[i], touched[i + 1]);
      this.size = sizeBefore;
    }
  }

  /* Farbe an einer Stelle des zusammengesetzten Bildes lesen */
  function pickColor(doc, x, y) {
    const d = doc.composite().getContext('2d').getImageData(x, y, 1, 1).data;
    return rgbaToHex(d[0], d[1], d[2], d[3]);
  }

  /* ───────────── Aufnäher (indizierte Pixeldaten) ───────────── */
  const LOGOS = {};
  const LOGO_CACHE = {};

  function setLogos(obj) {
    Object.assign(LOGOS, obj || {});
    for (const k of Object.keys(LOGO_CACHE)) delete LOGO_CACHE[k];
  }

  function logoCanvas(name) {
    if (LOGO_CACHE[name]) return LOGO_CACHE[name];
    const d = LOGOS[name];
    if (!d) return null;
    const c = makeCanvas(d.w, d.h);
    const ctx = c.getContext('2d');
    const img = ctx.createImageData(d.w, d.h);
    const pal = d.palette.map(hexToRGBA);
    for (let y = 0; y < d.h; y++) {
      const row = d.rows[y] || '';
      for (let x = 0; x < d.w; x++) {
        const [r, g, b, a] = pal[parseInt(row[x] || '0', 36)] || [0, 0, 0, 0];
        const o = (y * d.w + x) * 4;
        img.data[o] = r; img.data[o + 1] = g; img.data[o + 2] = b; img.data[o + 3] = a;
      }
    }
    ctx.putImageData(img, 0, 0);
    LOGO_CACHE[name] = c;
    return c;
  }

  /* ───────────── Vorlagen-Operationen (fertige Designs) ───────────── */
  function applyPreset(doc, preset, layer) {
    const ctx = (layer || doc.active).ctx;
    const targets = op => {
      const list = Array.isArray(op.target) ? op.target : [op.target];
      const out = [];
      for (const key of list) {
        if (key === 'all') out.push(...doc.template.faces);
        else {
          const f = doc.regionById(key);
          if (f) out.push(f);
          else out.push(...doc.template.faces.filter(x => x.group === key));
        }
      }
      return out;
    };
    const css = hex => {
      const [r, g, b, a] = hexToRGBA(hex);
      return `rgba(${r},${g},${b},${(a / 255).toFixed(4)})`;
    };

    for (const op of preset.ops) {
      for (const f of targets(op)) {
        ctx.save();
        ctx.beginPath();
        ctx.rect(f.x, f.y, f.w, f.h);
        ctx.clip();
        ctx.translate(f.x, f.y);          // lokale Koordinaten je Fläche
        ctx.lineJoin = 'miter';
        ctx.imageSmoothingEnabled = false;
        drawOp(ctx, op, f, css);
        ctx.restore();
      }
    }
  }

  function drawOp(ctx, op, f, css) {
    const col = op.color !== undefined ? css(op.color) : null;
    const clear = op.color !== undefined && hexToRGBA(op.color)[3] === 0;
    ctx.fillStyle = col || '#000';
    ctx.strokeStyle = col || '#000';

    switch (op.t) {
      case 'fill':
        if (clear) ctx.clearRect(0, 0, f.w, f.h);
        else ctx.fillRect(0, 0, f.w, f.h);
        break;

      case 'rect':
        if (clear) ctx.clearRect(op.x, op.y, op.w, op.h);
        else ctx.fillRect(op.x, op.y, op.w, op.h);
        break;

      case 'ellipse':
        ctx.beginPath();
        ctx.ellipse(op.x + op.w / 2, op.y + op.h / 2, op.w / 2, op.h / 2, 0, 0, 7);
        ctx.fill();
        break;

      case 'ring':
        ctx.beginPath();
        ctx.lineWidth = op.lw || 2;
        ctx.ellipse(op.x + op.w / 2, op.y + op.h / 2,
                    Math.max(0.5, op.w / 2 - ctx.lineWidth / 2),
                    Math.max(0.5, op.h / 2 - ctx.lineWidth / 2), 0, 0, 7);
        ctx.stroke();
        break;

      case 'poly': {
        const pts = op.pts || [];
        if (pts.length < 3) break;
        ctx.beginPath();
        ctx.moveTo(pts[0][0], pts[0][1]);
        for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1]);
        ctx.closePath();
        ctx.fill();
        break;
      }

      case 'line': {
        const pts = op.pts || [];
        if (pts.length < 2) break;
        ctx.beginPath();
        ctx.lineWidth = op.lw || 2;
        ctx.lineCap = op.cap || 'butt';
        if (op.dash) ctx.setLineDash(op.dash);
        ctx.moveTo(pts[0][0], pts[0][1]);
        for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1]);
        ctx.stroke();
        ctx.setLineDash([]);
        break;
      }

      case 'stitch': {                      // gestrichelte Naht
        ctx.beginPath();
        ctx.lineWidth = op.lw || 1;
        ctx.setLineDash([op.on || 3, op.off || 3]);
        ctx.moveTo(op.x, op.y);
        if (op.dir === 'v') ctx.lineTo(op.x, op.y + op.len);
        else ctx.lineTo(op.x + op.len, op.y);
        ctx.stroke();
        ctx.setLineDash([]);
        break;
      }

      case 'bars':                          // waagerechte Streifenreihe
        for (let i = 0; i < op.count; i++) {
          ctx.fillRect(op.x || 0, op.y + i * (op.h + op.gap), op.w || f.w, op.h);
        }
        break;

      case 'vbars':                         // senkrechte Streifenreihe (Rippen, Zähne)
        for (let i = 0; i < op.count; i++) {
          ctx.fillRect(op.x + i * (op.w + op.gap), op.y || 0, op.w, op.h || f.h);
        }
        break;

      case 'ao': {                          // Kantenabdunklung, nutzt die Flächengröße
        const d = op.d || 12, c = op.color || '#00000030', t = '#00000000';
        const strip = (x, y, w, h, fx, fy, tx, ty, rev) => {
          const g = ctx.createLinearGradient(fx, fy, tx, ty);
          g.addColorStop(0, css(rev ? t : c));
          g.addColorStop(1, css(rev ? c : t));
          ctx.fillStyle = g;
          ctx.fillRect(x, y, w, h);
        };
        strip(0, 0, d, f.h, 0, 0, d, 0, false);
        strip(f.w - d, 0, d, f.h, f.w - d, 0, f.w, 0, true);
        strip(0, 0, f.w, d, 0, 0, 0, d, false);
        strip(0, f.h - d, f.w, d, 0, f.h - d, 0, f.h, true);
        break;
      }

      case 'pix': {                         // Aufnäher, hart skaliert
        const c = logoCanvas(op.logo);
        if (!c) break;
        const sc = op.scale || 1;
        ctx.imageSmoothingEnabled = false;
        ctx.globalAlpha = op.alpha ?? 1;
        ctx.drawImage(c, 0, 0, c.width, c.height,
                      op.x, op.y, c.width * sc, c.height * sc);
        ctx.globalAlpha = 1;
        break;
      }

      case 'grad': {                        // linearer Verlauf, auch für Schattierung
        const g = ctx.createLinearGradient(op.from[0], op.from[1], op.to[0], op.to[1]);
        for (const [pos, c] of op.stops) g.addColorStop(pos, css(c));
        ctx.fillStyle = g;
        ctx.fillRect(op.x ?? 0, op.y ?? 0, op.w ?? f.w, op.h ?? f.h);
        break;
      }

      default:
        break;
    }
  }

  return { Doc, Layer, Brush, setLogos, hexToRGBA, rgbaToHex, makeCanvas, pickColor, applyPreset,
           buildMirrorMap };
})();
