{
const $ = i => document.getElementById(i), cep = window.__adobe_cep__;
const TABS = [['transitions', 'Transitions'], ['mouvements', 'Mouvements'], ['effets', 'Effets'], ['textes', 'Textes 3D'], ['personnage', 'Personnage'], ['soustitres', 'Sous-titres'], ['fonds', 'Fonds'], ['sons', 'Sons']];
const PALS = [['violet', 'Violet'], ['bleu', 'Bleu'], ['vert', 'Vert'], ['orange', 'Orange'], ['rouge', 'Rouge']];
const BGS = [['bleu', 'Bleu'], ['vert', 'Vert']];
const SONS = { whoosh: ['Whoosh', .5], pop: ['Pop', .3], ding: ['Ding', 1.2], cash: ['Caisse', 1.2], sparkle: ['Étincelles', 1.2], impact: ['Impact', 1.2], glitch: ['Glitch', .5], riser: ['Montée', 1.2], click: ['Clic', .1] };
const pick = { tr: 'cover_up', mv: 'poussee', ef: 'ov:flash_vert', pal: 'violet', bg: 'bleu' };
let tab = 'transitions', body, photo = null, guy, bigWord = null, demoWord, A, B, busy = false, t0 = 0;

// ---- disk and host access (tests replace window.IO)
const IO = window.IO || (() => { const fs = require('fs'), path = require('path'); return {
  root: decodeURIComponent(location.pathname).replace(/\/[^/]*$/, '').replace(/^\/([A-Za-z]:)/, '$1'),
  mkdir: async d => { d.split(/[\\/]/).reduce((a, b) => { const p = a + '/' + b; if (p != '/' && !/^\/?[A-Za-z]:$/.test(p) && !fs.existsSync(p)) try { fs.mkdirSync(p); } catch (e) { if (!fs.existsSync(p)) throw e; } return p; }); },
  write: async (f, u8) => fs.writeFileSync(f, Buffer.from(u8)), size: async f => { try { return fs.statSync(f).size; } catch (e) { return 0; } },
  read: async f => new Uint8Array(fs.readFileSync(f)), copy: async (a, b) => fs.writeFileSync(b, fs.readFileSync(a)), dirname: f => path.dirname(f) }; })();
const lit = o => JSON.stringify(o).replace(/[\u007f-\uffff]/g, c => '\\u' + ('000' + c.charCodeAt(0).toString(16)).slice(-4));
const host = (fn, args) => new Promise((ok, no) => { if (!cep) return no(Error('Ouvre ce panneau dans Premiere Pro.')); cep.evalScript(`SIP.run("${fn}",${lit(args || {})})`, r => { let o; try { o = JSON.parse(r); } catch (e) { return no(Error('Premiere n\'a pas répondu (' + r + ').')); } o.err ? no(Error(o.err)) : ok(o.ok); }); });
const wait = ms => new Promise(r => setTimeout(r, ms)), say = (m, bad) => { $('msg').textContent = m; $('msg').className = bad ? 'bad' : ''; };
const slug = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/€/g, 'e').toLowerCase().replace(/[^a-z0-9]+/g, '_').replace(/^_|_$/g, '') || 'x';
let count = 0; const stamp = () => Date.now().toString(36) + (count++).toString(36);
const bytes = async c => new Uint8Array(await (await new Promise(r => c.toBlob(r, 'image/png'))).arrayBuffer());
async function folder(I, sub) { const d = (I.project ? IO.dirname(I.project) : I.docs) + '/Style iPhone/' + sub; await IO.mkdir(d.replace(/\\/g, '/')); return d.replace(/\\/g, '/'); }
function size(I) { const f = Math.min(1, 1920 / Math.max(I.w, I.h)); return { W: Math.round(I.w * f), H: Math.round(I.h * f), zoom: 1 / f, fps: I.fps > 31 ? I.fps / 2 : I.fps }; }

