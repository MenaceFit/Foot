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
async function process(u8, target = -8, ceil = .87) {
  let a; try { a = await new OfflineAudioContext(2, 48000, 48000).decodeAudioData(u8.buffer.slice(u8.byteOffset, u8.byteOffset + u8.byteLength)); } catch (e) { throw Error('Ce fichier audio ne s\'ouvre pas ici. Exporte ta voix en WAV ou MP3, puis remets-la dans la timeline.'); }
  const c = Math.min(2, a.numberOfChannels), x = new OfflineAudioContext(c, a.length, 48000), f = (type, fr, q, g) => { const b = x.createBiquadFilter(); b.type = type; b.frequency.value = fr; b.Q.value = q; b.gain.value = g; return b; };
  const s = x.createBufferSource(), k = x.createDynamicsCompressor(); s.buffer = a; k.threshold.value = -24; k.ratio.value = 4; k.attack.value = .004; k.release.value = .09; k.knee.value = 6;
  [s, f('highpass', 95, .7, 0), f('peaking', 250, 1, -2), f('peaking', 3000, .9, 3.5), k, x.destination].reduce((p, n) => (p.connect(n), n)); s.start(); const r = await x.startRendering(), ch = Array.from({ length: c }, (_, i) => r.getChannelData(i));
  // the compressor looks 6 ms ahead: shift back so the lips stay in sync
  const D = 288; ch.forEach(q => { q.copyWithin(0, D); q.fill(0, q.length - D); });
  let g = Math.pow(10, (target - lufs(ch)) / 20), out, l; for (let i = 0; i < 5; i++) { out = limit(ch, g, ceil); l = lufs(out); if (Math.abs(l - target) < .3) break; g *= Math.pow(10, (target - l) * 1.15 / 20); }
  return { bytes: wav(out), lufs: l, dur: r.duration };
}
return { process, lufs };
})();
