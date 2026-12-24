// Everything the panels draw, on plain canvases: transitions, effects, 3D words, mascot, subtitles.
const Draw = (() => {
const mk = (w, h) => Object.assign(document.createElement('canvas'), { width: w, height: h });
const img = src => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(Error('Image illisible.')); i.src = src; });
const clamp = x => Math.min(1, Math.max(0, x)), out3 = x => 1 - (1 - clamp(x)) ** 3, io = x => { x = clamp(x); return x < .5 ? 4 * x ** 3 : 1 - (2 - 2 * x) ** 3 / 2; };
const rnd = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const pool = {}; const tmp = (n, w, h) => { let c = pool[n]; if (!c || c.width != w || c.height != h) c = pool[n] = mk(w, h); const x = c.getContext('2d'); x.setTransform(1, 0, 0, 1, 0, 0); x.globalAlpha = 1; x.globalCompositeOperation = 'source-over'; x.filter = 'none'; x.clearRect(0, 0, w, h); return x; };
const put = (c, i, W, H, z = 1, dx = 0, dy = 0, rot = 0) => { c.save(); c.translate(W / 2 + dx, H / 2 + dy); c.rotate(rot); c.scale(z, z); c.drawImage(i, -W / 2, -H / 2, W, H); c.restore(); };
const white = (c, a, W, H, col = '255,255,255') => { c.save(); c.globalCompositeOperation = 'lighter'; c.fillStyle = `rgba(${col},${a})`; c.fillRect(0, 0, W, H); c.restore(); };
const blurred = (c, i, W, H, z, r) => { put(c, i, W, H, z); if (r > .4) { c.save(); c.filter = `blur(${r}px)`; put(c, i, W, H, z * 1.01); c.restore(); } };
const mosaic = (c, i, W, H, b) => { if (b <= 1.5) return put(c, i, W, H); const w = Math.max(1, Math.round(W / b)), h = Math.max(1, Math.round(H / b)), x = tmp('mos', w, h); x.imageSmoothingQuality = 'high'; x.drawImage(i, 0, 0, w, h); c.save(); c.imageSmoothingEnabled = false; c.drawImage(x.canvas, 0, 0, W, H); c.restore(); };
const smear = (c, n, f) => { for (let j = 0; j < n; j++) { c.save(); c.globalAlpha = 1 / (j + 1); f(j / n); c.restore(); } };
const rgb = (c, i, W, H, d, z = 1, dx = 0, dy = 0) => { c.fillStyle = '#000'; c.fillRect(0, 0, W, H); [['#f00', d], ['#0f0', 0], ['#00f', -d]].forEach(([col, o]) => { const x = tmp('rgb', W, H); put(x, i, W, H, z, dx + o, dy); x.globalCompositeOperation = 'multiply'; x.fillStyle = col; x.fillRect(0, 0, W, H); c.save(); c.globalCompositeOperation = 'lighter'; c.drawImage(x.canvas, 0, 0); c.restore(); }); };
const slide = sx => (c, A, B, k, W, H) => { const e = 1 - out3(k); put(c, A, W, H); put(c, B, W, H, 1, sx[0] * W * e, sx[1] * H * e); };
const push = sx => (c, A, B, k, W, H) => { const e = 1 - out3(k); put(c, A, W, H, 1, -sx[0] * W * (1 - e), -sx[1] * H * (1 - e)); put(c, B, W, H, 1, sx[0] * W * e, sx[1] * H * e); };
const whip = s => (c, A, B, k, W, H, f) => smear(c, 14, j => { const e = io(k + j * f * .9); put(c, A, W, H, 1, -s * W * e); put(c, B, W, H, 1, s * W * (1 - e)); });