// draw n frames, write them, place them as one clip
async function sequence(I, name, sec, dur, track, draw) {
  const Z = size(I), n = Math.max(2, Math.round(dur * Z.fps)), d = await folder(I, 'images/' + name + '_' + stamp()), c = Draw.mk(Z.W, Z.H), x = c.getContext('2d');
  for (let i = 0; i < n; i++) { x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, Z.W, Z.H); draw(x, i, n, Z); await IO.write(`${d}/${name}_${('000' + i).slice(-4)}.png`, await bytes(c)); if (i % 4 == 0) say(`Création : ${Math.round(i / n * 100)} %`); }
  return host('place', { path: `${d}/${name}_0000.png`, numbered: true, fps: Z.fps, name, sec, dur: n / Z.fps, track, zoom: Z.zoom });
}
async function shot(sec, hide, d, name) {    // one image of the timeline ; some versions add a second .png
  const f = `${d}/${name}.png`; await host('shoot', { sec, hide, path: f });
  for (let last = 0, i = 0; i < 100; i++) { await wait(80); for (const g of [f, f + '.png']) { const s = await IO.size(g); if (s && s == last) return Draw.img(URL.createObjectURL(new Blob([await IO.read(g)], { type: 'image/png' }))); if (s) last = s; } }
  throw Error('Premiere n\'a pas exporté l\'image. Clique dans la timeline puis réessaie.');
}
async function sound(I, id, sec) { if (!id || !$('snd').checked) return; await sonAt(I, id, sec); }
async function sonAt(I, id, sec) { const d = await folder(I, 'sons'), f = `${d}/${id}.wav`; if (!await IO.size(f)) await IO.copy(`${IO.root}/sons/${id}.wav`, f); await host('sound', { path: f, name: 'son_' + id, sec: Math.max(0, sec), dur: SONS[id][1] }); }

async function transitionAt(I, id, cut) {
  const [, D0, son, fn] = Draw.TR[id], D = Math.min(D0, (cut.end - cut.start) * .8), fps = size(I).fps, n = Math.max(2, Math.round(D * fps)), dur = n / fps;
  const f = await host('slot', { track: cut.track, start: cut.start, end: cut.start + dur }), d = await folder(I, 'captures'), s = stamp(); let a, b;
  try { a = await shot(cut.start - 1 / I.fps, f, d, s + '_a'); b = await shot(cut.start + dur, f, d, s + '_b'); } finally { await host('unshoot'); }
  await sequence(I, 'trans_' + id, cut.start, dur, f, (x, i, m, Z) => fn(x, a, b, (i + 1) / (m + 1), Z.W, Z.H, 1 / (m + 1)));
  await sound(I, son, cut.start);
}
async function placeGuy(I, sec, dur, track) {
  const g = guy, f = `${await folder(I, 'images')}/perso_${stamp()}.png`; await IO.write(f, await bytes(g));
  return host('place', { path: f, name: 'perso', sec, dur, track, zoom: Draw.MASCOT_ZOOM(I.h), pos: [.5, .525], keys: [{ p: 'scale', pts: Draw.grow(.25) }, { p: 'pos', pts: Array.from({ length: Math.max(5, Math.round(dur * 6)) + 1 }, (_, i, N = Math.max(5, Math.round(dur * 6))) => [dur * i / N, [0, .0026 * Math.sin(dur * i / N * 2.2)]]) }] });
}
async function getWord() { const t = $('word').value.trim(); if (!t) throw Error('Écris un mot d\'abord.'); return Draw.word(t, pick.pal); }
const placeWord = async (I, w, sec, dur, track, top) => sequence(I, 'texte_' + slug($('word').value), sec, dur, track, (x, i, n, Z) => Draw.drawWord(x, w, i / Z.fps, Z.W, Z.H, top));
async function placeBg(I, sec, dur, track) { const f = `${await folder(I, 'fonds')}/fond_${pick.bg}.mp4`; if (!await IO.size(f)) await IO.copy(`${IO.root}/fonds/bg_${pick.bg}.mp4`, f); return host('place', { path: f, name: 'fond_' + pick.bg, sec, dur, track, zoom: Math.max(I.w / 1080, I.h / 1920) }); }

