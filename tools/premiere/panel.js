{
const $ = i => document.getElementById(i), cep = window.__adobe_cep__;
const TABS = [['auto', 'Montage auto'], ['soustitres', 'Sous-titres'], ['voix', 'Voix'], ['bandeau', 'Bandeau'], ['transitions', 'Transitions'], ['mouvements', 'Mouvements'], ['effets', 'Effets'], ['textes', 'Textes 3D'], ['personnage', 'Personnage'], ['fonds', 'Fonds'], ['sons', 'Sons']];
const PALS = [['violet', 'Violet'], ['bleu', 'Bleu'], ['vert', 'Vert'], ['orange', 'Orange'], ['rouge', 'Rouge']];
const BGS = [['bleu', 'Bleu'], ['vert', 'Vert']];
const SONS = { whoosh: ['Whoosh', .5], pop: ['Pop', .3], ding: ['Ding', 1.2], cash: ['Caisse', 1.2], sparkle: ['Étincelles', 1.2], impact: ['Impact', 1.2], glitch: ['Glitch', .5], riser: ['Montée', 1.2], click: ['Clic', .1] };
const pick = { tr: 'cover_up', mv: 'poussee', ef: 'ov:flash_vert', pal: 'violet', bg: 'bleu', st: 'iphone', bn: 'blanc' };
const EDIT = {};      // style changes made by the user, per style
let doc = { seq: '', words: [] }, stop = false;
let tab = 'auto', body, photo = null, guy, bigWord = null, demoWord, A, B, busy = false, t0 = 0;

// ---- disk and host access (tests replace window.IO)
const IO = window.IO || (() => { const fs = require('fs'), path = require('path'); return {
  root: decodeURIComponent(location.pathname).replace(/\/[^/]*$/, '').replace(/^\/([A-Za-z]:)/, '$1'),
  mkdir: async d => { d.split(/[\\/]/).reduce((a, b) => { const p = a + '/' + b; if (p != '/' && !/^\/?[A-Za-z]:$/.test(p) && !fs.existsSync(p)) try { fs.mkdirSync(p); } catch (e) { if (!fs.existsSync(p)) throw e; } return p; }); },
  write: async (f, u8) => fs.writeFileSync(f, Buffer.from(u8)), size: async f => { try { return fs.statSync(f).size; } catch (e) { return 0; } },
  read: async f => new Uint8Array(fs.readFileSync(f)), copy: async (a, b) => fs.writeFileSync(b, fs.readFileSync(a)), dirname: f => path.dirname(f),
  http: (method, url, headers, body) => new Promise((ok, no) => { const q = require('https').request(url, { method, headers: Object.assign({}, headers, body ? { 'Content-Length': body.length } : {}) }, r => { const p = []; r.on('data', d => p.push(d)); r.on('end', () => ok({ status: r.statusCode, body: new Uint8Array(Buffer.concat(p)) })); r.on('error', no); }); q.on('error', () => no(Error('Pas de connexion à ElevenLabs. Vérifie internet.'))); q.setTimeout(300000, () => q.destroy(Error('trop long'))); q.end(body ? Buffer.from(body) : undefined); }) }; })();
const lit = o => JSON.stringify(o).replace(/[\u007f-\uffff]/g, c => '\\u' + ('000' + c.charCodeAt(0).toString(16)).slice(-4));
const host = (fn, args) => new Promise((ok, no) => { if (!cep) return no(Error('Ouvre ce panneau dans Premiere Pro.')); cep.evalScript(`SIP.run("${fn}",${lit(args || {})})`, r => { let o; try { o = JSON.parse(r); } catch (e) { return no(Error('Premiere n\'a pas répondu (' + r + ').')); } o.err ? no(Error(o.err)) : ok(o.ok); }); });
const halt = () => { if (stop) throw Error('Arrêté. Ce qui est déjà posé reste sur la timeline.'); };
const wait = ms => new Promise(r => setTimeout(r, ms)), say = (m, bad) => { $('msg').textContent = m; $('msg').className = bad ? 'bad' : ''; };
const slug = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/€/g, 'e').toLowerCase().replace(/[^a-z0-9]+/g, '_').replace(/^_|_$/g, '') || 'x';
let count = 0; const stamp = () => Date.now().toString(36) + (count++).toString(36);
const bytes = async c => new Uint8Array(await (await new Promise(r => c.toBlob(r, 'image/png'))).arrayBuffer());
async function folder(I, sub) { const d = (I.project ? IO.dirname(I.project) : I.docs) + '/Style iPhone/' + sub; await IO.mkdir(d.replace(/\\/g, '/')); return d.replace(/\\/g, '/'); }
function size(I) { const f = Math.min(1, 1920 / Math.max(I.w, I.h)); return { W: Math.round(I.w * f), H: Math.round(I.h * f), zoom: 1 / f, fps: I.fps > 31 ? I.fps / 2 : I.fps }; }