// id: [label, seconds, sound, draw(ctx, A, B, k 0..1, W, H, one frame in k)] ; A = last image of the old shot, B = the new shot
const TR = {
  cover_up: ['Cover du bas', .55, 'whoosh', slide([0, 1])],
  cover_left: ['Cover gauche', .4, 'whoosh', slide([-1, 0])],
  cover_right: ['Cover droite', .4, 'whoosh', slide([1, 0])],
  zoom_in: ['Zoom avant flou', .2, 'whoosh', (c, A, B, k, W, H) => { const e = 1 - out3(k); blurred(c, B, W, H, 1 + .32 * e, 16 * e * H / 1920); white(c, .45 * e, W, H); }],
  pixel: ['Pixelisation', .3, 'glitch', (c, A, B, k, W, H) => { const u = H / 1920; k < .5 ? mosaic(c, A, W, H, (1 + 80 * k) * u + 1) : mosaic(c, B, W, H, (1 + 80 * (1 - k)) * u + 1); }],
  push_up: ['Poussée haut', .4, 'whoosh', push([0, 1])],
  push_left: ['Poussée gauche', .4, 'whoosh', push([1, 0])],
  push_right: ['Poussée droite', .4, 'whoosh', push([-1, 0])],
  whip_left: ['Balayage gauche', .35, 'whoosh', whip(1)],
  whip_right: ['Balayage droite', .35, 'whoosh', whip(-1)],
  zoom_thru: ['Zoom traversant', .4, 'whoosh', (c, A, B, k, W, H, f) => smear(c, 10, j => { const q = clamp(k + j * f); q < .5 ? put(c, A, W, H, 1 + 2.2 * (2 * q) ** 3) : put(c, B, W, H, 1 + 1.2 * (2 - 2 * q) ** 3); })],
  spin: ['Rotation', .45, 'whoosh', (c, A, B, k, W, H, f) => { c.fillStyle = '#000'; c.fillRect(0, 0, W, H); smear(c, 12, j => { const e = io(k + j * f * .8), s = Math.sin(Math.PI * e); e < .5 ? put(c, A, W, H, 1 + 1.3 * s, 0, 0, e * 1.6) : put(c, B, W, H, 1 + 1.3 * s, 0, 0, (e - 1) * 1.6); }); }],
  flash: ['Flash blanc', .3, 'impact', (c, A, B, k, W, H) => { put(c, k < .2 ? A : B, W, H); white(c, k < .2 ? k * 5 : 1 - out3((k - .2) / .8), W, H); }],
  glitch: ['Glitch RGB', .3, 'glitch', (c, A, B, k, W, H, f) => { const n = Math.round(k / f), a = 1 - Math.abs(2 * k - 1) * .75, i = k < .45 ? A : B, x = tmp('gl', W, H); rgb(x, i, W, H, W * .035 * a * (rnd(n) > .5 ? 1 : -1)); c.drawImage(x.canvas, 0, 0); for (let j = 0; j < 7; j++) { const y = Math.floor(rnd(n * 9 + j) * H * .92), h = Math.ceil((.02 + .06 * rnd(n + j * 3)) * H); c.drawImage(x.canvas, 0, y, W, h, (rnd(n * 5 + j) - .5) * W * .35 * a, y, W, h); } }],
  iris: ['Cercle qui s\'ouvre', .45, 'pop', (c, A, B, k, W, H) => { put(c, A, W, H); const r = Math.hypot(W, H) / 2 * out3(k); c.save(); c.beginPath(); c.arc(W / 2, H / 2, r, 0, 7); c.clip(); put(c, B, W, H, 1.12 - .12 * out3(k)); c.restore(); c.strokeStyle = '#fff'; c.lineWidth = 16 * H / 1920 * (1 - k); c.beginPath(); c.arc(W / 2, H / 2, r, 0, 7); c.stroke(); }],
  slices: ['Bandes', .5, 'whoosh', (c, A, B, k, W, H) => { put(c, A, W, H); const n = 6, h = H / n; for (let j = 0; j < n; j++) { const e = 1 - out3((k - j * .06) / .7); c.save(); c.beginPath(); c.rect(0, Math.floor(j * h), W, Math.ceil(h) + 1); c.clip(); put(c, B, W, H, 1, (j % 2 ? 1 : -1) * W * e); c.restore(); } }],
  drop: ['Chute avec choc', .5, 'impact', (c, A, B, k, W, H) => { const q = k / .45, y = k < .45 ? -H * (1 - q * q) : 0, s = k < .45 ? 0 : (1 - (k - .45) / .55); put(c, A, W, H); put(c, B, W, H, 1 + .05 * s * Math.abs(Math.cos(k * 26)), 0, y + 26 * H / 1920 * s * Math.sin(k * 40)); }],
};
// effects that redraw the current image: [label, seconds, sound, draw(ctx, A, k, W, H, frame)]
const SHOT = {
  punch: ['Zoom punch flouté', .14, 'impact', (c, A, k, W, H) => { const e = Math.sin(Math.PI * clamp(k + .2)); blurred(c, A, W, H, 1 + .08 * e, 9 * e * H / 1920); }],
  reveal: ['Révélation pixel', .7, 'glitch', (c, A, k, W, H) => mosaic(c, A, W, H, 1 + 60 * (1 - out3(k)) * H / 1920)],
  impact: ['Impact RGB', .35, 'impact', (c, A, k, W, H, f) => { const e = (1 - k) ** 2, n = Math.round(k / f); rgb(c, A, W, H, W * .02 * e, 1 + .06 * e, (rnd(n) - .5) * W * .05 * e, (rnd(n + 50) - .5) * W * .05 * e); }],
  freeze: ['Arrêt sur image', .9, 'click', (c, A, k, W, H) => { c.save(); c.filter = 'grayscale(1) contrast(1.15)'; put(c, A, W, H, 1.02 + .06 * out3(k)); c.restore(); white(c, .9 * (1 - out3(k * 4)), W, H); }],
};
const stroke = (c, col, w, f) => { c.lineCap = c.lineJoin = 'round'; for (const [s, l] of [['rgba(0,0,0,.35)', w * 1.25], [col, w]]) { c.save(); if (s != col) c.translate(w * .15, w * .25); c.strokeStyle = s; c.lineWidth = l; c.beginPath(); f(); c.stroke(); c.restore(); } };
const mid = (c, W, H, f) => { c.save(); c.translate(W / 2, H / 2); c.scale(H / 1920, H / 1920); f(); c.restore(); };
const pop = k => k < 1 ? 2.4 - 1.4 * out3(k) : 1, flashc = (col, a) => (c, t, W, H) => { c.fillStyle = `rgba(${col},${a * (1 - out3(t / .3))})`; c.fillRect(0, 0, W, H); };
// effects on a transparent image: [label, seconds, sound, draw(ctx, t seconds, W, H, duration)]
const OV = {
  flash_vert: ['Flash vert', .3, 'ding', flashc('92,255,92', .45)],
  flash_blanc: ['Flash blanc', .3, 'pop', flashc('255,255,255', .9)],
  flash_rouge: ['Flash rouge', .3, 'impact', flashc('255,40,30', .55)],
  teinte_rouge: ['Teinte rouge', 1.2, 'impact', (c, t, W, H, D) => { const a = clamp(t / .1) * clamp((D - t) / .2), g = c.createRadialGradient(W / 2, H / 2, H * .15, W / 2, H / 2, H * .62); g.addColorStop(0, `rgba(255,20,10,${.12 * a})`); g.addColorStop(1, `rgba(190,0,0,${.72 * a})`); c.fillStyle = g; c.fillRect(0, 0, W, H); }],
  vignette: ['Vignette sombre', 1.5, 'riser', (c, t, W, H, D) => { const a = clamp(t / .25) * clamp((D - t) / .25), g = c.createRadialGradient(W / 2, H / 2, H * .18, W / 2, H / 2, H * .6); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, `rgba(0,0,0,${.85 * a})`); c.fillStyle = g; c.fillRect(0, 0, W, H); }],
  cercle: ['Cercle rouge', 1.5, 'pop', (c, t, W, H) => mid(c, W, H, () => { c.rotate(-.12); stroke(c, '#ff1f1f', 22, () => c.ellipse(0, 0, 235, 200, 0, -1.9, -1.9 + 6.6 * out3(t / .35) + .001)); })],
  fleche: ['Flèche rouge', 1.5, 'whoosh', (c, t, W, H) => mid(c, W, H, () => { const d = -420 * (1 - out3(t / .2)) + 14 * Math.sin(Math.max(0, t - .2) * 9); c.globalAlpha = clamp(t / .08 + .1); c.rotate(.6); c.translate(d - 30, 0); for (const [f, o] of [['rgba(0,0,0,.35)', 12], ['#ff1f1f', 0]]) { c.fillStyle = f; c.beginPath(); [[-300, -34], [-20, -34], [-20, -105], [150, 0], [-20, 105], [-20, 34], [-300, 34]].forEach(([x, y], i) => c[i ? 'lineTo' : 'moveTo'](x + o, y + o)); c.closePath(); c.fill(); } })],
  croix: ['Croix rouge', 1.2, 'impact', (c, t, W, H) => mid(c, W, H, () => { const s = pop(t / .14); c.globalAlpha = clamp(t / .06 + .15); c.rotate(-.06); c.scale(s, s); stroke(c, '#ff2222', 74, () => { c.moveTo(-210, -210); c.lineTo(210, 210); c.moveTo(210, -210); c.lineTo(-210, 210); }); })],
  coche: ['Coche verte', 1.2, 'ding', (c, t, W, H) => mid(c, W, H, () => { const a = [-230, 10], b = [-70, 170], d = [250, -190], k = out3(t / .28) + .001, q = clamp(k / .35), r = clamp((k - .35) / .65); stroke(c, '#39d62f', 74, () => { c.moveTo(...a); c.lineTo(a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q); if (r) c.lineTo(b[0] + (d[0] - b[0]) * r, b[1] + (d[1] - b[1]) * r); }); })],
  vitesse: ['Lignes de vitesse', .8, 'whoosh', (c, t, W, H, D) => { const n = Math.floor(t * 15), a = clamp((D - t) / .15); c.fillStyle = `rgba(255,255,255,${.85 * a})`; const R = Math.hypot(W, H) / 2; for (let j = 0; j < 58; j++) { const g = rnd(n * 71 + j) * 6.283, w = .006 + .016 * rnd(n + j * 13), r = R * (.52 + .3 * rnd(n * 3 + j * 7)); c.beginPath(); c.moveTo(W / 2 + Math.cos(g) * r, H / 2 + Math.sin(g) * r); c.lineTo(W / 2 + Math.cos(g - w) * R * 1.1, H / 2 + Math.sin(g - w) * R * 1.1); c.lineTo(W / 2 + Math.cos(g + w) * R * 1.1, H / 2 + Math.sin(g + w) * R * 1.1); c.fill(); } }],
  confettis: ['Confettis', 2, 'sparkle', (c, t, W, H, D) => { const u = H / 1920, P = ['#2360fb', '#a4f53c', '#ffb81f', '#ff4d6d', '#e58cff', '#fff']; c.globalAlpha = clamp((D - t) / .35); for (let j = 0; j < 130; j++) { const s = j % 2 ? 1 : -1, vx = s * (250 + 850 * rnd(j)) * u, vy = -(1300 + 1500 * rnd(j + 200)) * u, x = (s > 0 ? -.02 * W : 1.02 * W) + vx * (1 - Math.exp(-1.6 * t)) / 1.0, y = H * .8 + vy * (1 - Math.exp(-1.8 * t)) / 1.8 + 520 * u * t * t; c.save(); c.translate(x, y); c.rotate(t * (4 + 7 * rnd(j + 9)) + j); c.scale(1, Math.cos(t * (6 + 8 * rnd(j + 77)) + j)); c.fillStyle = P[j % 6]; c.fillRect(-24 * u, -15 * u, 48 * u, 30 * u); c.restore(); } }],
};