function parseSrt(s) {
  const T = x => { const m = x.match(/(\d+):(\d+):(\d+)[,.](\d+)/); return m ? +m[1] * 3600 + +m[2] * 60 + +m[3] + +('0.' + m[4]) : null; };
  return s.replace(/^\uFEFF/, '').replace(/\r/g, '').split(/\n\s*\n/).map(b => { const l = b.split('\n'), i = l.findIndex(x => x.includes('-->')); if (i < 0) return null; const [a, e] = l[i].split('-->').map(T); return a == null || e == null ? null : { a, e, text: l.slice(i + 1).join(' ').replace(/<[^>]+>/g, '') }; }).filter(c => c && c.text.trim());
}
function split(cues) {    // cues -> one entry per word, time shared by word length ; lone punctuation sticks to the word before
  const out = []; for (const c of cues) { const w = c.text.trim().split(/\s+/).reduce((l, x) => { /^[^\p{L}\p{N}]+$/u.test(x) && !/[€%$]/.test(x) ? l.length && (l[l.length - 1] += ' ' + x) : l.push(x); return l; }, []); const tot = w.reduce((a, x) => a + x.length + 2, 0); let t = c.a; for (const x of w) { const d = (c.e - c.a) * (x.length + 2) / tot; const clean = x.replace(/[\s.,;:]+$/, ''); if (clean) out.push({ text: $('lower').checked ? clean.toLowerCase() : clean, sec: t, end: t + d }); t += d; } } return out;
}
async function subtitles(I) {
  const file = $('srt').files[0]; let cues;
  if (file) cues = parseSrt(await file.text()); else { const t = $('txt').value.trim(); if (!t) throw Error('Choisis un fichier SRT ou colle ton texte.'); if (!I.sel.length) throw Error('Sélectionne le clip sur lequel répartir le texte.'); cues = [{ a: Math.min(...I.sel.map(s => s.start)), e: Math.max(...I.sel.map(s => s.end)), text: t }]; }
  const W = split(cues); if (!W.length) throw Error('Ce fichier ne contient aucun sous-titre.');
  const snap = x => Math.round(x * I.fps) / I.fps; W.forEach((w, i) => { w.sec = snap(w.sec); w.end = Math.max(snap(w.end), w.sec + 1 / I.fps); }); for (let i = 1; i < W.length; i++) if (W[i].sec < W[i - 1].end) { W[i].sec = W[i - 1].end; W[i].end = Math.max(W[i].end, W[i].sec + 1 / I.fps); }
  const Z = size(I), id = 'mot_' + stamp(), d = await folder(I, 'sous_titres/' + id), c = Draw.mk(Z.W, Z.H), x = c.getContext('2d'), seen = {}, paths = [];
  for (const [i, w] of W.entries()) { if (!seen[w.text]) { const n = seen[w.text] = `${id}_${paths.length}m`; x.clearRect(0, 0, Z.W, Z.H); Draw.subtitle(x, w.text, Z.W, Z.H, +$('suby').value); await IO.write(`${d}/${n}.png`, await bytes(c)); paths.push(`${d}/${n}.png`); } w.img = seen[w.text]; if (i % 10 == 0) say(`Dessin des mots : ${i + 1} sur ${W.length}`); }
  const track = await host('slot', { top: true, start: W[0].sec, end: W[W.length - 1].end + 12 }); await host('wordsImport', { paths });
  for (let i = 0; i < W.length; i += 12) { say(`Pose des mots : ${i + 1} sur ${W.length}`); await host('words', { track, zoom: Z.zoom, pop: $('spop').checked, items: W.slice(i, i + 12).map(w => ({ img: w.img, sec: w.sec, end: w.end })) }); }
  return `${W.length} mots posés sur la piste V${track + 1}.`;
}

