/* nikesPaint – Oberfläche: Dateiverwaltung, Werkzeuge, Sticker, Vorschau. */
'use strict';

const $  = s => document.querySelector(s);
const $$ = s => [...document.querySelectorAll(s)];
const TOKEN = new URLSearchParams(location.search).get('token') || '';

const ZOOMS = [0.25, 0.5, 0.75, 1, 1.5, 2, 3, 4, 6, 8, 12, 16, 24, 32];

const S = {
  cfg: null, doc: null, skins: [], stickers: [],
  tool: 'pencil', prevTool: 'pencil', color: '#e94b3c', lastColor: '#00a2ff',
  alpha: 1, size: 1, fillShape: false,
  zoom: 1, mirror: false, clip: true, grid: true, uv: true, labels: true, guides: false,
  activeRegion: null, recent: [],
  stroke: null, sticker: null, spin: false, yaw: -0.6, partner: null, partnerImg: null,
  dirty: false, busy: false,
};

/* ───────────────────────────── API ───────────────────────────── */
async function api(path, opt = {}) {
  const r = await fetch('/api/' + path, {
    ...opt,
    headers: { 'Content-Type': 'application/json', 'X-NP-Token': TOKEN, ...(opt.headers || {}) },
  });
  let j;
  try { j = await r.json(); } catch { throw new Error(`Server antwortet nicht (HTTP ${r.status})`); }
  if (!r.ok || j.ok === false) throw new Error(j.error || `HTTP ${r.status}`);
  return j;
}

/* ───────────────────────── Meldungen ───────────────────────── */
let toastTimer;
function toast(msg, bad = false) {
  const t = $('#toast');
  t.textContent = msg;
  t.classList.toggle('bad', bad);
  t.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => t.classList.remove('show'), bad ? 5200 : 2400);
}
function status(msg, cls = '') {
  const el = $('#status');
  el.textContent = msg;
  el.className = 'status ' + cls;
}
function markDirty(v = true) {
  S.dirty = v;
  status(v ? '● ungespeichert' : 'gespeichert', v ? 'dirty' : 'good');
}

/* ───────────────────────── Dialoge ───────────────────────── */
function dialog(title, bodyHTML, { ok = 'OK', focus = null } = {}) {
  return new Promise(resolve => {
    const dlg = $('#dlg');
    $('#dlgTitle').textContent = title;
    $('#dlgBody').innerHTML = bodyHTML;
    $('#dlgOk').textContent = ok;
    const onClose = () => {
      dlg.removeEventListener('close', onClose);
      if (dlg.returnValue !== 'ok') return resolve(null);
      const out = {};
      $$('#dlgBody [name]').forEach(el => {
        out[el.name] = el.type === 'checkbox' ? el.checked : el.value;
      });
      resolve(out);
    };
    dlg.addEventListener('close', onClose);
    dlg.showModal();
    const f = focus ? $('#dlgBody [name="' + focus + '"]') : $('#dlgBody input,#dlgBody select');
    if (f) { f.focus(); if (f.select) f.select(); }
  });
}
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

/* ───────────────────────── Start ───────────────────────── */
async function boot() {
  try {
    S.cfg = await api('config');
  } catch (e) {
    status('keine Verbindung', 'bad');
    return toast('Server nicht erreichbar: ' + e.message, true);
  }
  $('#verTag').textContent = 'v' + S.cfg.version;
  Paint.setLogos(S.cfg.logos);
  buildPalette();
  bindUI();
  await refreshSkins();
  await refreshStickers();
  const last = localStorage.getItem('np.lastSkin');
  if (last && S.skins.some(s => s.name === last)) await openSkin(last);
  else if (S.skins.length) await openSkin(S.skins[0].name);
  else await newSkinDialog(true);
  loop();
}

