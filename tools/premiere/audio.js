// Loud voice for phones: rumble cut, presence, compression, then gain into a look-ahead limiter until the target LUFS.
const Loud = (() => {
const biq = (x, [b0, b1, b2, a1, a2]) => { const y = new Float32Array(x.length); let x1 = 0, x2 = 0, y1 = 0, y2 = 0; for (let i = 0; i < x.length; i++) { const v = x[i], o = b0 * v + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2; x2 = x1; x1 = v; y2 = y1; y1 = o; y[i] = o; } return y; };
function lufs(ch) {   // ITU-R BS.1770 at 48 kHz, gated
  const k = ch.map(x => biq(biq(x, [1.53512485958697, -2.69169618940638, 1.19839281085285, -1.69065929318241, .73248077421585]), [1, -2, 1, -1.99004745483398, .99007225036621]));
  const B = 19200, S = 4800, P = []; for (let i = 0; i + B <= k[0].length; i += S) { let p = 0; for (const x of k) { let s = 0; for (let j = i; j < i + B; j++) s += x[j] * x[j]; p += s / B; } P.push(p); }
  const L = p => -.691 + 10 * Math.log10(p), mean = a => a.reduce((s, v) => s + v, 0) / a.length, g = P.filter(p => p > 0 && L(p) > -70); if (!g.length) return -70; const r = L(mean(g)) - 10; return L(mean(g.filter(p => L(p) > r)));
}
function limit(ch, gain, ceil) {   // 2 ms look-ahead, 40 ms release
  const n = ch[0].length, A = 96, rel = Math.exp(-1 / (48000 * .04)), need = new Float32Array(n), out = ch.map(() => new Float32Array(n));
  for (let i = 0; i < n; i++) { let m = 0; for (const x of ch) { const v = Math.abs(x[i]) * gain, w = i ? Math.abs(x[i] + x[i - 1]) * gain * .56 : 0; if (v > m) m = v; if (w > m) m = w; } need[i] = m > ceil ? ceil / m : 1; }
  const q = new Int32Array(n); let h = 0, t = 0, env = 1; const hold = new Float32Array(n); for (let i = 0; i < n + A; i++) { if (i < n) { while (t > h && need[q[t - 1]] >= need[i]) t--; q[t++] = i; } const o = i - A; if (o >= 0) { while (q[h] < o) h++; hold[o] = need[q[h]]; } }
  let sum = A; const box = new Float32Array(A).fill(1); for (let i = 0; i < n; i++) { env = hold[i] < env ? hold[i] : 1 - (1 - env) * rel > hold[i] ? hold[i] : 1 - (1 - env) * rel; sum += env - box[i % A]; box[i % A] = env; const g = Math.min(sum / A, need[i]) * gain; ch.forEach((x, c) => { out[c][i] = x[i] * g; }); }
  return out;
}
function wav(ch) { const n = ch[0].length, c = ch.length, b = new ArrayBuffer(44 + n * c * 2), v = new DataView(b), s = (o, t) => [...t].forEach((q, i) => v.setUint8(o + i, q.charCodeAt(0))); s(0, 'RIFF'); v.setUint32(4, 36 + n * c * 2, true); s(8, 'WAVEfmt '); v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, c, true); v.setUint32(24, 48000, true); v.setUint32(28, 96000 * c, true); v.setUint16(32, 2 * c, true); v.setUint16(34, 16, true); s(36, 'data'); v.setUint32(40, n * c * 2, true); let o = 44; for (let i = 0; i < n; i++) for (let k = 0; k < c; k++, o += 2) v.setInt16(o, Math.max(-1, Math.min(1, ch[k][i])) * 32767, true); return new Uint8Array(b); }
const decode = async u8 => { try { return await new OfflineAudioContext(2, 48000, 48000).decodeAudioData(u8.buffer.slice(u8.byteOffset, u8.byteOffset + u8.byteLength)); } catch (e) { throw Error('Ce fichier audio ne s\'ouvre pas ici. Exporte ta voix en WAV ou MP3, puis remets-la dans la timeline.'); } };
// parts of x to keep: speech, plus `keep` seconds of each pause. Threshold set from this voice, not a fixed level.
function speech(x, keep) {
  const F = 480, n = Math.floor(x.length / F), L = new Float32Array(n); for (let i = 0; i < n; i++) { let s = 0; for (let j = i * F; j < (i + 1) * F; j++) s += x[j] * x[j]; L[i] = 10 * Math.log10(s / F + 1e-10); }
  const q = Float32Array.from(L).sort(), hi = q[Math.floor(n * .9)], lo = q[Math.floor(n * .05)], th = Math.min(hi - 20, Math.max(hi - 38, lo + 8)), on = new Uint8Array(n); for (let i = 0; i < n; i++) if (L[i] > th) for (let j = Math.max(0, i - 5); j <= Math.min(n - 1, i + 9); j++) on[j] = 1;
  const S = []; for (let i = 0; i < n; i++) if (on[i]) { const a = i; while (i < n && on[i]) i++; S.push([a * F, i * F]); } if (!S.length) return [[0, x.length]];
  const k = keep * 48000, out = [[Math.max(0, S[0][0]), S[0][1]]]; for (let i = 1; i < S.length; i++) { const p = out[out.length - 1], gap = S[i][0] - p[1]; if (gap <= k + 2400) p[1] = S[i][1]; else { p[1] += Math.round(k / 2); out.push([S[i][0] - Math.round(k / 2), S[i][1]]); } } const z = out[out.length - 1]; z[1] = Math.min(x.length, z[1] + 4800); return out;
}
// pieces [{u8, in0, dur, at}] laid on one tape, pauses shortened. map(old second) -> new second, both from the first piece
async function tighten(pieces, keep) {
  const t0 = pieces[0].at, N = Math.round(Math.max(...pieces.map(p => p.at + p.dur - t0)) * 48000), memo = new Map(), src = []; for (const p of pieces) { if (!memo.has(p.u8)) memo.set(p.u8, await decode(p.u8)); src.push(memo.get(p.u8)); }
  const C = Math.min(2, Math.max(...src.map(a => a.numberOfChannels))), tape = Array.from({ length: C }, () => new Float32Array(N)); pieces.forEach((p, i) => { for (let c = 0; c < C; c++) { const d = src[i].getChannelData(Math.min(c, src[i].numberOfChannels - 1)), a = Math.round(p.in0 * 48000); tape[c].set(d.subarray(a, a + Math.round(p.dur * 48000)).subarray(0, N - Math.round((p.at - t0) * 48000)), Math.round((p.at - t0) * 48000)); } });
  const S = speech(tape[0], keep), len = S.reduce((n, s) => n + s[1] - s[0], 0), out = tape.map(() => new Float32Array(len)), P = []; let o = 0; for (const [a, b] of S) { P.push([a / 48000, b / 48000, o / 48000]); tape.forEach((x, c) => { out[c].set(x.subarray(a, b), o); for (let j = 0; j < 240; j++) { out[c][o + j] *= j / 240; out[c][o + b - a - 1 - j] *= j / 240; } }); o += b - a; }
  return { bytes: wav(out), dur: len / 48000, cut: (N - len) / 48000, map: t => { let r = 0; for (const [a, b, n] of P) { if (t < a) return n; r = n + Math.min(t, b) - a; if (t <= b) return r; } return r; } };
}
async function process(u8, target = -8, ceil = .87) {
  const a = await decode(u8);
  const c = Math.min(2, a.numberOfChannels), x = new OfflineAudioContext(c, a.length, 48000), f = (type, fr, q, g) => { const b = x.createBiquadFilter(); b.type = type; b.frequency.value = fr; b.Q.value = q; b.gain.value = g; return b; };
  const s = x.createBufferSource(), k = x.createDynamicsCompressor(); s.buffer = a; k.threshold.value = -24; k.ratio.value = 4; k.attack.value = .004; k.release.value = .09; k.knee.value = 6;
  [s, f('highpass', 95, .7, 0), f('peaking', 250, 1, -2), f('peaking', 3000, .9, 3.5), k, x.destination].reduce((p, n) => (p.connect(n), n)); s.start(); const r = await x.startRendering(), ch = Array.from({ length: c }, (_, i) => r.getChannelData(i));
  // the compressor looks 6 ms ahead: shift back so the lips stay in sync
  const D = 288; ch.forEach(q => { q.copyWithin(0, D); q.fill(0, q.length - D); });
  let g = Math.pow(10, (target - lufs(ch)) / 20), out, l; for (let i = 0; i < 5; i++) { out = limit(ch, g, ceil); l = lufs(out); if (Math.abs(l - target) < .3) break; g *= Math.pow(10, (target - l) * 1.15 / 20); }
  return { bytes: wav(out), lufs: l, dur: r.duration };
}
// a sound effect ready to drop: silence before it cut (the hit falls on the playhead), 1.4 s at most, same level for all
async function sfx(u8, end) {
  let a; try { a = await decode(u8); } catch (e) { throw Error('Ce son ne s\'ouvre pas ici. Essaie en MP3 ou WAV.'); } const X = Array.from({ length: Math.min(2, a.numberOfChannels) }, (_, i) => a.getChannelData(i)), n = a.length; let m = 0, s = 0, e = n - 1; for (const x of X) for (let i = 0; i < n; i++) if (Math.abs(x[i]) > m) m = Math.abs(x[i]);
  if (m < .001) throw Error('Ce fichier est silencieux.'); const loud = i => X.some(x => Math.abs(x[i]) > m * .03); while (!loud(s)) s++; while (!loud(e)) e--; s = Math.max(0, s - 48); e = Math.min(n, e + 480); if (e - s > 67200) end ? s = e - 67200 : e = s + 67200;
  const f = Math.min(2400, (e - s) >> 2), g = .224 / m, ch = X.map(x => { const y = x.slice(s, e); for (let i = 0; i < y.length; i++) y[i] *= g * Math.min(1, i / 48) * (end ? 1 : Math.min(1, (y.length - 1 - i) / f)); return y; }); return { bytes: wav(ch), dur: ch[0].length / 48000 };
}
const louder = async (u8, db) => { const a = await decode(u8), g = Math.pow(10, db / 20); return wav(Array.from({ length: a.numberOfChannels }, (_, i) => a.getChannelData(i).map(v => Math.max(-.98, Math.min(.98, v * g))))); };
return { process, tighten, lufs, sfx, louder };
})();