// draw n frames, write them, place them as one clip
async function sequence(I, name, sec, dur, track, draw) {
  const Z = size(I), n = Math.max(2, Math.round(dur * Z.fps)), d = await folder(I, 'images/' + name + '_' + stamp()), c = Draw.mk(Z.W, Z.H), x = c.getContext('2d');
  for (let i = 0; i < n; i++) { x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, Z.W, Z.H); draw(x, i, n, Z); await IO.write(`${d}/${name}_${('000' + i).slice(-4)}.png`, await bytes(c)); if (i % 4 == 0) halt(), say(`Création : ${Math.round(i / n * 100)} %`); }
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
const placeWord = async (I, w, sec, dur, track, top, name) => sequence(I, 'texte_' + slug(name || $('word').value), sec, dur, track, (x, i, n, Z) => Draw.drawWord(x, w, i / Z.fps, Z.W, Z.H, top));
async function placeBg(I, sec, dur, track) { const f = `${await folder(I, 'fonds')}/fond_${pick.bg}.mp4`; if (!await IO.size(f)) await IO.copy(`${IO.root}/fonds/bg_${pick.bg}.mp4`, f); return host('place', { path: f, name: 'fond_' + pick.bg, sec, dur, track, zoom: Math.max(I.w / 1080, I.h / 1920) }); }