/* ───────────────────────── Farbpalette ───────────────────────── */
function buildPalette() {
  const box = $('#palette');
  box.innerHTML = '';
  for (const c of S.cfg.palette) {
    const b = document.createElement('button');
    b.className = 'sw';
    b.title = `${c.name} ${c.hex}`;
    b.innerHTML = `<i style="background:${c.hex === '#00000000' ? 'transparent' : c.hex}"></i>`;
    b.onclick = () => setColor(c.hex);
    box.appendChild(b);
  }
}
function setColor(hex) {
  if (hex !== S.color) S.lastColor = S.color;
  S.color = hex;
  $('#colorHex').value = hex;
  if (/^#[0-9a-f]{6}$/i.test(hex)) $('#colorMain').value = hex;
  S.recent = [hex, ...S.recent.filter(c => c !== hex)].slice(0, 8);
  const box = $('#recent');
  box.innerHTML = '';
  for (const c of S.recent) {
    const b = document.createElement('button');
    b.className = 'sw' + (c === S.color ? ' on' : '');
    b.innerHTML = `<i style="background:${c === '#00000000' ? 'transparent' : c}"></i>`;
    b.title = c;
    b.onclick = () => setColor(c);
    box.appendChild(b);
  }
}

/* ───────────────────────── Skin-Verwaltung ───────────────────────── */
async function refreshSkins() {
  S.skins = (await api('skins')).skins;
  const sel = $('#skinSelect');
  sel.innerHTML = '';
  for (const s of S.skins) {
    const o = document.createElement('option');
    o.value = s.name;
    o.textContent = `${s.name}  ·  ${s.type}`;
    sel.appendChild(o);
  }
  if (S.doc) sel.value = S.doc.name;
  fillPartnerList();
}

function fillPartnerList() {
  const sel = $('#partnerSkin');
  const want = S.doc && S.doc.type === 'pants' ? 'shirt' : 'pants';
  const keep = sel.value;
  sel.innerHTML = '<option value="">— kein Gegenstück —</option>';
  for (const s of S.skins) {
    if (s.type !== want || (S.doc && s.name === S.doc.name)) continue;
    const o = document.createElement('option');
    o.value = s.name;
    o.textContent = s.name;
    sel.appendChild(o);
  }
  sel.value = [...sel.options].some(o => o.value === keep) ? keep : '';
  if (sel.value !== keep) { S.partner = null; S.partnerImg = null; }
}

function loadImage(src) {
  return new Promise((res, rej) => {
    const i = new Image();
    i.onload = () => res(i);
    i.onerror = () => rej(new Error('Bild konnte nicht geladen werden'));
    i.src = src;
  });
}

async function openSkin(name) {
  if (S.dirty && !confirm('Ungespeicherte Änderungen verwerfen?')) {
    $('#skinSelect').value = S.doc ? S.doc.name : '';
    return;
  }
  const { skin } = await api('skins/' + encodeURIComponent(name));
  const tpl = S.cfg.templates[skin.type] || S.cfg.templates.shirt;
  const doc = new Paint.Doc(skin.name, skin.type, tpl);
  for (const l of (skin.layers || [])) {
    const layer = new Paint.Layer(doc.width, doc.height, l.name || 'Ebene');
    layer.visible = l.visible !== false;
    layer.opacity = typeof l.opacity === 'number' ? l.opacity : 1;
    if (l.data) {
      try { layer.ctx.drawImage(await loadImage(l.data), 0, 0); }
      catch { toast('Eine Ebene konnte nicht geladen werden', true); }
    }
    doc.layers.push(layer);
  }
  if (!doc.layers.length) doc.layers.push(new Paint.Layer(doc.width, doc.height, 'Ebene 1'));
  doc.activeIndex = Math.min(skin.activeLayer || 0, doc.layers.length - 1);
  S.doc = doc;
  S.activeRegion = null;
  cancelSticker();
  localStorage.setItem('np.lastSkin', skin.name);
  $('#skinSelect').value = skin.name;
  $('#docInfo').textContent = `${tpl.label} · ${doc.width}×${doc.height}`;
  setupCanvas();
  buildPresets();
  buildRegions();
  renderLayers();
  fillPartnerList();
  zoomFit();
  markDirty(false);
  if (skin.source && skin.source.robloxAssetId) {
    toast(`Aus Roblox-Asset ${skin.source.robloxAssetId} geladen`);
  }
}

async function saveSkin(quiet = false) {
  if (!S.doc || S.busy) return;
  S.busy = true;
  status('speichert …');
  try {
    const d = S.doc;
    const skin = {
      name: d.name, type: d.type, width: d.width, height: d.height,
      activeLayer: d.activeIndex,
      layers: d.layers.map(l => ({
        name: l.name, visible: l.visible, opacity: l.opacity, data: l.toDataURL(),
      })),
    };
    const flat = d.composite().toDataURL('image/png');
    await api('skins/' + encodeURIComponent(d.name), {
      method: 'PUT', body: JSON.stringify({ skin, flat }),
    });
    markDirty(false);
    if (!quiet) toast('Gespeichert – jetzt auch per Konsole exportierbar');
    await refreshSkins();
  } catch (e) {
    status('Fehler', 'bad');
    toast('Speichern fehlgeschlagen: ' + e.message, true);
  } finally { S.busy = false; }
}

async function newSkinDialog(first = false) {
  const opts = Object.values(S.cfg.templates)
    .map(t => `<option value="${t.id}">${esc(t.label)} – ${t.width}×${t.height}</option>`).join('');
  const r = await dialog(first ? 'Ersten Skin anlegen' : 'Neuer Skin', `
    <label>Name<input name="name" value="mein-skin" maxlength="64"></label>
    <label>Typ<select name="type">${opts}</select></label>
    <p>Die Maße setzt Roblox fest – nikesPaint hält sie automatisch ein.</p>`, { ok: 'Anlegen' });
  if (!r) { if (first) status('kein Skin geöffnet'); return; }
  try {
    await api('skins', { method: 'POST', body: JSON.stringify({ name: r.name, type: r.type }) });
    await refreshSkins();
    await openSkin(r.name.trim());
    toast('Skin angelegt');
  } catch (e) { toast(e.message, true); }
}

/* ───────────────────────── Roblox-Import ───────────────────────── */
async function robloxDialog() {
  const r = await dialog('Classic-Kleidung von Roblox laden', `
    <label>Asset-ID oder Katalog-Link
      <input name="asset" placeholder="z. B. 607785314 oder roblox.com/catalog/…">
    </label>
    <label>Als Skin speichern unter (leer = Name des Assets)
      <input name="name" placeholder="">
    </label>
    <label>Typ
      <select name="type">
        <option value="">automatisch erkennen</option>
        <option value="shirt">Shirt</option>
        <option value="pants">Hose</option>
        <option value="tshirt">T-Shirt</option>
      </select>
    </label>
    <label class="row check" style="color:var(--fg)">
      <input type="checkbox" name="sticker"> zusätzlich als Sticker ablegen
    </label>
    <p>Lädt die Original-Textur als bearbeitbare Ebene. Fremde Designs sind
       urheberrechtlich geschützt – nur mit Erlaubnis weiterverwenden.</p>`,
    { ok: 'Laden', focus: 'asset' });
  if (!r || !r.asset.trim()) return;
  status('lädt von Roblox …');
  try {
    const body = { asset: r.asset.trim(), type: r.type || null };
    const probe = await api('roblox', { method: 'POST', body: JSON.stringify(body) });
    const name = (r.name || '').trim() || probe.assetName || ('roblox-' + probe.sourceId);
    const res = await api('roblox', {
      method: 'POST',
      body: JSON.stringify({ ...body, saveAs: name, force: true,
                             asSticker: r.sticker ? name : null }),
    });
    await refreshSkins();
    await refreshStickers();
    await openSkin(res.skin);
    toast(`„${probe.assetName}“ geladen (${res.type}, ${res.width}×${res.height})`);
  } catch (e) {
    status('Fehler', 'bad');
    toast(e.message, true);
  }
}

/* ───────────────────────── Canvas-Aufbau ───────────────────────── */
function setupCanvas() {
  const d = S.doc;
  for (const id of ['#cFlat', '#cSticker']) {
    const c = $(id);
    c.width = d.width; c.height = d.height;
    c.getContext('2d').imageSmoothingEnabled = false;
  }
  applyZoom();
}

function applyZoom() {
  const d = S.doc; if (!d) return;
  const z = S.zoom;
  const st = $('#stack');
  st.style.width = (d.width * z) + 'px';
  st.style.height = (d.height * z) + 'px';
  $('#zoomLabel').textContent = Math.round(z * 100) + '%';
  const g = $('#gridOverlay');
  g.style.display = (S.grid && z >= 4) ? '' : 'none';
  g.style.backgroundImage =
    'linear-gradient(to right,#ffffff22 1px,transparent 1px),' +
    'linear-gradient(to bottom,#ffffff22 1px,transparent 1px)';
  g.style.backgroundSize = `${z}px ${z}px`;
  drawOverlay();
}

function zoomTo(z) {
  S.zoom = Math.max(0.1, Math.min(48, z));
  applyZoom();
}
function zoomStep(dir) {
  const i = ZOOMS.findIndex(z => z > S.zoom + 1e-6);
  const cur = dir > 0 ? (i === -1 ? ZOOMS.length - 1 : i)
                      : (i <= 0 ? 0 : i - 2 < 0 ? 0 : i - 2);
  zoomTo(ZOOMS[Math.max(0, Math.min(ZOOMS.length - 1, cur))]);
}
function zoomFit() {
  const w = $('#wrap');
  const pad = 56;
  const z = Math.min((w.clientWidth - pad) / S.doc.width, (w.clientHeight - pad) / S.doc.height);
  zoomTo(Math.max(0.25, Math.min(8, z)));
}

/* UV-Flächen, Hilfslinien und Sticker-Rahmen als SVG darüber */
function drawOverlay() {
  const d = S.doc; if (!d) return;
  const svg = $('#uvOverlay');
  svg.setAttribute('viewBox', `0 0 ${d.width} ${d.height}`);
  const fs = (11 / S.zoom).toFixed(3);
  let out = '';
  if (S.uv) {
    for (const f of d.template.faces) {
      const on = S.activeRegion === f.id;
      out += `<rect x="${f.x}" y="${f.y}" width="${f.w}" height="${f.h}" fill="none"
        stroke="${on ? '#ffffff' : f.color}" stroke-opacity="${on ? 1 : .75}"
        stroke-width="${on ? 2 : 1}" vector-effect="non-scaling-stroke"
        stroke-dasharray="${on ? '' : ''}"/>`;
      if (on) {
        out += `<rect x="${f.x}" y="${f.y}" width="${f.w}" height="${f.h}"
          fill="#00a2ff" fill-opacity=".10"/>`;
      }
      if (S.labels && S.zoom >= 0.7) {
        out += `<text x="${f.x + 3 / S.zoom}" y="${f.y + 12 / S.zoom}" font-size="${fs}"
          fill="#fff" stroke="#000" stroke-width="${(2.4 / S.zoom).toFixed(3)}"
          paint-order="stroke" font-family="system-ui,sans-serif"
          >${esc(f.face)}</text>`;
      }
    }
  }
  if (S.guides) {
    for (const g of (d.template.guides || [])) {
      out += `<line x1="${g.x}" y1="${g.y}" x2="${g.x + g.w}" y2="${g.y}"
        stroke="#ffffff" stroke-opacity=".85" stroke-width="1"
        stroke-dasharray="4 4" vector-effect="non-scaling-stroke"/>`;
    }
  }
  const s = S.sticker;
  if (s) {
    const cx = s.x + s.w / 2, cy = s.y + s.h / 2;
    out += `<g transform="rotate(${s.rot} ${cx} ${cy})">
      <rect x="${s.x}" y="${s.y}" width="${s.w}" height="${s.h}" fill="none"
        stroke="#00a2ff" stroke-width="1.5" stroke-dasharray="5 4"
        vector-effect="non-scaling-stroke"/>
      <rect x="${s.x + s.w - 5 / S.zoom}" y="${s.y + s.h - 5 / S.zoom}"
        width="${10 / S.zoom}" height="${10 / S.zoom}" fill="#00a2ff" stroke="#fff"
        stroke-width="1" vector-effect="non-scaling-stroke"/>
    </g>`;
  }
  svg.innerHTML = out;
}

/* ───────────────────────── Zeichnen ───────────────────────── */
function evPixel(e) {
  const r = $('#stack').getBoundingClientRect();
  return [Math.floor((e.clientX - r.left) / S.zoom), Math.floor((e.clientY - r.top) / S.zoom)];
}

function clipRectFor(x, y) {
  if (!S.clip) return null;
  const f = S.doc.regionAt(x, y);
  return f ? { x: f.x, y: f.y, w: f.w, h: f.h } : null;
}

function makeBrush(img, opts = {}) {
  return new Paint.Brush(S.doc, img, {
    color: Paint.hexToRGBA(S.color),
    alpha: S.alpha,
    size: S.size,
    erase: S.tool === 'eraser' || opts.erase,
    clip: opts.clip,
    mirror: S.mirror,
  });
}

function beginStroke(e) {
  const d = S.doc;
  const [x, y] = evPixel(e);
  if (S.tool === 'picker' || e.altKey) {
    setColor(Paint.pickColor(d, Math.max(0, Math.min(d.width - 1, x)),
                                 Math.max(0, Math.min(d.height - 1, y))));
    return;
  }
  const layer = d.active;
  if (!layer.visible) { toast('Diese Ebene ist ausgeblendet', true); return; }
  const before = layer.ctx.getImageData(0, 0, d.width, d.height);
  const work = new ImageData(new Uint8ClampedArray(before.data), d.width, d.height);
  S.stroke = { x0: x, y0: y, lx: x, ly: y, before, work, clip: clipRectFor(x, y) };

  if (S.tool === 'bucket') {
    const b = makeBrush(work, { clip: S.stroke.clip });
    b.fill(x, y, 0);
    if (S.mirror) {
      const m = b.mirrorOf(x, y);
      if (m) {
        const mb = makeBrush(work, { clip: clipRectFor(m[0], m[1]) });
        mb.mirror = false;
        mb.fill(m[0], m[1], 0);
      }
    }
    layer.ctx.putImageData(work, 0, 0);
    endStroke();
    return;
  }
  if (S.tool === 'pencil' || S.tool === 'eraser') {
    makeBrush(work, { clip: S.stroke.clip }).stamp(x, y);
    layer.ctx.putImageData(work, 0, 0);
  }
  requestPaint();
}

function moveStroke(e) {
  const st = S.stroke;
  if (!st) return;
  const d = S.doc;
  const [x, y] = evPixel(e);
  const layer = d.active;
  if (S.tool === 'pencil' || S.tool === 'eraser') {
    makeBrush(st.work, { clip: st.clip }).line(st.lx, st.ly, x, y);
  } else {
    st.work.data.set(st.before.data);
    const b = makeBrush(st.work, { clip: st.clip });
    let ex = x, ey = y;
    if (e.shiftKey) {                       // Quadrat / 45°
      const dx = x - st.x0, dy = y - st.y0;
      if (S.tool === 'line') {
        if (Math.abs(dx) > Math.abs(dy) * 2) ey = st.y0;
        else if (Math.abs(dy) > Math.abs(dx) * 2) ex = st.x0;
        else { const m = Math.min(Math.abs(dx), Math.abs(dy));
               ex = st.x0 + Math.sign(dx) * m; ey = st.y0 + Math.sign(dy) * m; }
      } else {
        const m = Math.max(Math.abs(dx), Math.abs(dy));
        ex = st.x0 + Math.sign(dx || 1) * m; ey = st.y0 + Math.sign(dy || 1) * m;
      }
    }
    if (S.tool === 'line') b.line(st.x0, st.y0, ex, ey);
    else if (S.tool === 'rect') b.rect(st.x0, st.y0, ex, ey, S.fillShape);
    else if (S.tool === 'ellipse') b.ellipse(st.x0, st.y0, ex, ey, S.fillShape);
  }
  layer.ctx.putImageData(st.work, 0, 0);
  st.lx = x; st.ly = y;
  requestPaint();
}

function endStroke() {
  const st = S.stroke;
  if (!st) return;
  S.stroke = null;
  const d = S.doc;
  const after = d.active.ctx.getImageData(0, 0, d.width, d.height);
  let changed = false;
  const a = st.before.data, b = after.data;
  for (let i = 0; i < a.length; i += 97 * 4) { if (a[i] !== b[i]) { changed = true; break; } }
  if (!changed) {
    for (let i = 0; i < a.length; i++) { if (a[i] !== b[i]) { changed = true; break; } }
  }
  if (!changed) return;
  d.pushHistory({ kind: 'layer', index: d.activeIndex, before: st.before, after });
  markDirty();
  updateHistoryButtons();
  requestPaint(true);
}

/* ───────────────────────── Sticker ───────────────────────── */
async function refreshStickers() {
  S.stickers = (await api('stickers')).stickers;
  const box = $('#stickers');
  box.innerHTML = '';
  if (!S.stickers.length) {
    box.innerHTML = `<p class="hint">PNG hierher ziehen oder <b>＋</b> klicken.
      Klick auf einen Sticker legt ihn auf die Kleidung.</p>`;
    return;
  }
  for (const st of S.stickers) {
    const b = document.createElement('button');
    b.className = 'stk';
    b.title = `${st.stem} · ${st.width}×${st.height}`;
    b.innerHTML = `<img src="/api/stickers/${encodeURIComponent(st.name)}?token=${TOKEN}" alt="">
                   <b>${esc(st.stem)}</b>
                   <button class="del" title="Sticker löschen">✕</button>`;
    b.querySelector('.del').onclick = async ev => {
      ev.stopPropagation();
      if (!confirm(`Sticker „${st.stem}“ löschen?`)) return;
      await api('stickers/' + encodeURIComponent(st.name), { method: 'DELETE' });
      refreshStickers();
    };
    b.onclick = () => placeSticker(st);
    box.appendChild(b);
  }
}

async function placeSticker(st) {
  if (!S.doc) return;
  const img = await loadImage(`/api/stickers/${encodeURIComponent(st.name)}?token=${TOKEN}`);
  const d = S.doc;
  let w = img.width, h = img.height;
  const target = S.activeRegion ? d.regionById(S.activeRegion) : null;
  const maxW = target ? target.w : d.width * 0.6;
  const maxH = target ? target.h : d.height * 0.6;
  const k = Math.min(1, maxW / w, maxH / h);
  w = Math.max(1, Math.round(w * k)); h = Math.max(1, Math.round(h * k));
  const cx = target ? target.x + target.w / 2 : d.width / 2;
  const cy = target ? target.y + target.h / 2 : d.height / 2;
  S.sticker = {
    img, name: st.stem, natural: [img.width, img.height],
    x: Math.round(cx - w / 2), y: Math.round(cy - h / 2), w, h,
    rot: 0, alpha: 1, flip: false, smooth: false, scale: Math.round(k * 100),
  };
  $('#stickerbar').classList.remove('hidden');
  $('#stack').classList.add('stickermode');
  $('#stName').textContent = st.stem;
  $('#stScale').value = S.sticker.scale;
  $('#stRot').value = 0;
  $('#stAlpha').value = 100;
  $('#stFlip').classList.remove('on');
  $('#stSmooth').classList.remove('on');
  drawSticker();
  toast('Ziehen zum Verschieben, Ecke zum Skalieren, ⏎ übernimmt');
}

function stickerScaleTo(pct) {
  const s = S.sticker; if (!s) return;
  const cx = s.x + s.w / 2, cy = s.y + s.h / 2;
  s.w = Math.max(1, Math.round(s.natural[0] * pct / 100));
  s.h = Math.max(1, Math.round(s.natural[1] * pct / 100));
  s.x = Math.round(cx - s.w / 2);
  s.y = Math.round(cy - s.h / 2);
  s.scale = pct;
  drawSticker();
}

function paintSticker(ctx, s, clip) {
  ctx.save();
  if (clip) { ctx.beginPath(); ctx.rect(clip.x, clip.y, clip.w, clip.h); ctx.clip(); }
  ctx.imageSmoothingEnabled = !!s.smooth;
  ctx.globalAlpha = s.alpha;
  ctx.translate(s.x + s.w / 2, s.y + s.h / 2);
  ctx.rotate(s.rot * Math.PI / 180);
  ctx.scale(s.flip ? -1 : 1, 1);
  ctx.drawImage(s.img, -s.w / 2, -s.h / 2, s.w, s.h);
  ctx.restore();
}

function drawSticker() {
  const c = $('#cSticker');
  const ctx = c.getContext('2d');
  ctx.clearRect(0, 0, c.width, c.height);
  if (S.sticker) paintSticker(ctx, S.sticker, null);
  drawOverlay();
}

function cancelSticker() {
  S.sticker = null;
  $('#stickerbar').classList.add('hidden');
  $('#stack').classList.remove('stickermode');
  drawSticker();
}

function applySticker() {
  const s = S.sticker, d = S.doc;
  if (!s || !d) return;
  const layer = d.active;
  const before = layer.ctx.getImageData(0, 0, d.width, d.height);
  const clip = (S.clip && S.activeRegion) ? d.regionById(S.activeRegion) : null;
  paintSticker(layer.ctx, s, clip);
  d.pushHistory({
    kind: 'layer', index: d.activeIndex, before,
    after: layer.ctx.getImageData(0, 0, d.width, d.height),
  });
  cancelSticker();
  markDirty();
  updateHistoryButtons();
  requestPaint(true);
  toast(clip ? `Sticker in „${clip.label}“ aufgeklebt` : 'Sticker aufgeklebt');
}

async function uploadStickerFiles(files) {
  let n = 0;
  for (const f of files) {
    if (!/image\/(png|jpeg)/.test(f.type)) { toast(`${f.name}: nur PNG/JPG`, true); continue; }
    try {
      const data = await new Promise((res, rej) => {
        const r = new FileReader();
        r.onload = () => res(r.result);
        r.onerror = () => rej(new Error('Datei nicht lesbar'));
        r.readAsDataURL(f);
      });
      // Immer als PNG ablegen (auch JPEGs), damit Transparenz später funktioniert.
      const img = await loadImage(data);
      const c = Paint.makeCanvas(img.width, img.height);
      c.getContext('2d').drawImage(img, 0, 0);
      await api('stickers', {
        method: 'POST',
        body: JSON.stringify({ name: f.name.replace(/\.[^.]+$/, ''), data: c.toDataURL('image/png') }),
      });
      n++;
    } catch (e) { toast(`${f.name}: ${e.message}`, true); }
  }
  if (n) { await refreshStickers(); toast(`${n} Sticker hinzugefügt`); }
}

/* ───────────────────────── Ebenen ───────────────────────── */
function renderLayers() {
  const ul = $('#layers');
  ul.innerHTML = '';
  const d = S.doc; if (!d) return;
  d.layers.forEach((l, i) => {
    const li = document.createElement('li');
    li.className = (i === d.activeIndex ? 'on ' : '') + (l.visible ? '' : 'off');
    const thumb = Paint.makeCanvas(26, 26);
    const tc = thumb.getContext('2d');
    tc.imageSmoothingEnabled = false;
    const k = Math.min(26 / d.width, 26 / d.height);
    tc.drawImage(l.canvas, 0, 0, d.width * k, d.height * k);
    li.innerHTML = `<button class="eye" title="Ein-/ausblenden">${l.visible ? '👁' : '🚫'}</button>
      <span class="nm" title="Doppelklick zum Umbenennen">${esc(l.name)}</span>
      <input type="range" min="0" max="100" value="${Math.round(l.opacity * 100)}" title="Deckkraft">
      <button class="x" title="Ebene löschen">✕</button>`;
    li.prepend(Object.assign(thumb, { className: 'lthumb' }));
    li.onclick = () => { d.activeIndex = i; renderLayers(); };
    li.querySelector('.eye').onclick = ev => {
      ev.stopPropagation(); l.visible = !l.visible; markDirty(); renderLayers(); requestPaint(true);
    };
    li.querySelector('.x').onclick = ev => {
      ev.stopPropagation();
      if (d.layers.length < 2) return toast('Die letzte Ebene bleibt', true);
      const snap = d.snapshotAll();
      d.removeLayer(i);
      d.pushHistory({ kind: 'full', before: snap, after: d.snapshotAll() });
      markDirty(); renderLayers(); requestPaint(true); updateHistoryButtons();
    };
    li.querySelector('input').oninput = ev => {
      ev.stopPropagation(); l.opacity = +ev.target.value / 100; markDirty(); requestPaint(true);
    };
    li.querySelector('.nm').ondblclick = async ev => {
      ev.stopPropagation();
      const r = await dialog('Ebene umbenennen',
        `<label>Name<input name="n" value="${esc(l.name)}"></label>`);
      if (r && r.n.trim()) { l.name = r.n.trim().slice(0, 40); markDirty(); renderLayers(); }
    };
    ul.appendChild(li);
  });
}

/* ───────────────────────── Vorlagen & Flächen ───────────────────────── */
function buildPresets() {
  const box = $('#presets');
  box.innerHTML = '';
  const list = S.cfg.presets.filter(p => p.type === S.doc.type);
  if (!list.length) { box.innerHTML = '<p class="hint">Für diesen Typ gibt es keine Vorlagen.</p>'; return; }
  let group = null;
  for (const p of list) {
    const g = p.group || 'Basis';
    if (g !== group) {
      group = g;
      const h = document.createElement('div');
      h.className = 'presetgroup';
      h.textContent = g;
      box.appendChild(h);
    }
    const b = document.createElement('button');
    b.className = 'preset';
    b.innerHTML = `<b>${esc(p.label)}</b><small>${esc(p.desc)}</small>`;
    b.onclick = () => {
      if (!confirm(`„${p.label}“ auf die aktive Ebene malen?`)) return;
      const d = S.doc;
      const before = d.active.ctx.getImageData(0, 0, d.width, d.height);
      Paint.applyPreset(d, p);
      d.pushHistory({ kind: 'layer', index: d.activeIndex, before,
                      after: d.active.ctx.getImageData(0, 0, d.width, d.height) });
      markDirty(); requestPaint(true); renderLayers(); updateHistoryButtons();
      toast(`Vorlage „${p.label}“ angewendet`);
    };
    box.appendChild(b);
  }
}

function buildRegions() {
  const box = $('#regions');
  box.innerHTML = '';
  const d = S.doc;
  for (const g of d.template.groupOrder) {
    const title = document.createElement('div');
    title.style.cssText = 'width:100%;font-size:10px;color:#5c6577;margin:4px 0 1px';
    title.textContent = d.template.groupLabels[g].toUpperCase();
    box.appendChild(title);
    for (const f of d.template.faces.filter(f => f.group === g)) {
      const b = document.createElement('button');
      b.className = 'rchip' + (S.activeRegion === f.id ? ' on' : '');
      b.style.borderLeftColor = f.color;
      b.textContent = f.faceLabel;
      b.title = `${f.label} · ${f.w}×${f.h} px bei ${f.x},${f.y}`;
      b.onclick = () => {
        S.activeRegion = S.activeRegion === f.id ? null : f.id;
        buildRegions();
        drawOverlay();
        if (S.activeRegion) scrollToRegion(f);
      };
      box.appendChild(b);
    }
  }
}

function scrollToRegion(f) {
  const w = $('#wrap');
  w.scrollTo({
    left: (f.x + f.w / 2) * S.zoom - w.clientWidth / 2 + 28,
    top: (f.y + f.h / 2) * S.zoom - w.clientHeight / 2 + 28,
    behavior: 'smooth',
  });
}

/* ───────────────────────── Zeichenschleife ───────────────────────── */
let needPaint = true, needPreview = true;
function requestPaint(preview = false) { needPaint = true; if (preview) needPreview = true; }

function loop() {
  if (S.doc && needPaint) {
    needPaint = false;
    const flat = S.doc.composite();
    const ctx = $('#cFlat').getContext('2d');
    ctx.clearRect(0, 0, S.doc.width, S.doc.height);
    ctx.drawImage(flat, 0, 0);
  }
  if (S.doc && (needPreview || S.spin)) {
    needPreview = false;
    if (S.spin) S.yaw += 0.012;
    const tex = {};
    tex[S.doc.type === 'pants' ? 'pants' : 'shirt'] =
      { canvas: S.doc.flat, template: S.doc.template };
    if (S.partnerImg && S.partner) {
      const other = S.doc.type === 'pants' ? 'shirt' : 'pants';
      tex[other] = { canvas: S.partnerImg, template: S.cfg.templates[other] };
    }
    if (S.doc.type === 'tshirt') {
      delete tex.shirt;
      Preview3D.render($('#preview'), {
        yaw: S.yaw, textures: tex,
        decal: { canvas: S.doc.flat },
      });
    } else {
      Preview3D.render($('#preview'), { yaw: S.yaw, textures: tex });
    }
  }
  requestAnimationFrame(loop);
}

function updateHistoryButtons() {
  $('#btnUndo').disabled = !S.doc || !S.doc.canUndo;
  $('#btnRedo').disabled = !S.doc || !S.doc.canRedo;
}

/* ───────────────────────── Ereignisse ───────────────────────── */
function setTool(t) {
  S.tool = t;
  $$('.tool').forEach(b => b.classList.toggle('active', b.dataset.tool === t));
  $('#wrap').style.cursor = t === 'pan' ? 'grab' : 'crosshair';
}

function bindUI() {
  setTool('pencil');
  setColor(S.color);

  $$('.tool').forEach(b => b.onclick = () => setTool(b.dataset.tool));
  $('#brushSize').oninput = e => { S.size = +e.target.value; $('#brushOut').textContent = S.size; };
  $('#alpha').oninput = e => {
    S.alpha = +e.target.value / 100; $('#alphaOut').textContent = e.target.value + '%';
  };
  $('#optFillShape').onchange = e => S.fillShape = e.target.checked;
  $('#colorMain').oninput = e => setColor(e.target.value);
  $('#colorHex').onchange = e => {
    const v = e.target.value.trim();
    if (/^#?[0-9a-f]{3,8}$/i.test(v)) setColor(v.startsWith('#') ? v : '#' + v);
    else { toast('Keine gültige Hex-Farbe', true); e.target.value = S.color; }
  };
  $('#btnSwap').onclick = () => setColor(S.lastColor);

  const opt = (id, key, after) => $(id).onchange = e => {
    S[key] = e.target.checked; if (after) after(); drawOverlay(); applyZoom();
  };
  opt('#optMirror', 'mirror');
  opt('#optClip', 'clip');
  opt('#optGrid', 'grid');
  opt('#optUV', 'uv');
  opt('#optLabels', 'labels');
  opt('#optGuides', 'guides');

  $('#zoomIn').onclick = () => zoomStep(1);
  $('#zoomOut').onclick = () => zoomStep(-1);
  $('#zoomFit').onclick = zoomFit;
  $('#btnUndo').onclick = () => { if (S.doc.undo()) { markDirty(); renderLayers(); requestPaint(true); updateHistoryButtons(); } };
  $('#btnRedo').onclick = () => { if (S.doc.redo()) { markDirty(); renderLayers(); requestPaint(true); updateHistoryButtons(); } };

  $('#skinSelect').onchange = e => openSkin(e.target.value);
  $('#btnNew').onclick = () => newSkinDialog();
  $('#btnSave').onclick = () => saveSkin();
  $('#btnExport').onclick = exportPNG;
  $('#btnImport').onclick = () => { $('#filePick').dataset.mode = 'skin'; $('#filePick').click(); };
  $('#btnRoblox').onclick = robloxDialog;
  $('#stickerAdd').onclick = () => { $('#filePick').dataset.mode = 'sticker'; $('#filePick').click(); };
  $('#filePick').onchange = async e => {
    const files = [...e.target.files];
    e.target.value = '';
    if (!files.length) return;
    if (e.target.dataset.mode === 'sticker') return uploadStickerFiles(files);
    importAsLayer(files[0]);
  };

  $('#layerAdd').onclick = () => {
    const d = S.doc;
    const snap = d.snapshotAll();
    d.addLayer();
    d.pushHistory({ kind: 'full', before: snap, after: d.snapshotAll() });
    renderLayers(); markDirty(); updateHistoryButtons();
  };

  /* Menü */
  const menu = $('#menu');
  $('#btnMenu').onclick = e => { e.stopPropagation(); menu.classList.toggle('hidden'); };
  document.addEventListener('click', () => menu.classList.add('hidden'));
  menu.onclick = e => {
    const act = e.target.dataset.act;
    menu.classList.add('hidden');
    if (act) menuAction(act);
  };

  /* Vorschau */
  $('#rotL').onclick = () => { S.yaw -= 0.4; requestPaint(true); };
  $('#rotR').onclick = () => { S.yaw += 0.4; requestPaint(true); };
  $('#spin').onclick = e => { S.spin = !S.spin; e.target.classList.toggle('on', S.spin); };
  $('#partnerSkin').onchange = async e => {
    S.partner = e.target.value || null;
    S.partnerImg = null;
    if (S.partner) {
      try {
        S.partnerImg = await loadImage(
          `/api/skins/${encodeURIComponent(S.partner)}/export.png?token=${TOKEN}&t=${Date.now()}`);
      } catch {
        toast('Das Gegenstück wurde noch nie gespeichert – dort einmal speichern.', true);
        S.partner = null; e.target.value = '';
      }
    }
    requestPaint(true);
  };
  let pDrag = null;
  $('#preview').addEventListener('pointerdown', e => {
    pDrag = { x: e.clientX, yaw: S.yaw }; e.target.setPointerCapture(e.pointerId);
  });
  $('#preview').addEventListener('pointermove', e => {
    if (!pDrag) return;
    S.yaw = pDrag.yaw + (e.clientX - pDrag.x) * 0.012;
    requestPaint(true);
  });
  addEventListener('pointerup', () => pDrag = null);

  /* Sticker-Leiste */
  $('#stScale').oninput = e => stickerScaleTo(+e.target.value);
  $('#stRot').oninput = e => { S.sticker.rot = +e.target.value; drawSticker(); };
  $('#stAlpha').oninput = e => { S.sticker.alpha = +e.target.value / 100; drawSticker(); };
  $('#stFlip').onclick = e => { S.sticker.flip = !S.sticker.flip; e.target.classList.toggle('on', S.sticker.flip); drawSticker(); };
  $('#stSmooth').onclick = e => { S.sticker.smooth = !S.sticker.smooth; e.target.classList.toggle('on', S.sticker.smooth); drawSticker(); };
  $('#stApply').onclick = applySticker;
  $('#stCancel').onclick = cancelSticker;

  bindCanvas();
  bindKeys();
  bindDrop();
  updateHistoryButtons();
  addEventListener('beforeunload', e => { if (S.dirty) { e.preventDefault(); e.returnValue = ''; } });
  addEventListener('resize', () => applyZoom());
}

function bindCanvas() {
  const stack = $('#stack');
  const wrap = $('#wrap');
  let pan = null, stDrag = null;

  stack.addEventListener('pointerdown', e => {
    if (e.button === 1 || S.tool === 'pan' || e.getModifierState('Space')) {
      pan = { x: e.clientX, y: e.clientY, l: wrap.scrollLeft, t: wrap.scrollTop };
      wrap.classList.add('panning');
      stack.setPointerCapture(e.pointerId);
      return;
    }
    if (S.sticker) {
      const [x, y] = evPixel(e);
      const s = S.sticker;
      const hx = s.x + s.w, hy = s.y + s.h;
      const near = Math.abs(x - hx) * S.zoom < 12 && Math.abs(y - hy) * S.zoom < 12;
      stDrag = { mode: near ? 'scale' : 'move', x, y, sx: s.x, sy: s.y, sw: s.w, sh: s.h };
      stack.setPointerCapture(e.pointerId);
      return;
    }
    if (e.button !== 0) return;
    stack.setPointerCapture(e.pointerId);
    beginStroke(e);
  });

  stack.addEventListener('pointermove', e => {
    const [x, y] = evPixel(e);
    $('#coords').textContent = `${x}, ${y}`;
    const f = S.doc && S.doc.regionAt(x, y);
    $('#regionLabel').textContent = f ? f.label : 'außerhalb';
    moveBrushCursor(e);

    if (pan) {
      wrap.scrollLeft = pan.l - (e.clientX - pan.x);
      wrap.scrollTop = pan.t - (e.clientY - pan.y);
      return;
    }
    if (stDrag && S.sticker) {
      const s = S.sticker;
      if (stDrag.mode === 'move') {
        s.x = stDrag.sx + (x - stDrag.x);
        s.y = stDrag.sy + (y - stDrag.y);
      } else {
        const k = Math.max(0.02, Math.max((x - s.x) / stDrag.sw, (y - s.y) / stDrag.sh));
        s.w = Math.max(1, Math.round(stDrag.sw * k));
        s.h = Math.max(1, Math.round(stDrag.sh * k));
        s.scale = Math.round(s.w / s.natural[0] * 100);
        $('#stScale').value = Math.min(400, Math.max(4, s.scale));
      }
      drawSticker();
      return;
    }
    if (S.stroke) moveStroke(e);
  });

  const up = () => {
    pan = null; stDrag = null;
    wrap.classList.remove('panning');
    endStroke();
  };
  stack.addEventListener('pointerup', up);
  stack.addEventListener('pointercancel', up);
  stack.addEventListener('pointerleave', () => { $('#brushCursor').style.display = 'none'; });

  wrap.addEventListener('wheel', e => {
    if (e.ctrlKey || e.metaKey) {
      e.preventDefault();
      zoomTo(S.zoom * (e.deltaY < 0 ? 1.15 : 1 / 1.15));
    } else if (e.altKey) {
      e.preventDefault();
      S.size = Math.max(1, Math.min(32, S.size + (e.deltaY < 0 ? 1 : -1)));
      $('#brushSize').value = S.size; $('#brushOut').textContent = S.size;
    }
  }, { passive: false });

  stack.addEventListener('dblclick', e => {
    const [x, y] = evPixel(e);
    const f = S.doc && S.doc.regionAt(x, y);
    if (f) { S.activeRegion = S.activeRegion === f.id ? null : f.id; buildRegions(); drawOverlay(); }
  });
}

function moveBrushCursor(e) {
  const c = $('#brushCursor');
  if (S.sticker || S.tool === 'pan' || S.tool === 'picker' || S.tool === 'bucket') {
    c.style.display = 'none'; return;
  }
  const [x, y] = evPixel(e);
  const o = Math.floor((S.size - 1) / 2);
  c.style.display = 'block';
  c.style.left = ((x - o) * S.zoom) + 'px';
  c.style.top = ((y - o) * S.zoom) + 'px';
  c.style.width = (S.size * S.zoom) + 'px';
  c.style.height = (S.size * S.zoom) + 'px';
}

function bindDrop() {
  const box = $('#stickers');
  const stop = e => { e.preventDefault(); e.stopPropagation(); };
  ['dragenter', 'dragover'].forEach(t => box.addEventListener(t, e => { stop(e); box.classList.add('drop'); }));
  ['dragleave', 'drop'].forEach(t => box.addEventListener(t, e => { stop(e); box.classList.remove('drop'); }));
  box.addEventListener('drop', e => uploadStickerFiles([...e.dataTransfer.files]));
  document.addEventListener('dragover', e => e.preventDefault());
  document.addEventListener('drop', e => {
    if (box.contains(e.target)) return;
    e.preventDefault();
    if (e.dataTransfer.files.length) uploadStickerFiles([...e.dataTransfer.files]);
  });
}

function bindKeys() {
  addEventListener('keydown', e => {
    if (/^(INPUT|SELECT|TEXTAREA)$/.test(e.target.tagName) || $('#dlg').open) return;
    const k = e.key.toLowerCase();
    const mod = e.ctrlKey || e.metaKey;
    if (mod && k === 's') { e.preventDefault(); return saveSkin(); }
    if (mod && k === 'n') { e.preventDefault(); return newSkinDialog(); }
    if (mod && k === 'e') { e.preventDefault(); return exportPNG(); }
    if (mod && k === 'z') { e.preventDefault(); return $('#btnUndo').click(); }
    if (mod && (k === 'y' || (k === 'z' && e.shiftKey))) { e.preventDefault(); return $('#btnRedo').click(); }
    if (S.sticker) {
      if (k === 'enter') { e.preventDefault(); return applySticker(); }
      if (k === 'escape') { e.preventDefault(); return cancelSticker(); }
      const step = e.shiftKey ? 10 : 1;
      const nudge = { arrowleft: [-step, 0], arrowright: [step, 0], arrowup: [0, -step], arrowdown: [0, step] }[k];
      if (nudge) {
        e.preventDefault();
        S.sticker.x += nudge[0]; S.sticker.y += nudge[1];
        return drawSticker();
      }
    }
    const tools = { b: 'pencil', e: 'eraser', f: 'bucket', l: 'line', r: 'rect', o: 'ellipse', p: 'picker', h: 'pan' };
    if (tools[k] && !mod) return setTool(tools[k]);
    if (k === 'x') return setColor(S.lastColor);
    if (k === 'm') { $('#optMirror').click(); return; }
    if (k === 'g') { $('#optGrid').click(); return; }
    if (k === 'u') { $('#optUV').click(); return; }
    if (k === '+' || k === '=') return zoomStep(1);
    if (k === '-') return zoomStep(-1);
    if (k === '0') return zoomFit();
    if (k === '[') { S.size = Math.max(1, S.size - 1); $('#brushSize').value = S.size; $('#brushOut').textContent = S.size; }
    if (k === ']') { S.size = Math.min(32, S.size + 1); $('#brushSize').value = S.size; $('#brushOut').textContent = S.size; }
    if (k === 'escape') { S.activeRegion = null; buildRegions(); drawOverlay(); }
    if (k === ' ' && S.tool !== 'pan') { S.prevTool = S.tool; setTool('pan'); e.preventDefault(); }
  });
  addEventListener('keyup', e => {
    if (e.key === ' ' && S.tool === 'pan') setTool(S.prevTool);
  });
}

/* ───────────────────────── Menü-Aktionen ───────────────────────── */
async function menuAction(act) {
  const d = S.doc;
  if (act === 'resetview') return zoomFit();
  if (!d) return;
  if (act === 'rename') {
    const r = await dialog('Skin umbenennen', `<label>Neuer Name<input name="n" value="${esc(d.name)}"></label>`);
    if (!r || !r.n.trim()) return;
    await api(`skins/${encodeURIComponent(d.name)}/rename`, { method: 'POST', body: JSON.stringify({ name: r.n }) });
    await refreshSkins();
    await openSkin(r.n.trim());
    return toast('Umbenannt');
  }
  if (act === 'copy') {
    const r = await dialog('Skin duplizieren', `<label>Name der Kopie<input name="n" value="${esc(d.name)} Kopie"></label>`);
    if (!r || !r.n.trim()) return;
    await saveSkin(true);
    await api(`skins/${encodeURIComponent(d.name)}/copy`, { method: 'POST', body: JSON.stringify({ name: r.n }) });
    await refreshSkins();
    await openSkin(r.n.trim());
    return toast('Dupliziert');
  }
  if (act === 'delete') {
    if (!confirm(`Skin „${d.name}“ wirklich löschen?`)) return;
    await api('skins/' + encodeURIComponent(d.name), { method: 'DELETE' });
    S.dirty = false;
    await refreshSkins();
    if (S.skins.length) await openSkin(S.skins[0].name); else location.reload();
    return toast('Gelöscht');
  }
  if (act === 'clearlayer') {
    const before = d.active.ctx.getImageData(0, 0, d.width, d.height);
    const r = (S.clip && S.activeRegion) ? d.regionById(S.activeRegion) : null;
    if (r) d.active.ctx.clearRect(r.x, r.y, r.w, r.h); else d.active.clear();
    d.pushHistory({ kind: 'layer', index: d.activeIndex, before, after: d.active.ctx.getImageData(0, 0, d.width, d.height) });
    markDirty(); requestPaint(true); renderLayers(); updateHistoryButtons();
    return toast(r ? `„${r.label}“ geleert` : 'Ebene geleert');
  }
  if (act === 'help') {
    return dialog('Tastenkürzel', `<div class="keys">
      <kbd>B</kbd><span>Stift</span><kbd>E</kbd><span>Radierer</span>
      <kbd>F</kbd><span>Füllen</span><kbd>L</kbd><span>Linie</span>
      <kbd>R</kbd><span>Rechteck</span><kbd>O</kbd><span>Ellipse</span>
      <kbd>P</kbd> / <kbd>Alt</kbd><span>Pipette</span>
      <kbd>Leertaste</kbd><span>Bild schieben</span>
      <kbd>[</kbd> <kbd>]</kbd><span>Pinselgröße</span>
      <kbd>X</kbd><span>letzte Farbe</span>
      <kbd>M</kbd><span>Symmetrie</span><kbd>G</kbd><span>Raster</span><kbd>U</kbd><span>UV-Flächen</span>
      <kbd>Shift</kbd><span>Linie gerade / Quadrat</span>
      <kbd>Strg</kbd>+Rad<span>Zoom</span><kbd>Alt</kbd>+Rad<span>Pinselgröße</span>
      <kbd>0</kbd><span>einpassen</span>
      <kbd>Strg+S</kbd><span>speichern</span><kbd>Strg+E</kbd><span>PNG exportieren</span>
      <kbd>Strg+Z</kbd><span>rückgängig</span><kbd>Strg+Y</kbd><span>wiederholen</span>
      <kbd>⏎</kbd><span>Sticker übernehmen</span><kbd>Esc</kbd><span>Sticker verwerfen</span>
      <kbd>Doppelklick</kbd><span>Fläche auswählen</span>
    </div>`, { ok: 'Alles klar' });
  }
}

/* ───────────────────────── Import & Export ───────────────────────── */
async function importAsLayer(file) {
  const d = S.doc;
  if (!d) return;
  try {
    const url = await new Promise((res, rej) => {
      const r = new FileReader();
      r.onload = () => res(r.result);
      r.onerror = () => rej(new Error('Datei nicht lesbar'));
      r.readAsDataURL(file);
    });
    const img = await loadImage(url);
    if (img.width !== d.width || img.height !== d.height) {
      if (!confirm(`Das Bild ist ${img.width}×${img.height}, der Skin ${d.width}×${d.height}.\n`
                 + 'Trotzdem einfügen (wird skaliert)?')) return;
    }
    const snap = d.snapshotAll();
    const l = d.addLayer(file.name.replace(/\.[^.]+$/, '').slice(0, 30));
    l.ctx.imageSmoothingEnabled = false;
    l.ctx.drawImage(img, 0, 0, d.width, d.height);
    d.pushHistory({ kind: 'full', before: snap, after: d.snapshotAll() });
    renderLayers(); markDirty(); requestPaint(true); updateHistoryButtons();
    toast('Als neue Ebene eingefügt');
  } catch (e) { toast(e.message, true); }
}

async function exportPNG() {
  if (!S.doc) return;
  await saveSkin(true);
  S.doc.composite().toBlob(b => {
    const a = document.createElement('a');
    a.href = URL.createObjectURL(b);
    a.download = S.doc.name.replace(/\s+/g, '-') + '.png';
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 4000);
    toast(`PNG exportiert – in der Konsole: nikespaint export "${S.doc.name}"`);
  }, 'image/png');
}

boot();