const DO = {
  async transition(I) { const cuts = I.sel.filter(s => s.start > .001); if (I.sel.length && !cuts.length) throw Error('Ce clip est au tout début : il n\'y a pas de coupe avant lui.'); const L = cuts.length ? cuts : [await host('cut', { now: I.now })]; for (const c of L) await transitionAt(I, pick.tr, c); return L.length > 1 ? L.length + ' transitions posées.' : 'Transition posée.'; },
  async move(I) { if (!I.sel.length) throw Error('Sélectionne au moins un clip.'); const [, son, fn] = Draw.MOVE[pick.mv]; for (const s of I.sel) { const rel = I.now - s.start, D = s.end - s.start; if (/^sec/.test(pick.mv) && (rel < 0 || rel >= D)) throw Error('Place la tête de lecture dans le clip sélectionné.'); await host('anim', { id: s.id, keys: fn(D, I.w / I.h, rel) }); await sound(I, son, pick.mv == 'sortie' ? s.end - .2 : /^sec/.test(pick.mv) ? I.now : s.start); } return 'Animation posée.'; },
  async clear(I) { if (!I.sel.length) throw Error('Sélectionne au moins un clip.'); for (const s of I.sel) await host('clear', { id: s.id }); return 'Animation enlevée.'; },
  async effect(I) {
    const [k, id] = pick.ef.split(':');
    if (k == 'ov') { const [, D, son, fn] = Draw.OV[id], f = await host('slot', { start: I.now, end: I.now + D }); await sequence(I, 'effet_' + id, I.now, D, f, (x, i, n, Z) => { x.save(); fn(x, i / Z.fps, Z.W, Z.H, D); x.restore(); }); await sound(I, son, I.now); return 'Effet posé.'; }
    const [, D, son, fn] = Draw.SHOT[id], f = await host('slot', { start: I.now, end: I.now + D }); let a; if (f < 1) throw Error('Place la tête de lecture sur une image.');
    try { a = await shot(I.now, f, await folder(I, 'captures'), stamp()); } finally { await host('unshoot'); }
    await sequence(I, 'effet_' + id, I.now, D, f, (x, i, n, Z) => fn(x, a, (i + 1) / (n + 1), Z.W, Z.H, 1 / (n + 1))); await sound(I, son, I.now); return 'Effet posé.'; },
  async word(I) { const w = await getWord(), D = +$('wdur').value, f = await host('slot', { start: I.now, end: I.now + D }); await placeWord(I, w, I.now, D, f, $('top').checked); await sound(I, 'sparkle', I.now); return 'Mot 3D posé.'; },
  async guy(I) { const D = +$('gdur').value, f = await host('slot', { start: I.now, end: I.now + D }); await placeGuy(I, I.now, D, f); await sound(I, 'pop', I.now); return 'Personnage posé.'; },
  async bg(I) { const D = +$('bdur').value, f = await host('slot', { start: I.now, end: I.now + D }); await placeBg(I, I.now, D, f); return 'Fond posé.'; },
  async scene(I) {
    const D = Math.max(1.5, +$('gdur').value), n = I.now, w = await getWord(), at = async tr => host('slot', { track: tr, start: n, end: n + D });
    const b = await placeBg(I, n, D, await at(await host('base', { sec: n }))), g = await placeGuy(I, n, D, await at(b.track)); await placeWord(I, w, n + .55, D - .55, await at(g.track), true);
    if (n > .001) await transitionAt(I, 'cover_up', { start: n, end: n + D, track: b.track }); await sound(I, 'sparkle', n + .55); return 'Scène posée.'; },
  subs: subtitles,
};
async function run(fn) { if (busy) return; busy = true; document.querySelectorAll('.go').forEach(b => b.disabled = true); say('En cours…'); try { say(await fn(await host('info'))); } catch (e) { say(e.message || String(e), true); } finally { busy = false; document.querySelectorAll('.go').forEach(b => b.disabled = false); } }

