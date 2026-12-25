// Animated emojis: files hold webp frames end to end, the bank gives their lengths. Extends Draw.
(() => {
const FACE = 750, mk = Draw.mk;
// v = {len: bytes of each picture, idx: picture shown at each step, fps} ; px = size wanted ; gives {fps, idx, pics}
async function emojiLoad(v, u8, px, tick) {
  if (v.type) return own(v, u8, px); const out = []; let o = 0;
  for (const [i, n] of v.len.entries()) { const b = await createImageBitmap(new Blob([u8.subarray(o, o + n)], { type: 'image/webp' })), c = mk(px, px), x = c.getContext('2d'); o += n; x.imageSmoothingQuality = 'high'; x.drawImage(b, 0, 0, px, px); b.close(); out.push(c); if (tick && i % 12 == 0) await tick(i / v.len.length); }
  return { fps: v.fps, idx: v.idx, pics: out };
}
// a GIF, WebP or PNG of the user: frames with their own lengths, put on a 25 per second grid, centred on a square
async function own(v, u8, px) {
  if (typeof ImageDecoder == 'undefined') throw Error('Ta version de Premiere est trop ancienne pour lire ces fichiers animés.');
  const d = new ImageDecoder({ data: u8, type: v.type }); await d.tracks.ready; await d.completed; const n = d.tracks.selectedTrack.frameCount, pics = [], idx = []; let t = 0;
  for (let i = 0; i < n && i < 400; i++) { const f = (await d.decode({ frameIndex: i })).image, w = f.displayWidth, h = f.displayHeight, k = px / Math.max(w, h), c = mk(px, px), x = c.getContext('2d'); x.imageSmoothingQuality = 'high'; x.drawImage(f, (px - w * k) / 2, (px - h * k) / 2, w * k, h * k); t += (f.duration || 40000) / 1e6; f.close(); pics.push(c); while (idx.length < Math.round(t * 25)) idx.push(i); }
  d.close(); if (!idx.length) idx.push(0); return { fps: 25, idx, pics };
}
const emojiAt = (E, t) => E.pics[E.idx[((Math.floor(t * E.fps + 1e-4) % E.idx.length) + E.idx.length) % E.idx.length]];
// way in and way out, as keyframes that stay editable in Premiere
function emojiKeys(how, D, out) {
  const s = how == 'pop' ? [[0, .05], [.1, 1.18], [.18, .94], [.25, 1]] : how == 'monte' ? [[0, 1]] : [[0, 1]], K = [], o = Math.min(.16, D / 4);
  if (out) { while (s.length > 1 && s[s.length - 1][0] > D - o - .02) s.pop(); s.push([D - o, s[s.length - 1][1]], [D - .034, .02]); }
  if (s.length > 1) K.push({ p: 'scale', pts: s }); if (how == 'monte') K.push({ p: 'pos', pts: [[0, [0, .75]], [.16, [0, -.035]], [.25, [0, .01]], [.32, [0, 0]]] }); return K;
}
const rnd = i => { const v = Math.sin(i * 127.1 + 311.7) * 43758.5453; return v - Math.floor(v); };
// many at once: they fall (pluie) or go up like the hearts of a live (monte). All are gone at the end.
function emojiCrowd(c, E, t, D, W, H, up, share, speed) {
  const N = Math.round(8 * Math.max(1, D)), base = share * H * .24;
  for (let j = 0; j < N; j++) {
    const T = Math.min(.6 * D, 1.4 + .8 * rnd(j + 40)), t0 = (D - T) * j / Math.max(1, N - 1), u = (t - t0) / T; if (u <= 0 || u >= 1) continue;
    const s = base * (.7 + .6 * rnd(j + 7)), x = (.06 + .88 * ((j * .618 + .2) % 1)) * W + (up ? .04 * W * Math.sin(u * 7 + j) : 0), y = up ? H + s / 2 - (H + s) * u : -s / 2 + (H + s) * (u * .7 + u * u * .3);
    c.save(); c.globalAlpha = up ? Math.min(1, (1 - u) / .25) : 1; c.translate(x, y); c.rotate((up ? .18 : .5) * Math.sin(u * 5 + j * 2)); c.drawImage(emojiAt(E, t * speed + j * .37), -s / 2, -s / 2, s, s); c.restore();
  }
}
Object.assign(Draw, { emojiLoad, emojiAt, emojiKeys, emojiCrowd, FACE });
})();
