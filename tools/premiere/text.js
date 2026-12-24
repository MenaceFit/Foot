// Words and captions, no DOM here: tokens, correction from the script, chunks, 3D keywords. A word is {w, s, e} (seconds).
const Txt = (() => {
const bare = w => w.toLowerCase().replace(/’/g, "'").replace(/[^\p{L}\p{N}%€$'-]/gu, '');
const WEAK = new Set("le la les l' un une des du de d' ma mon mes sa son ses ta ton tes ce cet cette en à au aux et pour sur dans par qui que il elle je on ne me te se lui y c' pas plus puis sauf parce vous tu ça si".split(' '));
const isNum = w => /^\d[\d\s.,]*$/.test(bare(w).replace(/['-]/g, '') || 'x');
// "[excited] Salut « toi » !" -> ["Salut", "toi !"]  (tags and quotes out, lone signs glued to the word before)
function tokens(s) {
  const out = []; for (const x of s.replace(/\[[^\]]*\]/g, ' ').replace(/[«»“”"]/g, ' ').replace(/[\u00a0\u202f]/g, ' ').trim().split(/\s+/)) {
    if (!x) continue; if (/^[^\p{L}\p{N}]+$/u.test(x) && !/[€%$]/.test(x)) { if (out.length && !/^[-–—•]+$/.test(x)) out[out.length - 1] += ' ' + x; } else out.push(x); } return out;
}
const spread = (toks, a, b) => { const tot = toks.reduce((n, x) => n + x.length + 2, 0); let t = a; return toks.map(w => { const d = (b - a) * (w.length + 2) / tot, r = { w, s: t, e: t + d }; t += d; return r; }); };
// keep the timing of `old`, take the spelling of `toks` (longest common subsequence, gaps share their time)
function align(old, toks) {
  if (!old.length || !toks.length) return []; const n = old.length, m = toks.length, a = old.map(x => bare(x.w)), b = toks.map(bare), L = Array.from({ length: n + 1 }, () => new Uint16Array(m + 1));
  for (let i = n - 1; i >= 0; i--) for (let j = m - 1; j >= 0; j--) L[i][j] = a[i] === b[j] ? L[i + 1][j + 1] + 1 : Math.max(L[i + 1][j], L[i][j + 1]);
  const pair = []; for (let i = 0, j = 0; i < n && j < m;) if (a[i] === b[j]) pair.push([i++, j++]); else L[i + 1][j] >= L[i][j + 1] ? i++ : j++;
  const out = []; let pi = 0, pj = 0; for (const [i, j] of [...pair, [n, m]]) {
    if (j > pj) { const g = old.slice(pi, i), s = g.length ? g[0].s : out.length ? out[out.length - 1].e : old[0].s, nx = i < n ? old[i].s : old[n - 1].e; let e = g.length ? g[g.length - 1].e : nx;
      if (g.length === j - pj) g.forEach((x, k) => out.push({ w: toks[pj + k], s: x.s, e: x.e }));
      else { let s0 = s; if (e - s < .08 * (j - pj) && out.length) { const p = out[out.length - 1]; s0 = (p.s + p.e) / 2; p.e = s0; } e = Math.max(e, s0 + .08 * (j - pj)); out.push(...spread(toks.slice(pj, j), s0, e)); } }
    if (i < n) { const s = Math.max(old[i].s, out.length ? out[out.length - 1].e : 0); out.push({ w: toks[j], s, e: Math.max(old[i].e, s + .04) }); } pi = i + 1; pj = j + 1; }
  return out;
}
function parseSrt(s) {
  const T = x => { const m = x.match(/(\d+):(\d+):(\d+)[,.](\d+)/); return m ? +m[1] * 3600 + +m[2] * 60 + +m[3] + +('0.' + m[4]) : null; }, out = [];
  for (const b of s.replace(/^\uFEFF/, '').replace(/\r/g, '').split(/\n\s*\n/)) { const l = b.split('\n'), i = l.findIndex(x => x.includes('-->')); if (i < 0) continue; const [a, e] = l[i].split('-->').map(T); if (a != null && e != null) out.push(...spread(tokens(l.slice(i + 1).join(' ').replace(/<[^>]+>/g, '')), a, e)); } return out;
}
// mode: '1' one word, '2' one or two (function words wait for the next one), '3' up to three, 'p' short phrase
function chunks(words, mode, gap = .35, hold = .5) {
  const G = []; let cur = []; words.forEach((w, i) => { cur.push(w); const nx = words[i + 1], c = cur.map(x => x.w).join(' '); let brk;
    if (!nx || /[.,?!:;…]$/.test(w.w) || nx.s - w.e > gap) brk = true; else if (/^[€%$]/.test(nx.w)) brk = false; else if (mode === '1') brk = true; else if (isNum(w.w) || (num([w.w]) != null && num([nx.w]) != null)) brk = false;
    else if (mode === '3') brk = cur.length >= 3 || (c + nx.w).length > 20; else if (mode === 'p') brk = cur.length >= 6 || (c + nx.w).length > 30;
    else brk = cur.every(x => WEAK.has(bare(x.w))) ? cur.length >= 4 : cur.length >= 2 || WEAK.has(bare(nx.w));
    if (brk) { G.push(cur); cur = []; } });
  return G.map((g, i) => { const end = g[g.length - 1].e + hold; return { s: g[0].s, e: Math.max(g[0].s + .04, i + 1 < G.length ? Math.min(G[i + 1][0].s, end) : end), text: g.map(x => x.w).join(' '), words: g }; });
}
const clean = t => t.replace(/[\s.,;:…]+$/, '').replace(/[.,;:](?=\s)/g, '');
function keyWord(ws) { let best = -1, bl = -1; ws.forEach((w, i) => { const b = bare(w); if (WEAK.has(b) && ws.length > 1) return; const l = isNum(w) ? 4 : b.length; if (l > bl) { bl = l; best = i; } }); return best; }
// French numbers in letters -> value, or null
const N = { zéro: 0, un: 1, une: 1, deux: 2, trois: 3, quatre: 4, cinq: 5, six: 6, sept: 7, huit: 8, neuf: 9, dix: 10, onze: 11, douze: 12, treize: 13, quatorze: 14, quinze: 15, seize: 16, vingt: 20, vingts: 20, trente: 30, quarante: 40, cinquante: 50, soixante: 60, cent: 100, cents: 100, mille: 1000 };
function num(ws) {
  const s = ws.map(bare).join(' '); if (/^\d[\d .]*(,\d+)?$/.test(s)) return +s.replace(/[ .]/g, '').replace(',', '.'); let tot = 0, c = 0, last = 0; const p = s.split(/[\s-]+/).filter(x => x !== 'et'); if (!p.length) return null;
  for (const x of p) { if (!(x in N)) return null; const v = N[x]; if (v === 1000) { tot += (c || 1) * 1000; c = 0; } else if (v === 100) c = (c || 1) * 100; else if (v === 20 && last === 4) c += 76; else c += v; last = v; } return tot + c;
}
const UNIT = { euro: '€', euros: '€', '€': '€', '%': '%', dollars: '$', $: '$' }, NOUN = /^(sprays?|ans|an|jours|jour|heures|heure|minutes|secondes|mois|semaines|fois|buts|matchs|millions?|milliards?|kilos|mètres|km|kilomètres|vues|abonnés|personnes)$/;
// moments worth a 3D word: "numéro 1", prices, percentages, numbers with their noun. One every `every` seconds at most.
function keywords(words, every = 5) {
  const out = []; for (let i = 0; i < words.length; i++) {
    const b = bare(words[i].w); if (/^num[ée]ro$/.test(b) && words[i + 1]) { const n = num([words[i + 1].w]); if (n != null) out.push({ s: words[i].s, text: 'NUMÉRO ' + n, pal: 'violet', son: 'sparkle', p: 3 }), i++; continue; }
    const glued = b.match(/^(\d+)([€%$])$/); if (glued) { out.push({ s: words[i].s, text: glued[1] + ' ' + glued[2], pal: 'vert', son: 'cash', p: 2 }); continue; }
    let k = 0, v = null; for (let q = 1; q <= 5 && i + q <= words.length; q++) { const t = num(words.slice(i, i + q).map(x => x.w)); if (t != null) { v = t; k = q; } if (/[.,;!?]$/.test(words[i + q - 1].w)) break; }
    if (v == null) continue; const nx = words[i + k] ? bare(words[i + k].w) : ''; if (/[.,;!?]$/.test(words[i + k - 1].w)) { i += k - 1; continue; } const n = String(v).replace(/\B(?=(\d{3})+$)/g, ' ').replace('.', ',');
    if (UNIT[nx]) { out.push({ s: words[i].s, text: n + ' ' + UNIT[nx], pal: 'vert', son: 'cash', p: 2 }); i += k; } else if (NOUN.test(nx) && v > 1) { out.push({ s: words[i].s, text: n + ' ' + nx.toUpperCase(), pal: 'orange', son: 'impact', p: 1 }); i += k; } else i += k - 1; }
  const keep = []; for (const x of out.slice().sort((a, b) => b.p - a.p || a.s - b.s)) if (keep.every(y => Math.abs(y.s - x.s) >= every)) keep.push(x); return keep.sort((a, b) => a.s - b.s);
}
// where to change shot: near every `target` seconds, on the start of a phrase when there is one close by
function cuts(words, target, from, end) {
  const C = words.map((w, i) => ({ t: w.s, good: i && (/[.,?!:;…]$/.test(words[i - 1].w) || w.s - words[i - 1].e > .2) })).slice(1), out = [from]; let t = from;
  while (end - t > target * 1.5) { let b = null; for (const c of C) if (c.t > t + target * .55 && c.t < t + target * 1.5 && end - c.t > target * .5) { const q = Math.abs(c.t - t - target) - (c.good ? target * .45 : 0); if (!b || q < b.q) b = { q, t: c.t }; } t = b ? b.t : t + target; out.push(t); } out.push(end); return out;
}
// which rush for each cut. how: 'suite' follows the rushes in order, 'mix' alternates. shift moves the moments picked on a new try.
function plan(rushes, bounds, how, shift = 0) {
  const R = rushes.filter(r => r.dur >= .4).map(r => { const m = !r.still && r.dur > 4 ? .3 : 0; return Object.assign({}, r, { a: r.in0 + m, len: r.dur - 2 * m, n: 0 }); }); if (!R.length) return { items: [], again: false };
  const N = bounds.length - 1, tot = R.reduce((s, r) => s + r.len, 0), order = []; if (how == 'suite') { let i = 0, acc = R[0].len; for (let k = 0; k < N; k++) { while (i < R.length - 1 && (N >= R.length ? (k + .5) / N * tot > acc : k > i)) acc += R[++i].len; order.push(i); } if (N >= R.length) R.forEach((_, i) => { if (!order.includes(i)) { const c = order.map((o, k) => [o, k]).filter(([o]) => order.filter(q => q == o).length > 1); if (c.length) order[c.reduce((p, q) => Math.abs(q[0] - i) < Math.abs(p[0] - i) ? q : p)[1]] = i; } }), order.sort((a, b) => a - b); } else for (let k = 0; k < N; k++) order.push(k % R.length);
  const uses = R.map((_, i) => order.filter(o => o == i).length), items = []; let again = false;
  for (let k = 0; k < N; k++) { let t = bounds[k]; const e = bounds[k + 1]; for (let g = 0; e - t > .02 && g < 50; g++) { const r = R[(order[k] + g) % R.length], d = Math.min(e - t, r.still ? 1e9 : r.len), u = Math.max(1, uses[R.indexOf(r)]), room = r.len - d, slot = u > 1 ? room / (u - 1) : 0; if (slot && slot < d - .01) again = true; const off = r.still ? 0 : u > 1 ? Math.min(room, slot * (r.n % u)) + (slot > d ? (slot - d) * ((shift * .37) % 1) * (r.n % u < u - 1 ? 1 : 0) : 0) : room * ((shift * .37) % 1); r.n++; items.push({ id: r.id, still: r.still, in0: r.a + Math.min(room, off), dur: d, sec: t }); t += d; } } return { items, again };
}
const hms = t => { const m = Math.round(t * 1000), p = (n, k) => ('00' + n).slice(-k); return `${p(Math.floor(m / 36e5), 2)}:${p(Math.floor(m / 6e4) % 60, 2)}:${p(Math.floor(m / 1000) % 60, 2)},${p(m % 1000, 3)}`; };
const srt = (words, mode) => '\uFEFF' + chunks(words, mode).map((c, i) => `${i + 1}\r\n${hms(c.s)} --> ${hms(c.e)}\r\n${c.text}\r\n`).join('\r\n');
return { cuts, plan, srt, tokens, align, spread, parseSrt, chunks, clean, keyWord, num, keywords, bare };
})();
if (typeof module === 'object') module.exports = Txt;
