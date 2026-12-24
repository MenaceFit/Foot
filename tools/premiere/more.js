// Object chains (one picture opens over the other, as in the reference) and the asset library. Extends Draw.
(() => {
const { mk, clamp, out3 } = Draw, rnd = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const lerp = (K, t) => { if (t <= K[0][0]) return K[0][1]; for (let i = 1; i < K.length; i++) if (t < K[i][0]) return K[i - 1][1] + (K[i][1] - K[i - 1][1]) * (t - K[i - 1][0]) / (K[i][0] - K[i - 1][0]); return K[K.length - 1][1]; };
const box = (c, x, y, w, h, r) => { c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r); c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath(); };
const pool = {}, tmp = (n, w, h) => { let c = pool[n]; if (!c || c.width != w || c.height != h) c = pool[n] = mk(w, h); const x = c.getContext('2d'); x.setTransform(1, 0, 0, 1, 0, 0); x.globalAlpha = 1; x.globalCompositeOperation = 'source-over'; x.filter = 'none'; x.clearRect(0, 0, w, h); return x; };

// ---- a picture ready to be chained: empty edges cut, corners rounded when it has no transparency, soft shadow. {c, w, h} at 1920 px high
function object(im) {
  const k0 = Math.min(1, 1600 / Math.max(im.width, im.height)), a = mk(Math.max(1, Math.round(im.width * k0)), Math.max(1, Math.round(im.height * k0))), x = a.getContext('2d'); x.imageSmoothingQuality = 'high'; x.drawImage(im, 0, 0, a.width, a.height);
  const d = x.getImageData(0, 0, a.width, a.height).data; let l = a.width, r = -1, t = a.height, b = -1, holes = 0; for (let j = 0; j < a.height; j++) for (let i = 0; i < a.width; i++) if (d[(j * a.width + i) * 4 + 3] > 20) { if (i < l) l = i; if (i > r) r = i; if (j < t) t = j; b = j; } else holes++;
  if (r < 0) throw Error('Cette image est vide.'); const w0 = r - l + 1, h0 = b - t + 1, k = Math.min(720 / w0, 690 / h0), w = Math.round(w0 * k), h = Math.round(h0 * k), P = 90, o = mk(w + 2 * P, h + 2 * P), c = o.getContext('2d'), p = mk(w, h), y = p.getContext('2d');
  y.imageSmoothingQuality = 'high'; if (holes < a.width * a.height * .002) { box(y, 0, 0, w, h, 38); y.clip(); } y.drawImage(a, l, t, w0, h0, 0, 0, w, h);
  c.shadowColor = 'rgba(0,0,20,.5)'; c.shadowBlur = 42; c.shadowOffsetX = 10; c.shadowOffsetY = 14; c.drawImage(p, P, P); c.shadowColor = 'transparent'; c.drawImage(p, P, P); return { c: o, w, h };
}
// widths, heights and settling read frame by frame on the reference (30 fps)
const SX = [[0, .06], [.033, .2], [.067, .55], [.1, .88], [.133, .97], [.167, 1]], SY = [[0, .62], [.033, .72], [.067, .84], [.1, .97], [.133, 1]];
const rest = (u, i, o) => ({ s: 1 + (o.pose ? .24 * Math.exp(-Math.max(0, u) / .3) : 0), r: (1.6 * Math.sin(u * 2.2 + i * 1.7)) * Math.PI / 180 });
const put = (c, O, W, H, o, s, r, sx = 1, sy = 1, dx = 0, dy = 0) => { const k = H / 1920 * o.size * s; c.save(); c.translate(o.x * W + dx, o.y * H + dy); c.rotate(r); c.scale(k * sx, k * sy); c.drawImage(O.c, -O.c.width / 2, -O.c.height / 2); c.restore(); };
function shred(c, O, W, H, o, s, r, a, n) {      // horizontal bands pushed sideways, colour fringes, some bands missing
  const x = tmp('sh', W, H); put(x, O, W, H, o, s, r); const u = H / 1920, hh = O.h * o.size * s * u * .56, y0 = Math.max(0, Math.floor(o.y * H - hh)), y1 = Math.min(H, Math.ceil(o.y * H + hh)), w = O.w * o.size * s * u;
  x.globalCompositeOperation = 'source-atop'; x.fillStyle = `rgba(255,255,255,${.35 * a})`; x.fillRect(0, 0, W, H);
  const tint = (n, col) => { const q = tmp(n, W, H); q.drawImage(x.canvas, 0, 0); q.globalCompositeOperation = 'source-atop'; q.fillStyle = col; q.fillRect(0, 0, W, H); return q.canvas; }, A = tint('sa', 'rgba(0,240,255,.85)'), B = tint('sb', 'rgba(255,0,90,.85)');
  for (let y = y0, j = 0; y < y1; j++) { const h = Math.min(y1 - y, Math.max(2, Math.round((10 + 58 * rnd(n * 13 + j)) * u))), d = (rnd(n * 7 + j * 3) - .5) * w * .62 * a, f = w * .035 * a; if (rnd(n * 5 + j * 11) > .16 * a) for (const [i, e] of [[A, d - f], [B, d + f], [x.canvas, d]]) c.drawImage(i, 0, y, W, h, e, y, W, h); y += h; }
}
// id: [label, sound, seconds the old one stays, draw(ctx, new, old|null, u, i, W, H, opts, frame number)]
const CHAIN = {
  ouverture: ['Ouverture', 'ouverture', .1, (c, N, O, u, i, W, H, o, n, uo) => { if (O && u < .1) { const q = rest(uo, i - 1, o); put(c, O, W, H, o, q.s, q.r); } const q = rest(u, i, o); put(c, N, W, H, o, q.s, q.r, lerp(SX, u), lerp(SY, u)); }],
  glitch: ['Glitch', 'bascule', 0, (c, N, O, u, i, W, H, o, n) => { const q = rest(u, i, Object.assign({}, o, { pose: false })); u < .15 ? shred(c, N, W, H, o, q.s, q.r, 1 - u / .17, n) : put(c, N, W, H, o, q.s, q.r); }],
  chute: ['Chute', 'couverture', .5, (c, N, O, u, i, W, H, o, n, uo) => { const e = Math.exp(-u / .135), q = rest(u, i, { pose: false }); if (O && u < .5) { const p = rest(uo, i - 1, { pose: false }); put(c, O, W, H, o, p.s, p.r, 1, 1, 0, H * 1.1 * (1 - e)); } put(c, N, W, H, o, q.s, q.r, 1, 1, 0, -.78 * H * e); }],
  zoom: ['Zoom flash', 'zoom_flash', 0, (c, N, O, u, i, W, H, o) => { const w = clamp(1 - u / .16), q = rest(u, i, { pose: false }), x = tmp('zf', W, H); if (w > .02) x.filter = `blur(${(16 * w * H / 1920).toFixed(1)}px)`; put(x, N, W, H, o, q.s * (1 + .12 * w), q.r); x.filter = 'none'; x.globalCompositeOperation = 'source-atop'; x.fillStyle = `rgba(255,255,255,${.7 * w})`; x.fillRect(0, 0, W, H); c.drawImage(x.canvas, 0, 0); }],
};
// one frame of the chain. T = start of each object, o = {size, x, y, pose}
function chain(c, id, L, T, t, W, H, o, fps = 30) {
  let i = 0; while (i + 1 < T.length && t >= T[i + 1] - 1e-6) i++; const draw = (x, tt) => { const u = tt - T[i], O = i ? L[i - 1] : null, n = Math.round(tt * fps);
    if (id == 'glitch' && i + 1 < T.length && T[i + 1] - tt < .1) { const q = rest(u, i, { pose: false }); return shred(x, L[i], W, H, o, q.s, q.r, 1 - (T[i + 1] - tt) / .13, n); }
    CHAIN[id][3](x, L[i], O, u, i, W, H, o, n, O ? tt - T[i - 1] : 0); };
  if (id == 'ouverture' && t - T[i] < .13) { const x = tmp('mb', W, H); x.globalCompositeOperation = 'lighter'; for (let j = 0; j < 4; j++) { const y = tmp('mb2', W, H); draw(y, t + j / 4 / fps * .7); x.globalAlpha = .25; x.drawImage(y.canvas, 0, 0); } c.drawImage(x.canvas, 0, 0); } else draw(c, t);
}
// ---- assets, drawn at any size on a 1000 x 1000 square centred on 0,0
const COL = { blanc: '#ffffff', or: '#ffc62e', bleu: '#2f8bff', vert: '#2bff00', rouge: '#ff1414', violet: '#c03cff' };
const rays = (c, n, w, col) => { const g = c.createRadialGradient(0, 0, 0, 0, 0, 490), a = col.slice(0, 7); g.addColorStop(0, a + 'd0'); g.addColorStop(.55, a + '88'); g.addColorStop(1, a + '00'); c.fillStyle = g; for (let i = 0; i < n; i++) { const t = i * Math.PI * 2 / n; c.beginPath(); c.moveTo(0, 0); c.lineTo(Math.cos(t - w) * 500, Math.sin(t - w) * 500); c.lineTo(Math.cos(t + w) * 500, Math.sin(t + w) * 500); c.fill(); } };
const PIX = {   // # = colour, o = light
  question: ['.#####.', '##...##', '##...##', '....##.', '...##..', '...##..', '.......', '...##..', '...##..'], exclam: ['.###.', '.###.', '.###.', '.###.', '..#..', '..#..', '.....', '.###.', '.###.'],
  coeur: ['.##...##.', '#oo#.####', '#o#######', '#########', '.#######.', '..#####..', '...###...', '....#....'], etoile: ['.....#.....', '.....#.....', '....#o#....', '....#o#....', '###########', '.#oo#####..', '..#o####...', '..######...', '.###..###..', '.#......#..'],
  piece: ['..#####..', '.#oo####.', '#oo#..###', '#o#.#####', '##..#####', '##..#####', '###.#####', '####..###', '.#######.', '..#####..'], couronne: ['#...#...#', '#...#...#', '##.###.##', '###o#####', '#oo######', '#########', '.........', '#########'], main: ['..##......', '..##......', '..##......', '..####....', '..#######.', '#.########', '##########', '.#########', '.#########', '..#######.', '..#######.'],
};
function pixel(c, id, col) {
  const G = PIX[id], w = Math.max(...G.map(r => r.length)), h = G.length, s = 820 / Math.max(w + 2, h + 2), X = -w * s / 2, Y = -h * s / 2, on = (i, j) => (G[j] || '')[i] && G[j][i] != '.', cell = (i, j, f, d = 0) => { c.fillStyle = f; c.fillRect(X + i * s - .5, Y + j * s + d - .5, s + 1, s + 1); };
  for (const d of [s * .55, 0]) for (let j = -1; j <= h; j++) for (let i = -1; i <= w; i++) if ([-1, 0, 1].some(a => [-1, 0, 1].some(b => on(i + a, j + b)))) cell(i, j, '#141418', d);
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) if (on(i, j)) { cell(i, j, col); if (G[j][i] == 'o') cell(i, j, 'rgba(255,255,255,.6)'); else if (!on(i, j + 1)) { c.fillStyle = 'rgba(0,0,0,.22)'; c.fillRect(X + i * s, Y + (j + .6) * s, s + .5, s * .4 + .5); } }
}
const UP = [[-455, 210], [-225, 40], [-40, 200], [150, -50], [290, 30], [390, -60]];
function trend(c, up, col, t) {      // the line draws itself, then breathes
  const P = UP.map(([x, y]) => [x, up ? y : -y]), L = P.slice(1).map((p, i) => Math.hypot(p[0] - P[i][0], p[1] - P[i][1])), all = L.reduce((a, b) => a + b); let left = all * out3(t / .5), e = P[0], a = 0; const Q = [P[0]];
  for (let i = 0; i < L.length && left > 0; i++) { const k = Math.min(1, left / L[i]); e = [P[i][0] + (P[i + 1][0] - P[i][0]) * k, P[i][1] + (P[i + 1][1] - P[i][1]) * k]; a = Math.atan2(P[i + 1][1] - P[i][1], P[i + 1][0] - P[i][0]); Q.push(e); left -= L[i]; }
  c.save(); c.lineJoin = 'round'; c.lineWidth = 46; c.strokeStyle = c.fillStyle = col; const line = () => { c.beginPath(); Q.forEach((p, i) => c[i ? 'lineTo' : 'moveTo'](...p)); c.stroke(); c.save(); c.translate(...e); c.rotate(a); c.beginPath(); c.moveTo(112, 0); c.lineTo(-34, -86); c.lineTo(-34, 86); c.fill(); c.restore(); }; c.shadowColor = col; for (const b of [70 + 22 * Math.sin(t * 7), 34]) { c.shadowBlur = b * c.getTransform().a; line(); } c.restore();
}
const star4 = (c, x, y, r, col) => { c.save(); c.translate(x, y); c.shadowColor = col; c.shadowBlur = r * .5 * c.getTransform().a; c.fillStyle = '#fff'; c.beginPath(); for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4 - Math.PI / 2, q = i % 2 ? r * .16 : r; c[i ? 'lineTo' : 'moveTo'](Math.cos(a) * q, Math.sin(a) * q); } c.closePath(); c.fill(); c.fill(); c.restore(); };
// id: [label, kind, share of the frame height, default colour, sound, draw(ctx, colour, t)] ; kinds: rayon (turns, goes behind), halo (behind), pop, trace (moving drawing)
const AS = {
  hausse: ['Hausse', 'trace', .4, 'vert', 'valide', (c, k, t) => trend(c, true, k, t)], baisse: ['Baisse', 'trace', .4, 'rouge', 'alerte', (c, k, t) => trend(c, false, k, t)],
  rayons: ['Rayons', 'rayon', .85, 'blanc', '', (c, k) => rays(c, 12, .13, k)], rayons_fins: ['Rayons fins', 'rayon', .85, 'blanc', '', (c, k) => rays(c, 20, .105, k)],
  halo: ['Halo', 'halo', .7, 'or', '', (c, k) => { const g = c.createRadialGradient(0, 0, 0, 0, 0, 500); g.addColorStop(0, k + 'e0'); g.addColorStop(.4, k + '70'); g.addColorStop(1, k + '00'); c.fillStyle = g; c.fillRect(-500, -500, 1000, 1000); }],
  question: ['Question', 'pop', .22, 'blanc', 'pop', (c, k) => pixel(c, 'question', k)], exclam: ['Attention', 'pop', .22, 'or', 'pop', (c, k) => pixel(c, 'exclam', k)], coeur: ['Coeur', 'pop', .2, 'rouge', 'pop', (c, k) => pixel(c, 'coeur', k)], etoile: ['Étoile', 'pop', .2, 'or', 'pop', (c, k) => pixel(c, 'etoile', k)],
  piece: ['Pièce', 'pop', .18, 'or', 'billets', (c, k) => pixel(c, 'piece', k)], couronne: ['Couronne', 'pop', .2, 'or', 'brille', (c, k) => pixel(c, 'couronne', k)], main: ['Curseur', 'pop', .16, 'blanc', 'clic_souris', (c, k) => pixel(c, 'main', k)],
  goutte: ['Goutte', 'pop', .3, 'bleu', '', (c, k) => { const p = () => { c.beginPath(); c.moveTo(0, -450); c.bezierCurveTo(40, -230, 250, -20, 250, 190); c.bezierCurveTo(250, 350, 140, 450, 0, 450); c.bezierCurveTo(-140, 450, -250, 350, -250, 190); c.bezierCurveTo(-250, -20, -40, -230, 0, -450); c.closePath(); }; c.save(); p(); c.clip(); let g = c.createRadialGradient(0, 330, 20, 0, 150, 420); g.addColorStop(0, 'rgba(255,255,255,.75)'); g.addColorStop(.45, k + '66'); g.addColorStop(1, k + 'd8'); c.fillStyle = g; c.fillRect(-500, -500, 1000, 1000); p(); c.lineWidth = 34; g = c.createLinearGradient(-250, 0, 250, 0); g.addColorStop(0, 'rgba(255,255,255,.85)'); g.addColorStop(.5, 'rgba(255,255,255,.1)'); g.addColorStop(1, 'rgba(0,0,40,.4)'); c.strokeStyle = g; c.stroke(); c.fillStyle = 'rgba(255,255,255,.95)'; c.beginPath(); c.ellipse(-105, 70, 38, 88, .35, 0, 7); c.fill(); c.beginPath(); c.arc(-138, 215, 22, 0, 7); c.fill(); c.restore(); }],
  etincelles: ['Étincelles', 'pop', .3, 'or', 'brille', (c, k) => { star4(c, 40, 40, 330, k); star4(c, -290, -270, 170, k); star4(c, 300, -330, 120, k); }],
  eclat: ['Éclat', 'pop', .3, 'or', 'pop', (c, k) => { const s = (r, f) => { c.fillStyle = f; c.beginPath(); for (let i = 0; i < 32; i++) { const a = i * Math.PI / 16, q = i % 2 ? r * .8 : r; c[i ? 'lineTo' : 'moveTo'](Math.cos(a) * q, Math.sin(a) * q); } c.closePath(); c.fill(); }; c.save(); c.shadowColor = 'rgba(0,0,0,.4)'; c.shadowBlur = 30 * c.getTransform().a; s(480, '#fff'); c.restore(); s(435, k); }],
  billets: ['Billets', 'pop', .26, 'vert', 'billets', (c) => { for (let i = 0; i < 6; i++) { c.save(); c.translate(120, 400); c.rotate((-62 + i * 17) * Math.PI / 180); c.shadowColor = 'rgba(0,0,0,.35)'; c.shadowBlur = 16 * c.getTransform().a; c.fillStyle = '#dff2d2'; box(c, -115, -720, 230, 560, 14); c.fill(); c.shadowColor = 'transparent'; c.lineWidth = 9; c.strokeStyle = '#3f8f4c'; box(c, -97, -702, 194, 524, 8); c.stroke(); c.fillStyle = '#58a864'; c.beginPath(); c.ellipse(0, -440, 62, 88, 0, 0, 7); c.fill(); c.fillStyle = '#eefbe6'; c.font = '110px Montserrat-Black'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('€', 0, -434); c.restore(); } }],
};
const own = (im, name, kind) => [name, kind, kind == 'rayon' ? .85 : .26, 'blanc', kind == 'rayon' ? '' : 'pop', c => { const k = 960 / Math.max(im.width, im.height); c.imageSmoothingQuality = 'high'; c.drawImage(im, -im.width * k / 2, -im.height * k / 2, im.width * k, im.height * k); }];
// an asset alone on a square canvas of px pixels
function asset(a, col, t, px) { const o = mk(px, px), c = o.getContext('2d'); c.translate(px / 2, px / 2); c.scale(px / 1000, px / 1000); a[5](c, COL[col] || COL.blanc, t); return o; }
const assetKeys = (kind, D, W, H) => { const n = Math.max(4, Math.round(D * 5)), wave = f => Array.from({ length: n + 1 }, (_, i) => [D * i / n, f(D * i / n)]); return kind == 'rayon' ? [{ p: 'rot', pts: [[0, 0], [D, 26 * D]] }, { p: 'scale', pts: [[0, .3], [.1, .85], [.22, 1]] }] : kind == 'halo' ? [{ p: 'scale', pts: [[0, .4], [.12, .9], [.25, 1]] }, { p: 'opacity', pts: [[0, 0], [.15, 1]] }] : [{ p: 'scale', pts: [[0, .2], [.1, 1.13], [.17, .96], [.23, 1]] }, { p: 'rot', pts: wave(t => 3.2 * Math.sin(t * 4)) }]; };
// ---- blur and mosaic over time. id: [label, needs the playhead, points(clip length, playhead in the clip, duration) -> [[t, 0..1]]]
const VEIL = {
  tout: ['Tout le clip', 0, () => [[0, 1]]], debut: ['Devient net au début', 0, (D, r, T) => [[0, 1], [T, 0]]], fin: ['Se cache à la fin', 0, (D, r, T) => [[D - T, 0], [D, 1]]],
  revele: ['Caché, puis révélé', 1, (D, r, T) => [[0, 1], [r, 1], [r + T, 0]]], coup: ['Coup rapide', 1, (D, r, T) => [[r, 0], [r + T * .35, 1], [r + T, 0]]], passage: ['Cacher un passage', 1, (D, r, T) => [[r - .034, 0], [r, 1], [r + T, 1], [r + T + .034, 0]]],
};
const amount = (kind, L, s) => kind == 'blur' ? L * .15 * Math.pow(s, 1.6) : L <= 0 ? 4000 : Math.exp(Math.log(900) + (Math.log(240 * Math.pow(.025, s)) - Math.log(900)) * L);   // s = strength 0..1
// keys kept inside the clip ; the mosaic gets steps in between, its block count is not linear for the eye
function veil(kind, id, s, D, r, T) {
  const P = VEIL[id][2](D, r, T), f = t => lerp(P, t), ts = [0, ...P.map(p => p[0]).filter(t => t > 0 && t < D), D]; if (ts.every(t => f(t) <= 0)) return null; if (ts.every(t => f(t) == f(0))) return [[0, amount(kind, f(0), s)]];
  const out = []; ts.forEach((t, i) => { if (i && t - ts[i - 1] < 1e-4) return; const a = i ? ts[i - 1] : t, n = i && kind == 'pixel' && t - a > .1 && Math.abs(f(t) - f(a)) > .05 ? 6 : 1; for (let j = i ? 1 : n; j <= n; j++) { const u = a + (t - a) * j / n; out.push([u, amount(kind, f(u), s)]); } }); return out;
}
function veiled(c, im, kind, v, W, H) {      // preview
  if (kind == 'blur') { c.filter = v > 1e-4 ? `blur(${v * H * .6}px)` : 'none'; c.drawImage(im, 0, 0, W, H); c.filter = 'none'; return; } if (v >= H) return c.drawImage(im, 0, 0, W, H);
  const h = Math.max(1, Math.round(v)), w = Math.max(1, Math.round(v * W / H)), x = tmp('px', w, h); x.drawImage(im, 0, 0, w, h); c.imageSmoothingEnabled = false; c.drawImage(x.canvas, 0, 0, W, H); c.imageSmoothingEnabled = true;
}
Object.assign(Draw, { VEIL, amount, veil, veiled, lerp, object, CHAIN, chain, AS, COL, asset, own, assetKeys });
})();