// ---- ElevenLabs
async function api(method, path, headers, body) {
  const key = $('key').value.trim(); if (!key) throw Error('Colle d\'abord ta clé ElevenLabs dans l\'onglet Voix.');
  const r = await IO.http(method, 'https://api.elevenlabs.io' + path, Object.assign({ 'xi-api-key': key }, headers), body); if (r.status < 300) return r.body;
  let m = ''; try { const d = JSON.parse(new TextDecoder().decode(r.body)).detail; m = typeof d == 'string' ? d : d.message || ''; } catch (e) {}
  throw Error(r.status == 401 ? 'ElevenLabs refuse ta clé : vérifie-la, et qu\'elle autorise cette fonction. ' + m : r.status == 429 ? 'ElevenLabs est occupé ou tes crédits sont finis. ' + m : `Erreur ElevenLabs ${r.status}. ${m}`);
}
const json = u8 => JSON.parse(new TextDecoder().decode(u8));
function multipart(fields, name, u8) {
  const B = '----sip' + stamp(), e = new TextEncoder(), a = [e.encode(Object.entries(fields).map(([k, v]) => `--${B}\r\nContent-Disposition: form-data; name="${k}"\r\n\r\n${v}\r\n`).join('') + `--${B}\r\nContent-Disposition: form-data; name="file"; filename="${name}"\r\nContent-Type: application/octet-stream\r\n\r\n`), u8, e.encode(`\r\n--${B}--\r\n`)], out = new Uint8Array(a.reduce((n, x) => n + x.length, 0)); a.reduce((o, x) => (out.set(x, o), o + x.length), 0); return { body: out, type: 'multipart/form-data; boundary=' + B };
}
const heard = {};     // file already transcribed -> its words (kept on disk too, so credits are spent once)
async function hear(I, path) {
  const n = await IO.size(path), id = slug(path.split(/[\\/]/).pop()) + '_' + n, f = `${await folder(I, 'transcriptions')}/${id}.json`; if (heard[id]) return heard[id]; if (await IO.size(f)) return heard[id] = json(await IO.read(f));
  if (!n) throw Error('Fichier de la voix introuvable : ' + path); if (n > 2e8) throw Error('Ce fichier est très lourd. Exporte seulement la voix en MP3 et pose-la sur une piste audio.');
  say('Transcription de ta voix…'); const m = multipart({ model_id: 'scribe_v2', language_code: 'fr', timestamps_granularity: 'word', tag_audio_events: 'false' }, 'voix' + (path.match(/\.\w+$/) || ['.mp3'])[0], await IO.read(path)), r = json(await api('POST', '/v1/speech-to-text', { 'Content-Type': m.type }, m.body));
  const W = []; for (const w of r.words || []) if (w.type == 'word') { const t = Txt.tokens(w.text); if (t.length) W.push({ w: t.join(' '), s: w.start, e: w.end }); else if (W.length && /^[?!.,:;…]+$/.test(w.text)) W[W.length - 1].w += w.text; }
  if (!W.length) throw Error('Aucune parole entendue dans ce fichier. Sélectionne ta voix, pas la musique.'); await IO.write(f, new TextEncoder().encode(JSON.stringify(W))); return heard[id] = W;
}
// words of the file -> words of the timeline, whatever the cuts in the voice
async function listen(I) {
  const V = await host('voice'), out = []; for (const c of V) { const end = c.in0 + (c.end - c.start) * c.speed; for (const w of await hear(I, c.path)) { const m = (w.s + w.e) / 2; if (m >= c.in0 && m < end) out.push({ w: w.w, s: Math.max(c.start, c.start + (w.s - c.in0) / c.speed), e: Math.min(c.end, c.start + (w.e - c.in0) / c.speed) }); } }
  if (!out.length) throw Error('Aucune parole dans cette partie de la voix.'); setWords(I, out.sort((a, b) => a.s - b.s)); return `${out.length} mots calés sur ta voix.`;
}
function setWords(I, w) { doc = { seq: I.seq, words: w }; lines(); save(); }
function needWords(I) { if (!doc.words.length || doc.seq != I.seq) throw Error('Pas encore de mots pour cette séquence : clique sur Transcrire ma voix, ou donne un SRT.'); }
const style = () => Object.assign({}, Draw.STYLES[pick.st], EDIT[pick.st]);
function lines() {      // editable phrases
  const el = $('lines'); el.textContent = ''; $('count').textContent = doc.words.length ? `${doc.words.length} mots prêts.` : 'Aucun mot pour l\'instant.';
  for (const g of Txt.chunks(doc.words, 'p')) { const d = document.createElement('div'), b = document.createElement('button'), i = document.createElement('input'); let own = g.words; b.className = 'b'; b.textContent = `${Math.floor(g.s / 60)}:${('0' + Math.floor(g.s % 60)).slice(-2)}`; b.title = 'Aller à ce moment'; b.onclick = () => host('goto', { sec: g.s }).catch(e => say(e.message, true)); i.type = 'text'; i.value = g.text; i.setAttribute('aria-label', 'Phrase');
    i.onchange = () => { const at = own.length ? doc.words.indexOf(own[0]) : doc.words.findIndex(w => w.s >= g.s), t = Txt.tokens(i.value), nw = own.length ? Txt.align(own, t) : Txt.spread(t, g.s, g.e); doc.words.splice(at < 0 ? doc.words.length : at, own.length, ...nw); own = nw; $('count').textContent = `${doc.words.length} mots prêts.`; save(); }; d.append(b, i); el.append(d); }
}
async function subtitles(I) {
  needWords(I); const S = style(), Z = size(I), sh = +$('shift').value, snap = x => Math.round(Math.max(0, x + sh) * I.fps) / I.fps, L = Txt.chunks(doc.words, S.mode).map((c, n) => ({ text: Txt.clean(c.text), sec: snap(c.s), end: snap(c.e), n })).filter(c => c.text);
  L.forEach((c, i) => { if (i && c.sec < L[i - 1].sec + 1 / I.fps - 1e-6) c.sec = L[i - 1].sec + 1 / I.fps; }); L.forEach((c, i) => { c.end = Math.max(c.end, c.sec + 1 / I.fps); if (i + 1 < L.length) c.end = Math.min(c.end, L[i + 1].sec); });
  const id = 'mot_' + stamp(), d = await folder(I, 'sous_titres/' + id), seen = {}, paths = [];
  for (const [i, c] of L.entries()) { const k = c.text + (S.key ? '|' + c.n % 4 : ''); if (!seen[k]) { const n = seen[k] = `${id}_${paths.length}m`; await IO.write(`${d}/${n}.png`, await bytes(Draw.caption(c.text, S, Z.W, Z.H, c.n))); paths.push(`${d}/${n}.png`); } c.img = seen[k]; if (i % 10 == 0) halt(), say(`Dessin des mots : ${i + 1} sur ${L.length}`); }
  await host('clearWords'); const track = await host('slot', { top: true, start: L[0].sec, end: L[L.length - 1].end + 12 }), a = Draw.ANIM[S.anim][1]; await host('wordsImport', { paths });
  for (let i = 0; i < L.length; i += 12) { halt(); say(`Pose des sous-titres : ${i + 1} sur ${L.length}`); await host('words', { track, zoom: Z.zoom, y: S.y, keys: a && a(), items: L.slice(i, i + 12).map(c => ({ img: c.img, sec: c.sec, end: c.end })) }); }
  return `${L.length} sous-titres posés sur la piste V${track + 1}.`;
}
async function loud(I) {
  const V = (await host('voice')).filter(c => !/^voix_forte/.test(c.name)); if (!V.length) return 'Ta voix est déjà forte.'; if (V.some(c => Math.abs(c.speed - 1) > .001)) throw Error('Cette voix est accélérée ou ralentie dans Premiere : exporte-la en WAV et remets-la avant.');
  const by = {}; V.forEach(c => (by[c.path] = by[c.path] || []).push(c)); let l; for (const p of Object.keys(by)) { halt(); say('Je rends ta voix plus forte…'); await wait(30); const r = await Loud.process(await IO.read(p)), n = 'voix_forte_' + slug(p.split(/[\\/]/).pop().replace(/\.\w+$/, '')), f = `${await folder(I, 'voix')}/${n}_${stamp()}.wav`; l = r.lufs; await IO.write(f, r.bytes);
    // same words, new file: no second transcription
    const o = heard[slug(p.split(/[\\/]/).pop()) + '_' + await IO.size(p)]; if (o) heard[slug(f.split('/').pop()) + '_' + r.bytes.length] = o, await IO.write(`${await folder(I, 'transcriptions')}/${slug(f.split('/').pop())}_${r.bytes.length}.json`, new TextEncoder().encode(JSON.stringify(o)));
    await host('audio', { path: f, name: n, parts: by[p].map(c => ({ sec: c.start, in0: c.in0, dur: c.end - c.start, off: c.id })) }); }
  return `Voix forte posée (${String(l.toFixed(1)).replace('.', ',')} LUFS).`;
}
async function voices() { const L = json(await api('GET', '/v1/voices')).voices || [], s = $('voices'), was = s.value; s.textContent = ''; for (const v of L) { const o = document.createElement('option'); o.value = v.voice_id; o.textContent = v.name; s.append(o); } if (L.some(v => v.voice_id == was)) s.value = was; save(); return `${L.length} voix chargées.`; }
async function speak(I) {
  const text = $('tts').value.trim(), v = $('voices').value; if (!text) throw Error('Colle ton script d\'abord.'); if (!v) throw Error('Clique sur Charger mes voix, puis choisis-en une.'); say('Création de la voix…');
  const u8 = await api('POST', `/v1/text-to-speech/${encodeURIComponent(v)}?output_format=mp3_44100_128`, { 'Content-Type': 'application/json' }, new TextEncoder().encode(JSON.stringify({ text, model_id: 'eleven_v4' }))), f = `${await folder(I, 'voix')}/voix_${stamp()}.mp3`; await IO.write(f, u8);
  const dur = (await new OfflineAudioContext(1, 48000, 48000).decodeAudioData(u8.slice().buffer)).duration, name = 'voix_' + stamp(); await host('audio', { path: f, name, parts: [{ sec: I.now, in0: 0, dur }] });
  const W = (await hear(I, f)).map(w => ({ w: w.w, s: w.s + I.now, e: w.e + I.now })); setWords(I, Txt.align(W, Txt.tokens(text))); return 'Voix posée, et les mots des sous-titres sont prêts.';
}
const many = (n, w) => `${n} ${w}${n > 1 ? 's' : ''}`;
async function auto(I) {
  const on = i => $(i).checked, done = [], skip = []; if (!['a_loud', 'a_zoom', 'a_word', 'a_tr', 'a_subs'].some(on)) throw Error('Coche au moins une étape.');
  if ((on('a_subs') || on('a_word')) && (doc.seq != I.seq || !doc.words.length)) { await listen(I); }
  if (on('a_loud')) { await loud(I); done.push('voix'); }
  const S = await host('shots'); if (!S.length && (on('a_zoom') || on('a_tr'))) throw Error('Pose d\'abord tes plans sur la timeline.');
  if (on('a_zoom')) { let n = 0; for (const [i, c] of S.entries()) { halt(); if (c.moving) continue; await host('anim', { id: c.id, keys: Draw.MOVE[i % 2 ? 'recul' : 'poussee'][2](c.end - c.start) }); n++; } done.push(many(n, 'zoom')); }
  if (on('a_word')) { const K = Txt.keywords(doc.words); let n = 0; for (const k of K) { halt(); const D = 1.8, sec = Math.round(k.s * I.fps) / I.fps, had = await host('has', { prefix: 'texte_', start: sec, end: sec + D }); if (had) continue; const w = await Draw.word(k.text, k.pal), f = await host('slot', { start: sec, end: sec + D }); await placeWord(I, w, sec, D, f, true, k.text); await sound(I, k.son, sec); n++; } done.push(many(n, 'mot') + ' 3D'); }
  if (on('a_tr')) { const R = ['cover_up', 'zoom_in', 'cover_left', 'zoom_in', 'cover_right'], e = +$('a_each').value; let n = 0; for (const [i, c] of S.entries()) { const p = S[i - 1]; if (!i || i % e || c.start - p.end > .05 || c.end - c.start < .5) continue; halt(); if (await host('has', { prefix: 'trans_', start: c.start - .3, end: c.start + .3 })) continue; await transitionAt(I, R[n++ % R.length], c); } done.push(many(n, 'transition')); }
  if (on('a_subs')) { await subtitles(I); done.push('sous-titres'); } return 'Fini : ' + done.join(', ') + '. Regarde ta vidéo en entier avant de l\'exporter.';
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
  subs: subtitles, listen, loud, voices, speak, auto,
  async fromtext(I) { const file = $('srt').files[0], t = $('txt').value.trim(); let w; if (t) { if (!I.sel.length) throw Error('Sélectionne le clip sur lequel répartir le texte.'); w = Txt.spread(Txt.tokens(t), Math.min(...I.sel.map(s => s.start)), Math.max(...I.sel.map(s => s.end))); } else { if (!file) throw Error('Choisis un fichier SRT ou colle ton texte.'); w = Txt.parseSrt(await file.text()); } if (!w.length) throw Error('Aucun mot trouvé.'); setWords(I, w); return `${w.length} mots prêts.`; },
  async fix(I) { needWords(I); const t = Txt.tokens($('script').value); if (!t.length) throw Error('Colle ton script d\'abord.'); const b = new Set(doc.words.map(w => Txt.bare(w.w))), same = t.filter(x => b.has(Txt.bare(x))).length / t.length; if (same < .4) throw Error('Ce script ne ressemble pas à la voix transcrite. Vérifie que c\'est le bon.'); setWords(I, Txt.align(doc.words, t)); return 'Orthographe corrigée avec ton script.'; },
  async band(I) { const L = [$('b1').value.trim(), $('b2').value.trim()].filter(Boolean); if (!L.length) throw Error('Écris ton bandeau d\'abord.'); const Z = size(I), D = +$('bandur').value, f = `${await folder(I, 'images')}/bandeau_${stamp()}.png`; await IO.write(f, await bytes(Draw.banner(L, pick.bn, Z.W, Z.H))); await host('place', { path: f, name: 'bandeau', sec: I.now, dur: D, track: await host('slot', { start: I.now, end: I.now + D }), zoom: Z.zoom, pos: [.5, .115], keys: [{ p: 'scale', pts: [[0, .9], [.06, 1.04], [.12, 1]] }] }); return 'Bandeau posé.'; },
};
async function run(fn) { if (busy) return; busy = true; stop = false; $('stop').style.display = 'block'; document.querySelectorAll('.go').forEach(b => b.disabled = true); say('En cours…'); try { say(await fn(await host('info'))); } catch (e) { say(e.message || String(e), true); } finally { busy = false; $('stop').style.display = 'none'; document.querySelectorAll('.go').forEach(b => b.disabled = false); } }

