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
  flash: ['Flash blanc', .3, 'flash_photo', (c, A, B, k, W, H) => { put(c, k < .2 ? A : B, W, H); white(c, k < .2 ? k * 5 : 1 - out3((k - .2) / .8), W, H); }],
  glitch: ['Glitch RGB', .3, 'glitch', (c, A, B, k, W, H, f) => { const n = Math.round(k / f), a = 1 - Math.abs(2 * k - 1) * .75, i = k < .45 ? A : B, x = tmp('gl', W, H); rgb(x, i, W, H, W * .035 * a * (rnd(n) > .5 ? 1 : -1)); c.drawImage(x.canvas, 0, 0); for (let j = 0; j < 7; j++) { const y = Math.floor(rnd(n * 9 + j) * H * .92), h = Math.ceil((.02 + .06 * rnd(n + j * 3)) * H); c.drawImage(x.canvas, 0, y, W, h, (rnd(n * 5 + j) - .5) * W * .35 * a, y, W, h); } }],
  iris: ['Cercle qui s\'ouvre', .45, 'pop', (c, A, B, k, W, H) => { put(c, A, W, H); const r = Math.hypot(W, H) / 2 * out3(k); c.save(); c.beginPath(); c.arc(W / 2, H / 2, r, 0, 7); c.clip(); put(c, B, W, H, 1.12 - .12 * out3(k)); c.restore(); c.strokeStyle = '#fff'; c.lineWidth = 16 * H / 1920 * (1 - k); c.beginPath(); c.arc(W / 2, H / 2, r, 0, 7); c.stroke(); }],
  slices: ['Bandes', .5, 'whoosh', (c, A, B, k, W, H) => { put(c, A, W, H); const n = 6, h = H / n; for (let j = 0; j < n; j++) { const e = 1 - out3((k - j * .06) / .7); c.save(); c.beginPath(); c.rect(0, Math.floor(j * h), W, Math.ceil(h) + 1); c.clip(); put(c, B, W, H, 1, (j % 2 ? 1 : -1) * W * e); c.restore(); } }],
  drop: ['Chute avec choc', .5, 'impact', (c, A, B, k, W, H) => { const q = k / .45, y = k < .45 ? -H * (1 - q * q) : 0, s = k < .45 ? 0 : (1 - (k - .45) / .55); put(c, A, W, H); put(c, B, W, H, 1 + .05 * s * Math.abs(Math.cos(k * 26)), 0, y + 26 * H / 1920 * s * Math.sin(k * 40)); }],
};
// effects that redraw the current image: [label, seconds, sound, draw(ctx, A, k, W, H, frame)]
const SHOT = {
  punch: ['Zoom punch flouté', .14, 'zoom_flash', (c, A, k, W, H) => { const e = Math.sin(Math.PI * clamp(k + .2)); blurred(c, A, W, H, 1 + .08 * e, 9 * e * H / 1920); }],
  reveal: ['Révélation pixel', .7, 'glitch', (c, A, k, W, H) => mosaic(c, A, W, H, 1 + 60 * (1 - out3(k)) * H / 1920)],
  impact: ['Impact RGB', .35, 'impact', (c, A, k, W, H, f) => { const e = (1 - k) ** 2, n = Math.round(k / f); rgb(c, A, W, H, W * .02 * e, 1 + .06 * e, (rnd(n) - .5) * W * .05 * e, (rnd(n + 50) - .5) * W * .05 * e); }],
  freeze: ['Arrêt sur image', .9, 'click', (c, A, k, W, H) => { c.save(); c.filter = 'grayscale(1) contrast(1.15)'; put(c, A, W, H, 1.02 + .06 * out3(k)); c.restore(); white(c, .9 * (1 - out3(k * 4)), W, H); }],
};
const stroke = (c, col, w, f) => { c.lineCap = c.lineJoin = 'round'; for (const [s, l] of [['rgba(0,0,0,.35)', w * 1.25], [col, w]]) { c.save(); if (s != col) c.translate(w * .15, w * .25); c.strokeStyle = s; c.lineWidth = l; c.beginPath(); f(); c.stroke(); c.restore(); } };
const mid = (c, W, H, f) => { c.save(); c.translate(W / 2, H / 2); c.scale(H / 1920, H / 1920); f(); c.restore(); };
const pop = k => k < 1 ? 2.4 - 1.4 * out3(k) : 1, flashc = (col, a) => (c, t, W, H) => { c.fillStyle = `rgba(${col},${a * (1 - out3(t / (a < .8 ? .5 : .3)))})`; c.fillRect(0, 0, W, H); };
// effects on a transparent image: [label, seconds, sound, draw(ctx, t seconds, W, H, duration)]
const OV = {
  flash_vert: ['Flash vert', .5, 'valide', flashc('92,255,92', .45)],
  flash_blanc: ['Flash blanc', .3, 'flash_photo', flashc('255,255,255', .9)],
  flash_rouge: ['Flash rouge', .5, 'alerte', flashc('255,40,30', .55)],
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
// ---- captions. A style: font, size (px at 1920), casse min|maj|normal, fill, stroke/strokeCol, depth (3D), box, glow, grad, key (one coloured word), y, mode, anim
const FONTS = { 'Montserrat-ExtraBold': 'Montserrat', 'Montserrat-Black': 'Montserrat gras', 'FredokaOne-Regular': 'Fredoka rond', 'Anton-Regular': 'Anton affiche', 'Fredoka-SemiBold': 'Fredoka fin' };
const STYLES = {
  iphone: { nom: 'iPhone', font: 'Montserrat-ExtraBold', size: 72, casse: 'min', fill: '#ffffff', stroke: 5.5, strokeCol: '#000000', ombre: 1, y: .58, mode: '1', anim: 'pop' },
  simple: { nom: 'Blanc simple', font: 'Montserrat-ExtraBold', size: 66, casse: 'maj', fill: '#ffffff', stroke: 0, strokeCol: '#000000', ombre: 1, depth: 5, y: .5, mode: '2', anim: 'aucune' },
  metiers: { nom: 'Métiers rares', font: 'Montserrat-ExtraBold', size: 84, casse: 'maj', fill: '#ffffff', stroke: 10, strokeCol: '#000000', ombre: 1, key: 1, y: .78, mode: '2', anim: 'pop' },
  carton: { nom: 'Carton blanc', font: 'Montserrat-ExtraBold', size: 58, casse: 'normal', fill: '#0b0b0b', stroke: 0, strokeCol: '#000000', box: '#ffffff', y: .72, mode: 'p', anim: 'pop' },
  noir: { nom: 'Carton noir', font: 'Montserrat-ExtraBold', size: 56, casse: 'normal', fill: '#ffffff', stroke: 0, strokeCol: '#000000', box: 'rgba(0,0,0,.72)', y: .72, mode: 'p', anim: 'fondu' },
  affiche: { nom: 'Affiche', font: 'Anton-Regular', size: 128, casse: 'maj', fill: '#ffffff', stroke: 7, strokeCol: '#000000', ombre: 1, y: .66, mode: '2', anim: 'rebond' },
  bulle: { nom: 'Rond cartoon', font: 'FredokaOne-Regular', size: 92, casse: 'normal', fill: '#ffffff', stroke: 15, strokeCol: '#17319c', ombre: 1, y: .62, mode: '2', anim: 'rebond' },
  neon: { nom: 'Néon bleu', font: 'FredokaOne-Regular', size: 86, casse: 'maj', fill: '#f2fbff', stroke: 0, strokeCol: '#000000', glow: '#1f8bff', y: .6, mode: '2', anim: 'pop' },
  or: { nom: 'Or', font: 'Montserrat-Black', size: 82, casse: 'maj', fill: '#ffffff', grad: ['#fff3b8', '#ffc93c', '#c98200'], stroke: 7, strokeCol: '#2a1700', ombre: 1, y: .62, mode: '2', anim: 'pop' },
  film: { nom: 'Film discret', font: 'Fredoka-SemiBold', size: 54, casse: 'normal', fill: '#ffffff', stroke: 0, strokeCol: '#000000', ombre: 2, y: .82, mode: 'p', anim: 'fondu' },
};
const KEYCOL = ['#ffd400', '#39e75f', '#ff3ea5', '#2fd9ff'];
const ANIM = {   // [label, keyframes(H)] ; same units as MOVE
  aucune: ['Aucune', null], pop: ['Pop', () => [{ p: 'scale', pts: [[0, .72], [.0334, .9], [.1, 1]] }]], rebond: ['Rebond', () => [{ p: 'scale', pts: [[0, .6], [.07, 1.12], [.13, .97], [.18, 1]] }]],
  fondu: ['Fondu', () => [{ p: 'opacity', pts: [[0, 0], [.12, 1]] }]], monte: ['Montée', () => [{ p: 'opacity', pts: [[0, 0], [.1, 1]] }, { p: 'pos', pts: [[0, [0, .018]], [.05, [0, .005]], [.12, [0, 0]]] }]],
};
const casse = (t, c) => c == 'maj' ? t.toUpperCase() : c == 'min' ? t.toLowerCase() : t;
const round = (c, x, y, w, h, r) => { c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r); c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath(); };
// one caption on its own small canvas, centred on the place it must take. n = its number (colour of the strong word)
function caption(text, S, W, H, n = 0) {
  const u = H / 1920, ws = text.split(' '), k = S.key ? Txt.keyWord(ws) : -1, m = tmp('m', 8, 8), max = W * .88 - (S.box ? 70 * u : 0); let z = S.size * u, lines = [ws.map((_, i) => i)]; const T = ws.map(w => casse(w, S.casse));
  const setF = () => { m.font = `${z}px ${S.font}`; }, wd = l => m.measureText(l.map(i => T[i]).join(' ')).width; setF();
  if (wd(lines[0]) > max && ws.length > 2) { let best = null; for (let i = 1; i < ws.length; i++) { const a = lines[0].slice(0, i), b = lines[0].slice(i), q = Math.max(wd(a), wd(b)); if (!best || q < best.q) best = { q, l: [a, b] }; } lines = best.l; }
  const big = Math.max(...lines.map(wd)); if (big > max) { z *= max / big; setF(); }
  const sp = m.measureText(' ').width, lh = z * 1.16, tw = Math.max(...lines.map(wd)), P = Math.ceil((S.glow ? 90 : S.box ? 60 : 44) * u + S.stroke * u * 2), cw = Math.ceil(tw + 2 * P), ch = Math.ceil(lh * lines.length + 2 * P), o = mk(cw, ch), c = o.getContext('2d');
  c.font = `${z}px ${S.font}`; c.textAlign = 'left'; c.textBaseline = 'middle'; c.lineJoin = 'round';
  const pos = []; lines.forEach((l, li) => { let x = (cw - wd(l)) / 2; const y = P + lh * (li + .5) + z * .03; for (const i of l) { pos.push([T[i], x, y, i]); x += m.measureText(T[i]).width + sp; } });
  const all = f => pos.forEach(p => f(p[0], p[1], p[2], p[3]));
  if (S.box) { c.save(); c.shadowColor = 'rgba(0,0,0,.4)'; c.shadowBlur = 14 * u; c.shadowOffsetY = 5 * u; c.fillStyle = S.box; round(c, P - 34 * u, P - 16 * u, tw + 68 * u, lh * lines.length + 32 * u, 26 * u); c.fill(); c.restore(); }
  if (S.ombre) { c.save(); c.shadowColor = `rgba(0,0,0,${S.ombre > 1 ? .95 : .6})`; c.shadowBlur = (S.ombre > 1 ? 16 : 14) * u; c.shadowOffsetX = 3 * u; c.shadowOffsetY = 6 * u; c.lineWidth = Math.max(3 * u, S.stroke * 2 * u); c.strokeStyle = S.strokeCol; for (let i = 0; i < S.ombre; i++) { if (S.stroke) all((t, x, y) => c.strokeText(t, x, y)); else all((t, x, y) => c.fillText(t, x, y)); } c.restore(); }
  if (S.glow) { c.save(); c.shadowColor = S.glow; for (const b of [60, 30, 12]) { c.shadowBlur = b * u; c.fillStyle = S.glow; all((t, x, y) => c.fillText(t, x, y)); } c.restore(); }
  if (S.depth) { const D = S.depth; c.lineWidth = 4 * u; c.strokeStyle = 'rgb(24,25,29)'; for (let d = 0; d <= D; d++) all((t, x, y) => c.strokeText(t, x + d * .6 * u, y + d * u)); for (let d = D; d > 0; d--) { const g = 118 - 11 * d; c.fillStyle = `rgb(${g},${g + 1},${g + 5})`; all((t, x, y) => c.fillText(t, x + d * .6 * u, y + d * u)); } }
  if (S.stroke) { c.lineWidth = S.stroke * 2 * u; c.strokeStyle = S.strokeCol; all((t, x, y) => c.strokeText(t, x, y)); }
  all((t, x, y, i) => { if (S.grad) { const g = c.createLinearGradient(0, y - z * .42, 0, y + z * .42); S.grad.forEach((q, j) => g.addColorStop(j / (S.grad.length - 1), q)); c.fillStyle = g; } else c.fillStyle = S.fill; if (i == k) c.fillStyle = KEYCOL[n % 4]; c.fillText(t, x, y); }); return o;
}
// ---- hook banner: rounded box, one or two lines, the emojis of the computer
const BAN = { blanc: ['#ffffff', '#000000'], noir: ['#101010', '#ffffff'], rouge: ['#e8161e', '#ffffff'], jaune: ['#ffd400', '#000000'] };
function banner(lines, col, W, H) {
  const u = H / 1920, m = tmp('m', 8, 8), F = '"Montserrat-ExtraBold","Apple Color Emoji","Segoe UI Emoji","Noto Color Emoji",sans-serif'; let z = 64 * u; m.font = `${z}px ${F}`; const w0 = Math.max(...lines.map(l => m.measureText(l).width)); if (w0 > W * .86) { z *= W * .86 / w0; m.font = `${z}px ${F}`; }
  const tw = Math.max(...lines.map(l => m.measureText(l).width)), lh = z * 1.22, P = 26 * u, o = mk(Math.ceil(tw + 60 * u + 2 * P), Math.ceil(lh * lines.length + 32 * u + 2 * P)), c = o.getContext('2d');
  c.save(); c.shadowColor = 'rgba(0,0,0,.42)'; c.shadowBlur = 13 * u; c.shadowOffsetY = 4 * u; c.fillStyle = BAN[col][0]; round(c, P, P, tw + 60 * u, lh * lines.length + 32 * u, 26 * u); c.fill(); c.restore();
  c.font = `${z}px ${F}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = BAN[col][1]; lines.forEach((l, i) => c.fillText(l, o.width / 2, P + 16 * u + lh * (i + .5) + z * .03)); return o;
}
// ---- effects with a target: the circle goes round the point, the tip of the arrow touches it
const AIM = new Set(['cercle', 'fleche', 'croix', 'coche']);
function aim(c, id, t, W, H, D, x = .5, y = .5, z = 1) { c.save(); if (AIM.has(id)) { c.translate(x * W, y * H); if (id == 'fleche') { c.scale(x < .4 ? -z : z, z); c.translate(-99 * H / 1920, -68 * H / 1920); } else c.scale(z, z); c.translate(-W / 2, -H / 2); } OV[id][3](c, t, W, H, D); c.restore(); }
// ---- cards. Each returns a canvas to centre at the given height
const XB = '"Montserrat-ExtraBold","Apple Color Emoji","Segoe UI Emoji","Noto Color Emoji",sans-serif', fit = (c, t, max, z, f = XB) => { do c.font = `${z}px ${f}`; while (c.measureText(t).width > max && (z -= 1) > 8); return z; };
const plate = (w, h, u, r, col) => { const P = 50 * u, o = mk(Math.ceil(w + 2 * P), Math.ceil(h + 2 * P)), c = o.getContext('2d'); c.save(); c.shadowColor = 'rgba(0,0,0,.45)'; c.shadowBlur = 34 * u; c.shadowOffsetY = 12 * u; c.fillStyle = col; round(c, P, P, w, h, r * u); c.fill(); c.restore(); c.translate(P, P); c.textAlign = 'center'; c.textBaseline = 'middle'; return [o, c]; };
const BLUE = '#2360fb', GOLD = ['#fff0a8', '#ffc62e', '#b87700'], gold = (c, y, z) => { const g = c.createLinearGradient(0, y - z * .45, 0, y + z * .45); GOLD.forEach((k, i) => g.addColorStop(i / 2, k)); return g; };
const CARD = {
  produit: ['Fiche produit', .43, 'pop', (d, W, H) => {
    const u = H / 1920, w = 760 * u, ph = d.img ? 620 * u : 0, h = ph + (d.price ? 300 : 180) * u, [o, c] = plate(w, h, u, 46, '#ffffff');
    if (d.img) { const m = 40 * u, k = Math.min((w - 2 * m) / d.img.width, (ph - m) / d.img.height); c.save(); round(c, m, m, w - 2 * m, ph - m, 26 * u); c.clip(); c.drawImage(d.img, w / 2 - d.img.width * k / 2, m + (ph - m - d.img.height * k) / 2, d.img.width * k, d.img.height * k); c.restore(); }
    c.fillStyle = '#0b0b0b'; fit(c, d.name, w - 80 * u, 68 * u); c.fillText(d.name, w / 2, ph + 92 * u);
    if (d.price) { fit(c, d.price, w - 160 * u, 64 * u); const pw = c.measureText(d.price).width + 76 * u; c.fillStyle = '#12b84a'; round(c, w / 2 - pw / 2, ph + 158 * u, pw, 96 * u, 48 * u); c.fill(); c.fillStyle = '#fff'; c.fillText(d.price, w / 2, ph + 208 * u); }
    if (d.rank) { c.font = `${76 * u}px ${XB}`; c.fillStyle = BLUE; c.beginPath(); c.arc(36 * u, 36 * u, 74 * u, 0, 7); c.fill(); c.lineWidth = 9 * u; c.strokeStyle = '#fff'; c.stroke(); c.fillStyle = '#fff'; c.fillText(d.rank, 36 * u, 39 * u); } return o; }],
  stat: ['Chiffre or', .3, 'ding', (d, W, H) => {
    const u = H / 1920, m = tmp('m', 8, 8), z = fit(m, d.value, W * .8, 230 * u, '"Montserrat-Black",sans-serif'), vw = m.measureText(d.value).width, l = d.label.toUpperCase(), y = fit(m, l, W * .8, 62 * u), w = Math.max(vw, m.measureText(l).width) + 60 * u, h = z * 1.05 + (l ? y * 1.5 : 0), o = mk(Math.ceil(w + 60 * u), Math.ceil(h + 60 * u)), c = o.getContext('2d');
    c.translate(o.width / 2, 30 * u); c.textAlign = 'center'; c.textBaseline = 'middle'; c.lineJoin = 'round'; c.shadowColor = 'rgba(0,0,0,.55)'; c.shadowBlur = 20 * u; c.shadowOffsetY = 8 * u; const put = (t, Y, Z, f, fill) => { c.font = `${Z}px ${f}`; c.lineWidth = Math.max(8 * u, Z * .1); c.strokeStyle = '#140d00'; c.strokeText(t, 0, Y); const s = c.shadowColor; c.shadowColor = 'transparent'; c.fillStyle = fill; c.fillText(t, 0, Y); c.shadowColor = s; };
    put(d.value, z * .54, z, '"Montserrat-Black",sans-serif', gold(c, z * .52, z)); if (l) put(l, z * 1.05 + y * .7, y, XB, '#fff'); return o; }],
  top: ['Classement', .32, 'pop', (d, W, H) => {
    const u = H / 1920, n = d.rows.length, w = 820 * u, rh = 122 * u, hd = d.title ? 126 * u : 26 * u, h = hd + n * rh + 18 * u, [o, c] = plate(w, h, u, 40, 'rgba(12,14,24,.93)');
    if (d.title) { fit(c, d.title, w - 80 * u, 60 * u); c.fillStyle = '#fff'; c.fillText(d.title, w / 2, 70 * u); }
    d.rows.forEach((t, i) => { const on = i >= n - d.shown, y = hd + rh * (i + .5), now = i == n - d.shown; c.fillStyle = now ? BLUE : 'rgba(255,255,255,.09)'; round(c, 28 * u, y - rh * .44, w - 56 * u, rh * .88, 26 * u); c.fill(); c.font = `${58 * u}px ${XB}`; c.fillStyle = on ? gold(c, y, 58 * u) : '#9aa0b4'; c.fillText(i + 1, 92 * u, y + 3 * u); c.textAlign = 'left'; const s = on ? t : '? ? ?'; fit(c, s, w - 210 * u, 54 * u); c.fillStyle = on ? '#fff' : '#9aa0b4'; c.fillText(s, 158 * u, y + 3 * u); c.textAlign = 'center'; }); return o; }],
  etiquette: ['Étiquette', .065, '', (d, W, H) => { const u = H / 1920, m = tmp('m', 8, 8), z = fit(m, d.tag, W * .7, 34 * u), w = m.measureText(d.tag).width + 48 * u, h = z * 1.9, [o, c] = plate(w, h, u, 14, 'rgba(0,0,0,.72)'); c.font = `${z}px ${XB}`; c.fillStyle = '#fff'; c.fillText(d.tag, w / 2, h / 2 + z * .04); return o; }],
};
const RISE = [{ p: 'pos', pts: [[0, [0, .5]], [.1, [0, .16]], [.2, [0, .03]], [.32, [0, 0]]] }];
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
return { mk, img, clamp, out3, TR, SHOT, OV, MOVE, grow, word, drawWord, mascot, MASCOT_ZOOM, STYLES, FONTS, ANIM, BAN, caption, banner, aim, AIM, CARD, RISE };
})();