// ---- interface
function grid(el, list, key, pre = '') { for (const [id, name] of list) { const b = document.createElement('button'); b.textContent = name; b.dataset.k = key; b.dataset.id = pre + id; b.onclick = () => { pick[key] = pre + id; mark(); save(); }; $(el).append(b); } }
function mark() { document.querySelectorAll('.grid button[data-k]').forEach(b => b.classList.toggle('on', pick[b.dataset.k] == b.dataset.id)); t0 = performance.now(); if (body) refresh(); }
function show(id) { tab = id; TABS.forEach(([i]) => $('s_' + i).classList.toggle('on', i == id)); [...$('nav').children].forEach(b => b.classList.toggle('on', b.dataset.t == id)); $('autoson').style.display = /sons|fonds|soustitres/.test(id) ? 'none' : ''; t0 = performance.now(); }
let gen = 0; async function refresh() { const n = ++gen; guy = Draw.mascot(body, photo, +$('zoom').value, $('red').checked); const t = $('word').value.trim(), w = t ? await Draw.word(t, pick.pal) : null; if (n == gen) bigWord = w; }
const IDS = ['word', 'top', 'wdur', 'gdur', 'bdur', 'zoom', 'red', 'suby', 'lower', 'spop', 'snd'];
function save() { try { localStorage.sip = JSON.stringify({ pick, v: IDS.map(i => [i, $(i).type == 'checkbox' ? $(i).checked : $(i).value]), photo: photo && photo.src }); } catch (e) {} }
async function load() { try { const s = JSON.parse(localStorage.sip || 'null'); if (!s) return; Object.assign(pick, s.pick); s.v.forEach(([i, v]) => $(i).type == 'checkbox' ? $(i).checked = v : $(i).value = v); if (s.photo) photo = await Draw.img(s.photo); } catch (e) {} }
const outs = () => ['wdur', 'gdur', 'bdur'].forEach(i => $(i + 'v').textContent = String($(i).value).replace('.', ',') + ' s');
const VW = 300, VH = 533, vc = $('view').getContext('2d');
function fond(col) { const c = Draw.mk(VW, VH), x = c.getContext('2d'), P = { blue: ['#2360FB', '#3DE3F8', '#5A2CF9'], green: ['#8CF520', '#52F873', '#F0DD64'] }[col]; x.fillStyle = P[0]; x.fillRect(0, 0, VW, VH); [[.2, .15, P[1]], [.85, .8, P[2]]].forEach(([a, b, k]) => { const g = x.createRadialGradient(a * VW, b * VH, 0, a * VW, b * VH, VH * .6); g.addColorStop(0, k); g.addColorStop(1, k + '00'); x.fillStyle = g; x.fillRect(0, 0, VW, VH); }); return c; }
const drawGuy = (x, s, dy = 0) => { const z = Draw.MASCOT_ZOOM(VH) * s; x.drawImage(guy, VW / 2 - guy.width * z / 2, VH * .525 + dy - guy.height * z / 2, guy.width * z, guy.height * z); };
function sample(k) { const c = fond(k ? 'blue' : 'green'), x = c.getContext('2d'); if (k) { drawGuy(x, 1); Draw.drawWord(x, demoWord, .6, VW, VH, true); } else Draw.drawWord(x, demoWord, .6, VW, VH, false); return c; }
let shown = 0; function loop(n) {
  requestAnimationFrame(loop); if (n - shown < 33 || busy) return; shown = n; const t = (n - t0) / 1000, x = vc; x.setTransform(1, 0, 0, 1, 0, 0); x.globalAlpha = 1; x.clearRect(0, 0, VW, VH);
  if (tab == 'transitions') { const [, D, , f] = Draw.TR[pick.tr], u = t % (D + 1.5) - .5; u < 0 ? x.drawImage(A, 0, 0) : u < D ? f(x, A, B, u / D, VW, VH, 1 / 30 / D) : x.drawImage(B, 0, 0); }
  else if (tab == 'mouvements') { const D = 2, u = t % (D + .5), ks = Draw.MOVE[pick.mv][2](D, VW / VH, .8), g = (p, d) => { const k = ks.find(k => k.p == p); if (!k) return d; const P = k.pts, i = P.findIndex(q => q[0] > u), mix = (a, b, q) => Array.isArray(a) ? a.map((v, j) => v + (b[j] - v) * q) : a + (b - a) * q; return i < 0 ? P[P.length - 1][1] : i == 0 ? P[0][1] : mix(P[i - 1][1], P[i][1], (u - P[i - 1][0]) / (P[i][0] - P[i - 1][0])); }; const s = g('scale', 1), p = g('pos', [0, 0]); x.save(); x.translate(VW / 2 + p[0] * VW, VH / 2 + p[1] * VH); x.rotate(g('rot', 0) * Math.PI / 180); x.scale(s, s); x.drawImage(B, -VW / 2, -VH / 2); x.restore(); }
  else if (tab == 'effets') { const [k, id] = pick.ef.split(':'), E = (k == 'ov' ? Draw.OV : Draw.SHOT)[id], D = E[1], u = t % (D + 1) - .4; x.drawImage(B, 0, 0); if (u >= 0 && u < D) { x.save(); k == 'ov' ? E[3](x, u, VW, VH, D) : E[3](x, B, u / D, VW, VH, 1 / 30 / D); x.restore(); } }
  else if (tab == 'soustitres') { x.drawImage(B, 0, 0); const w = ['désolé', 'mon', 'frérot'][Math.floor(t * 3) % 3]; Draw.subtitle(x, w, VW, VH, +$('suby').value); }
  else { x.drawImage(BGC[pick.bg], 0, 0); const D = tab == 'textes' ? +$('wdur').value : 2, u = t % (D + .4); if (tab == 'personnage') drawGuy(x, .25 + .75 * Draw.out3(u / .25), 1.4 * Math.sin(u * 2.2)); if (tab == 'textes' && bigWord) Draw.drawWord(x, bigWord, Math.min(u, D), VW, VH, $('top').checked); }
}
let BGC;
grid('tr1', ['cover_up', 'cover_left', 'cover_right', 'zoom_in', 'pixel'].map(i => [i, Draw.TR[i][0]]), 'tr'); grid('tr2', Object.keys(Draw.TR).slice(5).map(i => [i, Draw.TR[i][0]]), 'tr');
grid('mv', Object.entries(Draw.MOVE).map(([i, v]) => [i, v[0]]), 'mv'); grid('ov', Object.entries(Draw.OV).map(([i, v]) => [i, v[0]]), 'ef', 'ov:'); grid('sh', Object.entries(Draw.SHOT).map(([i, v]) => [i, v[0]]), 'ef', 'sh:'); grid('pal', PALS, 'pal'); grid('bg', BGS, 'bg');
for (const [id, [n]] of Object.entries(SONS)) { const b = document.createElement('button'); b.textContent = n; b.onclick = () => run(async I => { await sonAt(I, id, I.now); return 'Son posé.'; }); $('so').append(b); }
for (const [id, n] of TABS) { const b = document.createElement('button'); b.textContent = n; b.dataset.t = id; b.onclick = () => show(id); $('nav').append(b); }
document.querySelectorAll('[data-do]').forEach(b => b.onclick = () => run(DO[b.dataset.do]));
let tm; document.querySelector('main').addEventListener('input', e => { if (/photo|srt|txt/.test(e.target.id)) return; outs(); clearTimeout(tm); tm = setTimeout(() => { t0 = performance.now(); refresh(); save(); }, 150); }); $('snd').onchange = save;
$('photo').onchange = async e => { const f = e.target.files[0]; if (!f) return; try { const i = await Draw.img(URL.createObjectURL(f)), m = Math.min(i.width, i.height), c = Draw.mk(600, 600); c.getContext('2d').drawImage(i, (i.width - m) / 2, (i.height - m) / 2, m, m, 0, 0, 600, 600); photo = await Draw.img(c.toDataURL('image/png')); refresh(); save(); } catch (x) { say('Cette image ne s\'ouvre pas. Essaie en JPG ou PNG.', true); } };
$('reset').onclick = () => { photo = null; $('photo').value = ''; refresh(); save(); };
(async () => { try {
  const id = cep && cep.getExtensionId ? cep.getExtensionId().split('.').pop() : ''; if (TABS.some(t => t[0] == id)) document.body.classList.add('solo');
  await Promise.all(['200px FredokaOne-Regular', '72px Montserrat-ExtraBold'].map(f => document.fonts.load(f, 'É€')));
  body = await Draw.img(BODY); await load(); outs(); guy = Draw.mascot(body, photo, +$('zoom').value, false); demoWord = await Draw.word('TOP 3', 'violet'); A = sample(0); B = sample(1); BGC = { bleu: fond('blue'), vert: fond('green') }; await refresh(); mark(); show(TABS.some(t => t[0] == id) ? id : 'transitions'); requestAnimationFrame(loop); window.ready = true;
} catch (e) { say('Erreur au démarrage : ' + e.message, true); } })();
}