// ---- interface
function grid(el, list, key, pre = '') { for (const [id, name] of list) { const b = document.createElement('button'); b.textContent = name; b.dataset.k = key; b.dataset.id = pre + id; b.onclick = () => { pick[key] = pre + id; mark(); if (key == 'st') form(); save(); }; $(el).append(b); } }
function mark() { document.querySelectorAll('.grid button[data-k]').forEach(b => b.classList.toggle('on', pick[b.dataset.k] == b.dataset.id)); t0 = performance.now(); if (body) refresh(); }
function show(id) { tab = id; TABS.forEach(([i]) => $('s_' + i).classList.toggle('on', i == id)); [...$('nav').children].forEach(b => b.classList.toggle('on', b.dataset.t == id)); $('autoson').style.display = /sons|fonds|soustitres|voix|bandeau/.test(id) ? 'none' : ''; t0 = performance.now(); }
let gen = 0; async function refresh() { const n = ++gen; guy = Draw.mascot(body, photo, +$('zoom').value, $('red').checked); const t = $('word').value.trim(), w = t ? await Draw.word(t, pick.pal) : null; if (n == gen) bigWord = w; }
const IDS = ['key', 'shift', 'script', 'tts', 'b1', 'b2', 'bandur', 'a_loud', 'a_zoom', 'a_word', 'a_tr', 'a_each', 'a_subs', 'word', 'top', 'wdur', 'gdur', 'bdur', 'zoom', 'red', 'snd'];
function save() { try { localStorage.sip = JSON.stringify({ pick, edit: EDIT, doc, voices: [...$('voices').options].map(o => [o.value, o.textContent]), voice: $('voices').value, v: IDS.map(i => [i, $(i).type == 'checkbox' ? $(i).checked : $(i).value]), photo: photo && photo.src }); } catch (e) {} }
async function load() { try { const s = JSON.parse(localStorage.sip || 'null'); if (!s) return; Object.assign(pick, s.pick); Object.assign(EDIT, s.edit); if (s.doc) doc = s.doc; (s.voices || []).forEach(([v, n]) => $('voices').append(new Option(n, v))); if (s.voice) $('voices').value = s.voice; s.v.filter(([i]) => $(i)).forEach(([i, v]) => $(i).type == 'checkbox' ? $(i).checked = v : $(i).value = v); if (s.photo) photo = await Draw.img(s.photo); } catch (e) {} }
const outs = () => { ['wdur', 'gdur', 'bdur', 'bandur', 'shift'].forEach(i => $(i + 'v').textContent = String($(i).value).replace('.', ',') + ' s'); $('a_eachv').textContent = $('a_each').value; };
const FILLS = ['#ffffff', '#0b0b0b', '#ffd400', '#39e75f', '#2fd9ff', '#ff3ea5', '#ff3b3b', '#ff9a1f'], C = ['font', 'size', 'y', 'stroke', 'mode', 'casse', 'anim'];
function form() { const S = style(); C.forEach(k => $('c_' + k).value = S[k]); [...$('c_fill').children].forEach(b => b.classList.toggle('on', b.dataset.c == S.fill)); }
function edit(k, v) { (EDIT[pick.st] = EDIT[pick.st] || {})[k] = v; if (k == 'fill') EDIT[pick.st].grad = null; form(); save(); }
const VW = 300, VH = 533, vc = $('view').getContext('2d');
function fond(col) { const c = Draw.mk(VW, VH), x = c.getContext('2d'), P = { blue: ['#2360FB', '#3DE3F8', '#5A2CF9'], green: ['#8CF520', '#52F873', '#F0DD64'] }[col]; x.fillStyle = P[0]; x.fillRect(0, 0, VW, VH); [[.2, .15, P[1]], [.85, .8, P[2]]].forEach(([a, b, k]) => { const g = x.createRadialGradient(a * VW, b * VH, 0, a * VW, b * VH, VH * .6); g.addColorStop(0, k); g.addColorStop(1, k + '00'); x.fillStyle = g; x.fillRect(0, 0, VW, VH); }); return c; }
const drawGuy = (x, s, dy = 0) => { const z = Draw.MASCOT_ZOOM(VH) * s; x.drawImage(guy, VW / 2 - guy.width * z / 2, VH * .525 + dy - guy.height * z / 2, guy.width * z, guy.height * z); };
function sample(k) { const c = fond(k ? 'blue' : 'green'), x = c.getContext('2d'); if (k) { drawGuy(x, 1); Draw.drawWord(x, demoWord, .6, VW, VH, true); } else Draw.drawWord(x, demoWord, .6, VW, VH, false); return c; }
let shown = 0; function loop(n) {
  requestAnimationFrame(loop); if (n - shown < 33 || busy) return; shown = n; const t = (n - t0) / 1000, x = vc; x.setTransform(1, 0, 0, 1, 0, 0); x.globalAlpha = 1; x.clearRect(0, 0, VW, VH);
  if (tab == 'transitions') { const [, D, , f] = Draw.TR[pick.tr], u = t % (D + 1.5) - .5; u < 0 ? x.drawImage(A, 0, 0) : u < D ? f(x, A, B, u / D, VW, VH, 1 / 30 / D) : x.drawImage(B, 0, 0); }
  else if (tab == 'mouvements') { const D = 2, u = t % (D + .5), ks = Draw.MOVE[pick.mv][2](D, VW / VH, .8), g = (p, d) => { const k = ks.find(k => k.p == p); if (!k) return d; const P = k.pts, i = P.findIndex(q => q[0] > u), mix = (a, b, q) => Array.isArray(a) ? a.map((v, j) => v + (b[j] - v) * q) : a + (b - a) * q; return i < 0 ? P[P.length - 1][1] : i == 0 ? P[0][1] : mix(P[i - 1][1], P[i][1], (u - P[i - 1][0]) / (P[i][0] - P[i - 1][0])); }; const s = g('scale', 1), p = g('pos', [0, 0]); x.save(); x.translate(VW / 2 + p[0] * VW, VH / 2 + p[1] * VH); x.rotate(g('rot', 0) * Math.PI / 180); x.scale(s, s); x.drawImage(B, -VW / 2, -VH / 2); x.restore(); }
  else if (tab == 'effets') { const [k, id] = pick.ef.split(':'), E = (k == 'ov' ? Draw.OV : Draw.SHOT)[id], D = E[1], u = t % (D + 1) - .4; x.drawImage(B, 0, 0); if (u >= 0 && u < D) { x.save(); k == 'ov' ? E[3](x, u, VW, VH, D) : E[3](x, B, u / D, VW, VH, 1 / 30 / D); x.restore(); } }
  else if (/soustitres|auto|voix/.test(tab)) { x.drawImage(CLEAN, 0, 0); const S = style(), L = Txt.chunks(doc.words.length ? doc.words.slice(0, 60) : DEMO, S.mode), T0 = L[0].s, T = L[L.length - 1].e - T0, u = T0 + t % (T + .3), n = L.findIndex(c => u >= c.s && u < c.e), c = L[n]; if (c && Txt.clean(c.text)) { const k = [pick.st, JSON.stringify(EDIT[pick.st] || 0), c.text, n % 4].join('|'); if (k != capK) capK = k, cap = Draw.caption(Txt.clean(c.text), S, 540, 960, n); const a = Draw.ANIM[S.anim][1], ks = a ? a() : [], q = (p, d) => { const f = ks.find(z => z.p == p); if (!f) return d; const P = f.pts, i = P.findIndex(z => z[0] > u - c.s); if (i < 0) return P[P.length - 1][1]; if (!i) return P[0][1]; const r = (u - c.s - P[i - 1][0]) / (P[i][0] - P[i - 1][0]), A = P[i - 1][1], B = P[i][1]; return Array.isArray(A) ? A.map((v, j) => v + (B[j] - v) * r) : A + (B - A) * r; }, z = q('scale', 1) * VW / 540, p = q('pos', [0, 0]); x.globalAlpha = q('opacity', 1); x.drawImage(cap, VW / 2 - cap.width * z / 2, (S.y + p[1]) * VH - cap.height * z / 2, cap.width * z, cap.height * z); x.globalAlpha = 1; } }
  else if (tab == 'bandeau') { x.drawImage(CLEAN, 0, 0); const L = [$('b1').value.trim(), $('b2').value.trim()].filter(Boolean); if (L.length) { const b = Draw.banner(L, pick.bn, 540, 960), z = VW / 540; x.drawImage(b, VW / 2 - b.width * z / 2, .115 * VH - b.height * z / 2, b.width * z, b.height * z); } }
  else { x.drawImage(BGC[pick.bg], 0, 0); const D = tab == 'textes' ? +$('wdur').value : 2, u = t % (D + .4); if (tab == 'personnage') drawGuy(x, .25 + .75 * Draw.out3(u / .25), 1.4 * Math.sin(u * 2.2)); if (tab == 'textes' && bigWord) Draw.drawWord(x, bigWord, Math.min(u, D), VW, VH, $('top').checked); }
}
let BGC, CLEAN, cap, capK; const DEMO = Txt.spread(Txt.tokens('Désolé mon frérot, mais tu vas le regretter toute ta vie !'), 0, 3.6);
grid('st', Object.entries(Draw.STYLES).map(([i, v]) => [i, v.nom]), 'st'); grid('bn', [['blanc', 'Blanc'], ['noir', 'Noir'], ['rouge', 'Rouge'], ['jaune', 'Jaune']], 'bn');
for (const [v, n] of Object.entries(Draw.FONTS)) $('c_font').append(new Option(n, v)); for (const [v, n] of Object.entries(Draw.ANIM)) $('c_anim').append(new Option(n[0], v));
for (const c of FILLS) { const b = document.createElement('button'); b.style.background = c; b.dataset.c = c; b.setAttribute('aria-label', 'Couleur ' + c); b.onclick = () => edit('fill', c); $('c_fill').append(b); }
C.forEach(k => $('c_' + k).addEventListener('input', e => edit(k, /size|y$|stroke/.test(k) ? +e.target.value : e.target.value))); $('c_reset').onclick = () => { delete EDIT[pick.st]; form(); save(); }; $('stop').onclick = () => { stop = true; say('J\'arrête…'); };
$('srt').onchange = () => { $('txt').value = ''; if ($('srt').files[0]) run(DO.fromtext); }; $('voices').onchange = save;
grid('tr1', ['cover_up', 'cover_left', 'cover_right', 'zoom_in', 'pixel'].map(i => [i, Draw.TR[i][0]]), 'tr'); grid('tr2', Object.keys(Draw.TR).slice(5).map(i => [i, Draw.TR[i][0]]), 'tr');
grid('mv', Object.entries(Draw.MOVE).map(([i, v]) => [i, v[0]]), 'mv'); grid('ov', Object.entries(Draw.OV).map(([i, v]) => [i, v[0]]), 'ef', 'ov:'); grid('sh', Object.entries(Draw.SHOT).map(([i, v]) => [i, v[0]]), 'ef', 'sh:'); grid('pal', PALS, 'pal'); grid('bg', BGS, 'bg');
for (const [id, [n]] of Object.entries(SONS)) { const b = document.createElement('button'); b.textContent = n; b.onclick = () => run(async I => { await sonAt(I, id, I.now); return 'Son posé.'; }); $('so').append(b); }
for (const [id, n] of TABS) { const b = document.createElement('button'); b.textContent = n; b.dataset.t = id; b.onclick = () => show(id); $('nav').append(b); }
document.querySelectorAll('[data-do]').forEach(b => b.onclick = () => run(DO[b.dataset.do]));
let tm; document.querySelector('main').addEventListener('input', e => { if (/^(photo|srt|txt|c_.*|)$/.test(e.target.id)) return; outs(); clearTimeout(tm); tm = setTimeout(() => { t0 = performance.now(); refresh(); save(); }, 150); }); $('snd').onchange = save;
$('photo').onchange = async e => { const f = e.target.files[0]; if (!f) return; try { const i = await Draw.img(URL.createObjectURL(f)), m = Math.min(i.width, i.height), c = Draw.mk(600, 600); c.getContext('2d').drawImage(i, (i.width - m) / 2, (i.height - m) / 2, m, m, 0, 0, 600, 600); photo = await Draw.img(c.toDataURL('image/png')); refresh(); save(); } catch (x) { say('Cette image ne s\'ouvre pas. Essaie en JPG ou PNG.', true); } };
$('reset').onclick = () => { photo = null; $('photo').value = ''; refresh(); save(); };
(async () => { try {
  const id = cep && cep.getExtensionId ? cep.getExtensionId().split('.').pop() : ''; if (TABS.some(t => t[0] == id)) document.body.classList.add('solo');
  await Promise.all(Object.keys(Draw.FONTS).map(f => '72px ' + f).map(f => document.fonts.load(f, 'É€')));
  body = await Draw.img(BODY); await load(); outs(); form(); lines(); guy = Draw.mascot(body, photo, +$('zoom').value, false); demoWord = await Draw.word('TOP 3', 'violet'); A = sample(0); B = sample(1); CLEAN = fond('blue'); { const x = CLEAN.getContext('2d'); drawGuy(x, 1); } BGC = { bleu: fond('blue'), vert: fond('green') }; await refresh(); mark(); show(TABS.some(t => t[0] == id) ? id : 'auto'); requestAnimationFrame(loop); window.ready = true;
} catch (e) { say('Erreur au démarrage : ' + e.message, true); } })();
}