// ---- 3D word: the engine's still, then the motion measured on the reference
const K = { x: [[0, .3, out3], [.18, 1.12, x => x], [.33, 1.14, io], [.55, 1]], y: [[0, .04, out3], [.18, 1.12, x => x], [.33, 1.14, io], [.55, 1]], r: [[0, 9, out3], [.18, -4, x => x], [.33, -3.5, io], [.55, 0]] };
const at = (k, t) => { for (let i = 0; i < k.length - 1; i++) if (t < k[i + 1][0]) { const u = (t - k[i][0]) / (k[i + 1][0] - k[i][0]); return k[i][1] + (k[i + 1][1] - k[i][1]) * k[i][2](Math.max(0, u)); } return k[k.length - 1][1]; };
async function word(text, pal) {
  const p = PRESETS.palettes[pal], job = Object.assign({}, PRESETS.base, p, { text, width: Math.max(1100, 175 * text.length + 380), duration: 1 / 30, subframes: 1, tracks: [] });
  const i = await img((await T3D.render(job))[0]), c = mk(i.width, i.height), x = c.getContext('2d'); x.drawImage(i, 0, 0);
  const d = x.getImageData(0, 0, c.width, c.height).data; let a = c.width, b = 0; for (let y = 0; y < c.height; y += 3) for (let k = 0; k < c.width; k++) if (d[(y * c.width + k) * 4 + 3] > 230) { if (k < a) a = k; if (k > b) b = k; }
  return { c, w: Math.max(1, b - a) };
}
function drawWord(c, o, t, W, H, top) {
  const V = Math.min(W, H * 9 / 16), s = V * (top ? .6 : .73) / o.w, cy = H * (top ? .155 : .47);
  const one = (x, tt, a) => { const g = s * (1 + .08 * Math.max(0, tt - .55)); x.save(); x.globalAlpha = a * clamp(tt / .04 + .02); x.translate(W / 2, cy); x.rotate(at(K.r, tt) * Math.PI / 180); x.scale(g * at(K.x, tt), g * at(K.y, tt)); x.drawImage(o.c, -o.c.width / 2, -o.c.height / 2); x.restore(); };
  if (t >= .5) return one(c, t, 1);
  const x = tmp('w', W, H); x.globalCompositeOperation = 'lighter'; for (let j = 0; j < 4; j++) one(x, t + j / 240, .25); c.drawImage(x.canvas, 0, 0);
}
// ---- mascot: suit + round photo + shadow or red halo (returned cropped)
const HEAD = [396, 223, 176], PAD = 120;
function mascot(body, photo, zoom, red) {
  const b = mk(body.width, body.height), x = b.getContext('2d'); x.drawImage(body, 0, 0);
  if (photo) { const [cx, cy, r] = HEAD, m = Math.min(photo.width, photo.height) / zoom; x.save(); x.beginPath(); x.arc(cx, cy, r, 0, 7); x.clip(); x.fillStyle = '#fff'; x.fillRect(cx - r, cy - r, 2 * r, 2 * r); x.imageSmoothingQuality = 'high'; x.drawImage(photo, (photo.width - m) / 2, (photo.height - m) / 2, m, m, cx - r, cy - r, 2 * r, 2 * r); x.restore(); }
  const o = mk(b.width + 2 * PAD, b.height + 2 * PAD), y = o.getContext('2d');
  y.shadowColor = 'rgba(6,6,24,.62)'; y.shadowBlur = 22; y.shadowOffsetX = 20; y.shadowOffsetY = 16; y.drawImage(b, PAD, PAD);
  if (red) { y.shadowColor = 'rgb(255,70,20)'; y.shadowOffsetX = y.shadowOffsetY = 0; for (const q of [80, 55, 30]) { y.shadowBlur = q; y.drawImage(b, PAD, PAD); } }
  y.shadowColor = 'transparent'; y.drawImage(b, PAD, PAD); return o;
}
const MASCOT_ZOOM = h => .5 * h / 1108;   // source pixels -> half of the frame height
// ---- one-word subtitle on a full frame
function subtitle(c, text, W, H, y = .58) {
  const u = H / 1920; let z = 72 * u; c.font = `${z}px Montserrat-ExtraBold`; z = Math.min(z, z * W * .88 / c.measureText(text).width); c.font = `${z}px Montserrat-ExtraBold`;
  c.textAlign = 'center'; c.textBaseline = 'middle'; c.lineJoin = 'round'; c.strokeStyle = '#000';
  c.save(); c.filter = `blur(${8 * u}px)`; c.globalAlpha = .8; c.lineWidth = 20 * u; c.strokeText(text, W / 2, H * y); c.restore();
  c.lineWidth = 11 * u; c.strokeText(text, W / 2, H * y + 3 * u); c.strokeText(text, W / 2, H * y); c.fillStyle = '#fff'; c.fillText(text, W / 2, H * y);
}
// ---- keyframes for the selected clip: (duration, W/H) -> [{p, pts}] ; scale and opacity are factors, position in frame fractions
const each = (a, b, n, f) => Array.from({ length: n + 1 }, (_, i) => { const t = a + (b - a) * i / n; return [t, f(t, i / n)]; });
const grow = d => each(0, d, 6, (t, k) => .25 + .75 * out3(k));
const MOVE = {
  poussee: ['Zoom lent avant', null, D => [{ p: 'scale', pts: [[0, 1], [D, 1.1]] }]],
  recul: ['Zoom lent arrière', null, D => [{ p: 'scale', pts: [[0, 1.1], [D, 1]] }]],
  sec: ['Zoom sec', 'impact', (D, r, now) => { const n = Math.min(Math.max(.04, now), Math.max(.04, D - .3)); return [{ p: 'scale', pts: [[0, 1], [n, 1], ...each(n + .03, n + .16, 4, (t, k) => 1 + .18 * out3(k)), [D, 1.22]] }]; }],
  secousse: ['Secousse', 'impact', (D, r, now) => { const n = Math.min(Math.max(0, now), Math.max(0, D - .4)), q = Math.min(.4, D - n); return [{ p: 'pos', pts: each(n, n + q, 12, (t, k) => k == 1 ? [0, 0] : [(rnd(k * 31) - .5) * .05 * (1 - k), (rnd(k * 57 + 3) - .5) * .05 * r * (1 - k)]) }, { p: 'scale', pts: [[n, 1.06], [n + q, 1]] }]; }],
  pop: ['Apparition pop', 'pop', () => [{ p: 'scale', pts: grow(.25) }]],
  rebond: ['Apparition rebond', 'pop', () => [{ p: 'scale', pts: [[0, .2], [.12, 1.14], [.2, .95], [.28, 1.03], [.36, 1]] }]],
  monte: ['Entrée par le bas', 'whoosh', () => [{ p: 'pos', pts: each(0, .45, 9, (t, k) => [0, 1 - out3(k)]) }]],
  gauche: ['Entrée par la gauche', 'whoosh', () => [{ p: 'pos', pts: each(0, .4, 8, (t, k) => [out3(k) - 1, 0]) }]],
  droite: ['Entrée par la droite', 'whoosh', () => [{ p: 'pos', pts: each(0, .4, 8, (t, k) => [1 - out3(k), 0]) }]],
  flotte: ['Flottement', null, D => [{ p: 'pos', pts: each(0, D, Math.max(4, Math.round(D * 6)), t => [0, .004 * Math.sin(t * 2.2)]) }]],
  balance: ['Balancement', null, D => [{ p: 'rot', pts: each(0, D, Math.max(4, Math.round(D * 6)), t => 2.5 * Math.sin(t * 4)) }]],
  sortie: ['Sortie pop', 'pop', D => { const q = Math.min(.2, D / 2); return [{ p: 'scale', pts: [[0, 1], ...each(D - q, D - .001, 5, (t, k) => 1 - .98 * k ** 3)] }]; }],
};
return { mk, img, clamp, out3, TR, SHOT, OV, MOVE, grow, word, drawWord, mascot, MASCOT_ZOOM, subtitle };
})();
