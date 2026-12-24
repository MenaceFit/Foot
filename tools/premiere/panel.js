{
const $ = i => document.getElementById(i), cep = window.__adobe_cep__;
const TABS = [['auto', 'Montage auto'], ['plans', 'Plans'], ['voix', 'Voix'], ['soustitres', 'Sous-titres'], ['bandeau', 'Bandeau'], ['fiches', 'Fiches'], ['chaine', 'Enchaînement'], ['transitions', 'Transitions'], ['mouvements', 'Mouvements'], ['effets', 'Effets'], ['flou', 'Flou et pixels'], ['miroir', 'Miroir'], ['assets', 'Assets'], ['textes', 'Textes 3D'], ['personnage', 'Personnage'], ['fonds', 'Fonds'], ['sons', 'SFX'], ['controle', 'Contrôle']];
const PALS = [['violet', 'Violet'], ['bleu', 'Bleu'], ['vert', 'Vert'], ['orange', 'Orange'], ['rouge', 'Rouge']];
const BGS = [['bleu', 'Bleu'], ['vert', 'Vert']];
const SONS = { whoosh: ['Whoosh', .5], pop: ['Pop', .3], ding: ['Ding', 1.2], cash: ['Caisse', 1.2], sparkle: ['Étincelles', 1.2], impact: ['Impact', 1.2], glitch: ['Glitch', .5], riser: ['Montée', .8, 'base', 1], click: ['Clic', .1] };
for (const [i, v] of Object.entries(BANK.sfx)) SONS[i] = v;      // [label, seconds, group, ends on the playhead, own file]
// sounds of the reference, and what replaces them when the panel was built without the bank
const FALL = { ouverture: 'pop', valide: 'ding', zoom_flash: 'impact', bascule: 'glitch', billets: 'cash', alerte: 'impact', couverture: 'whoosh', flash_photo: 'impact', brille: 'sparkle', clic_souris: 'click' }, real = id => SONS[id] ? id : FALL[id];
const ASSETS = Object.assign({}, Draw.AS), chainL = [];
const pick = { tr: 'cover_up', mv: 'poussee', ef: 'ov:flash_vert', pal: 'violet', bg: 'bleu', st: 'iphone', bn: 'blanc', fi: 'produit', ch: 'ouverture', as: 'hausse', so: 'pop', ac: '', fk: 'blur', fv: 'tout' };
const MINE = {}, AT = { x: .5, y: .5 };      // the user's own styles ; target of the circle and arrow
let SEEN = null, prod = null, tries = 0;
const EDIT = {};      // style changes made by the user, per style
let doc = { seq: '', words: [] }, stop = false;
let tab = 'auto', body, photo = null, guy, bigWord = null, demoWord, A, B, busy = false, t0 = 0;

// ---- disk and host access (tests replace window.IO)
const IO = window.IO || (() => { const fs = require('fs'), path = require('path'); return {
  root: decodeURIComponent(location.pathname).replace(/\/[^/]*$/, '').replace(/^\/([A-Za-z]:)/, '$1'),
  mkdir: async d => { d.split(/[\\/]/).reduce((a, b) => { const p = a + '/' + b; if (p != '/' && !/^\/?[A-Za-z]:$/.test(p) && !fs.existsSync(p)) try { fs.mkdirSync(p); } catch (e) { if (!fs.existsSync(p)) throw e; } return p; }); },
  write: async (f, u8) => fs.writeFileSync(f, Buffer.from(u8)), size: async f => { try { return fs.statSync(f).size; } catch (e) { return 0; } },
  list: async d => { try { return fs.readdirSync(d); } catch (e) { return []; } }, remove: async f => fs.unlinkSync(f),
  read: async f => new Uint8Array(fs.readFileSync(f)), copy: async (a, b) => fs.writeFileSync(b, fs.readFileSync(a)), dirname: f => path.dirname(f),
  http: (method, url, headers, body) => new Promise((ok, no) => { const q = require('https').request(url, { method, headers: Object.assign({}, headers, body ? { 'Content-Length': body.length } : {}) }, r => { const p = []; r.on('data', d => p.push(d)); r.on('end', () => ok({ status: r.statusCode, body: new Uint8Array(Buffer.concat(p)) })); r.on('error', no); }); q.on('error', () => no(Error('Pas de connexion à ElevenLabs. Vérifie internet.'))); q.setTimeout(300000, () => q.destroy(Error('trop long'))); q.end(body ? Buffer.from(body) : undefined); }) }; })();
const lit = o => JSON.stringify(o).replace(/[\u007f-\uffff]/g, c => '\\u' + ('000' + c.charCodeAt(0).toString(16)).slice(-4));
const raw = s => new Promise(ok => cep.evalScript(s, ok)), VERSION = '3.5.0';
// Premiere sometimes skips the script named in the manifest: load it ourselves, and say what is wrong when it refuses
let booted = null; const boot = () => booted = booted || (async () => {
  const has = async () => await raw('typeof SIP=="object"?String(SIP.version):""') == VERSION; if (await has()) return; if (await raw('1+1') != '2') throw Error('Le moteur de script de Premiere ne répond pas. Ferme tout Premiere, rouvre-le, ouvre ton projet, puis réessaie.');
  const f = IO.root + '/host.jsx', a = await raw(`try{$.evalFile(new File(${lit(f)}));"ok"}catch(e){"ligne "+e.line+" : "+e.message}`); if (await has()) return;
  let b = ''; try { b = await raw(new TextDecoder().decode(await IO.read(f)) + ';"ok"'); } catch (e) { b = e.message; } if (!await has()) throw Error(`Premiere refuse le script du plugin (${a} / ${b}). Envoie-moi ce message.`);
})().catch(e => { booted = null; throw e; });
const host = async (fn, args) => { if (!cep) throw Error('Ouvre ce panneau dans Premiere Pro.'); await boot(); return call(fn, args); };
const call = (fn, args) => new Promise((ok, no) => { cep.evalScript(`SIP.run("${fn}",${lit(args || {})})`, r => { let o; try { o = JSON.parse(r); } catch (e) { return no(Error('Premiere n\'a pas répondu (' + r + ').')); } o.err ? no(Error(o.err)) : ok(o.ok); }); });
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
async function sound(I, id, sec) { id = real(id); if (!id || !$('snd').checked) return; await sonAt(I, id, sec); }
const sonFile = id => SONS[id][4] || `${IO.root}/sons/${id}.wav`;
async function sonAt(I, id, sec, end) {
  const S = SONS[id], v = +$('vol').value, n = id + (v ? (v < 0 ? '_moins' : '_plus') + Math.abs(v) : ''), d = await folder(I, 'sons'), f = `${d}/${n}.wav`; if (!await IO.size(f)) v ? await IO.write(f, await Loud.louder(await IO.read(sonFile(id)), v)) : await IO.copy(sonFile(id), f);
  await host('sound', { path: f, name: 'son_' + n, sec: Math.max(0, Math.round((end && S[3] ? sec - S[1] : sec) * I.fps) / I.fps), dur: S[1] });
}
let player; async function hearSfx(id) { try { if (player) player.pause(); player = new Audio(URL.createObjectURL(new Blob([await IO.read(sonFile(id))], { type: 'audio/wav' }))); player.volume = Math.min(1, .7 * Math.pow(10, +$('vol').value / 20)); await player.play(); } catch (e) { say('Impossible d\'écouter ce son ici, mais tu peux le poser.', true); } }
// ---- the user's own bank, kept in Documents so a new version of the plugin never erases it
const mybank = async k => { const I = await host('info'), d = `${I.docs.replace(/\\/g, '/')}/Style iPhone/Ma banque/${k}`; await IO.mkdir(d); return d; };
const title = f => f.replace(/\.\w+$/, '').replace(/[_-]+/g, ' ').trim().slice(0, 22) || 'Sans nom', blobImg = u8 => Draw.img(URL.createObjectURL(new Blob([u8])));
let banked = false; async function loadBank() {
  if (banked || !cep) return; const a = await mybank('sfx'), b = await mybank('images'); banked = true;
  for (const f of await IO.list(a)) { const m = f.match(/^(.*)__(\d+)(r?)\.wav$/); if (m) SONS['moi_' + slug(m[1])] = [m[1], m[2] / 100, 'moi', m[3] ? 1 : 0, `${a}/${f}`]; }
  for (const f of await IO.list(b)) if (/\.png$/i.test(f)) try { const v = Draw.own(await blobImg(await IO.read(`${b}/${f}`)), title(f), /rayon|ray|burst/i.test(f) ? 'rayon' : 'pop'); v.file = `${b}/${f}`; ASSETS['moi_' + slug(f)] = v; } catch (e) { continue; } tiles();
}
async function addSfx(files) { const d = await mybank('sfx'); let n = 0; const no = []; for (const f of files) try { const up = /riser|montee|montée/i.test(f.name), r = await Loud.sfx(new Uint8Array(await f.arrayBuffer()), up), t = title(f.name).replace(/[\\/:*?"<>|]/g, ''), id = 'moi_' + slug(t), p = `${d}/${t}__${Math.round(r.dur * 100)}${up ? 'r' : ''}.wav`; if (SONS[id] && SONS[id][4] != p) await IO.remove(SONS[id][4]); await IO.write(p, r.bytes); SONS[id] = [t, r.dur, 'moi', up ? 1 : 0, p]; pick.so = id; n++; } catch (e) { no.push(f.name + ' : ' + e.message); } tiles(); if (!n) throw Error(no[0] || 'Aucun son.'); return `${many(n, 'son')} dans ta banque.` + (no.length ? ' Refusé : ' + no.join(' ; ') : ''); }
async function addImg(files) { const d = await mybank('images'); let n = 0; for (const f of files) { const i = await Draw.img(URL.createObjectURL(f)).catch(() => null); if (!i) continue; const k = Math.min(1, 1600 / Math.max(i.width, i.height)), c = Draw.mk(Math.round(i.width * k), Math.round(i.height * k)); c.getContext('2d').drawImage(i, 0, 0, c.width, c.height); const b = title(f.name).replace(/[\\/:*?"<>|]/g, '') + '.png', v = Draw.own(c, title(f.name), /rayon|ray|burst/i.test(f.name) ? 'rayon' : 'pop'); v.file = `${d}/${b}`; await IO.write(v.file, await bytes(c)); ASSETS[pick.as = 'moi_' + slug(b)] = v; n++; } tiles(); if (!n) throw Error('Ces images ne s\'ouvrent pas. Essaie en PNG ou JPG.'); return `${many(n, 'image')} dans ta banque.`; }
// ---- objects that follow each other
const chainO = () => ({ size: +$('ch_size').value, x: .5, y: +$('ch_y').value, pose: $('ch_pose').checked });
function chainTimes(n, from, seq) { const s = +$('ch_step').value; if ($('ch_how').value == 'reg') return Array.from({ length: n }, (_, i) => i * s); const w = doc.seq == seq ? doc.words.filter(w => w.s > from - .12) : []; if (w.length < n) throw Error('Pas assez de mots après la tête de lecture. Transcris ta voix (onglet Sous-titres), ou choisis un rythme régulier.'); const T = [0]; for (const q of w) if (T.length < n && q.s - from >= T[T.length - 1] + .13) T.push(q.s - from); if (T.length < n) throw Error('Pas assez de mots après la tête de lecture pour tous tes objets.'); return T; }
function chainAdd(im, name) { chainL.push(Object.assign(Draw.object(im), { name })); thumbs(); }
function thumbs() { const el = $('ch_list'); el.textContent = ''; chainL.forEach((o, i) => { const d = document.createElement('div'), b = document.createElement('button'); d.style.backgroundImage = `url(${o.t = o.t || (() => { const c = Draw.mk(120, 140), k = Math.min(120 / o.c.width, 140 / o.c.height); c.getContext('2d').drawImage(o.c, 60 - o.c.width * k / 2, 70 - o.c.height * k / 2, o.c.width * k, o.c.height * k); return c.toDataURL(); })()})`; d.title = o.name + ' (cliquer pour enlever)'; d.onclick = () => { chainL.splice(i, 1); thumbs(); }; b.textContent = i ? '◀ ' + (i + 1) : '1'; b.setAttribute('aria-label', 'Avancer ' + o.name); b.onclick = e => { e.stopPropagation(); if (i) { chainL.splice(i - 1, 0, chainL.splice(i, 1)[0]); thumbs(); } }; d.append(b); el.append(d); }); t0 = performance.now(); }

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
  for (const g of Txt.chunks(doc.words, 'p')) { const d = document.createElement('div'), b = document.createElement('button'), i = document.createElement('input'); let own = g.words; b.className = 'b'; b.textContent = `${Math.floor(g.s / 60)}:${('0' + Math.floor(g.s % 60)).slice(-2)}`; b.title = 'Aller à ce moment'; b.onclick = () => host('head', { sec: g.s }).catch(e => say(e.message, true)); i.type = 'text'; i.value = g.text; i.setAttribute('aria-label', 'Phrase');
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
const cacheId = async (p, n) => slug(p.split(/[\\/]/).pop()) + '_' + (n || await IO.size(p));
async function tight(I) {      // shorter pauses in the voice, words moved with it
  if ((await host('shots')).length) throw Error('Tes plans sont déjà posés : ils ne suivraient plus la voix. Enlève les blancs avant de poser les plans.');
  const V = (await host('voice')).sort((a, b) => a.start - b.start); if (V.some(c => Math.abs(c.speed - 1) > .001)) throw Error('Cette voix est accélérée ou ralentie dans Premiere : exporte-la en WAV et remets-la avant.');
  say('J\'écoute les blancs…'); await wait(30); const U = {}; for (const c of V) U[c.path] = U[c.path] || await IO.read(c.path); const t0 = V[0].start, r = await Loud.tighten(V.map(c => ({ u8: U[c.path], in0: c.in0, dur: c.end - c.start, at: c.start })), +$('keep').value);
  if (r.cut < .15) return 'Ta voix n\'a pas de blanc à enlever.'; const n = V.every(c => /^voix_forte/.test(c.name)) ? 'voix_forte_nette' : 'voix_nette', f = `${await folder(I, 'voix')}/${n}_${stamp()}.wav`, move = w => ({ w: w.w, s: r.map(w.s - t0), e: Math.max(r.map(w.e - t0), r.map(w.s - t0) + .04) }); await IO.write(f, r.bytes);
  const W = []; let all = true; for (const c of V) { const id = await cacheId(c.path), k = `${await folder(I, 'transcriptions')}/${id}.json`, o = heard[id] || (await IO.size(k) ? json(await IO.read(k)) : null); if (!o) { all = false; break; } for (const w of o) { const m = (w.s + w.e) / 2; if (m >= c.in0 && m < c.in0 + c.end - c.start) W.push(move({ w: w.w, s: Math.max(c.start, c.start + w.s - c.in0), e: Math.min(c.end, c.start + w.e - c.in0) })); } }
  if (all && W.length) { const id = await cacheId(f, r.bytes.length); heard[id] = W; await IO.write(`${await folder(I, 'transcriptions')}/${id}.json`, new TextEncoder().encode(JSON.stringify(W))); }
  halt(); await host('audio', { path: f, name: n, parts: [{ sec: t0, in0: 0, dur: r.dur }], off: V.map(c => c.id) }); const old = await host('clearWords'); if (doc.seq == I.seq && doc.words.length) setWords(I, doc.words.map(w => { const m = move(w); return { w: m.w, s: m.s + t0, e: m.e + t0 }; }));
  return `${String(r.cut.toFixed(1)).replace('.', ',')} s de blancs en moins.` + (old ? ' Repose tes sous-titres.' : '');
}
async function plans(I) {
  const V = await host('voice'), R = await host('rushes'); if (!R.length) throw Error('Sélectionne tes rushes dans le panneau Projet, ou range-les dans un chutier appelé Rushes.');
  const end = Math.max(...V.map(c => c.end)), sn = x => Math.round(x * I.fps) / I.fps, W = doc.seq == I.seq ? doc.words : [], B = Txt.cuts(W, +$('p_len').value, 0, end).map(sn), P = Txt.plan(R, B, $('p_how').value, tries++); if (!P.items.length) throw Error('Ces rushes sont trop courts.');
  for (let i = 0; i < P.items.length; i++) { const q = P.items[i], n = P.items[i + 1]; q.sec = sn(q.sec); q.dur = sn((n ? n.sec : end)) - q.sec; } const L = P.items.filter(q => q.dur > .02); await host('planClear'); let miss = 0;
  for (let i = 0; i < L.length; i += 6) { halt(); say(`Pose des plans : ${i + 1} sur ${L.length}`); miss += await host('plans', { items: L.slice(i, i + 6), frame: 1 / I.fps }); }
  let note = ''; if ($('p_mir').checked) { say('Miroir…'); try { await host('mirror', { ids: (await host('shots')).map(c => c.id) }); } catch (e) { note += ' ' + e.message; } }
  if (P.again) note += ' Tes rushes sont courts : certains moments reviennent.'; if (miss) note += ` Taille inconnue pour ${many(miss, 'plan')} : règle leur échelle à la main.`; if (!W.length) note += ' Transcris ta voix d\'abord pour des coupes calées sur les phrases.'; return `${many(L.length, 'plan')} posé${L.length > 1 ? 's' : ''} sur V1.` + note;
}
const targets = async I => { const L = shots(I).length ? shots(I) : await host('shots'); if (!L.length) throw Error('Aucun plan sur la timeline.'); return L.map(c => c.id); };
async function card(I) {
  const k = pick.fi, [, y, son, fn] = Draw.CARD[k], Z = size(I), D = +$('fdur').value, d = cardData(true), f = `${await folder(I, 'images')}/fiche_${k}_${stamp()}.png`; await IO.write(f, await bytes(fn(d, Z.W, Z.H)));
  await host('place', { path: f, name: 'fiche_' + k, sec: I.now, dur: D, track: await host('slot', { track: I.track, start: I.now, end: I.now + D }), zoom: Z.zoom, pos: [.5, y], keys: k == 'etiquette' ? null : k == 'stat' ? Draw.ANIM.pop[1]() : Draw.RISE }); await sound(I, son, I.now); return 'Fiche posée.';
}
function cardData(strict) {
  const v = i => $(i).value.trim(), rows = v('f_rows').split('\n').map(x => x.trim()).filter(Boolean).slice(0, 5), k = pick.fi, need = { produit: v('f_name'), stat: v('f_value'), top: rows.length, etiquette: v('f_tag') }[k]; if (strict && !need) throw Error('Remplis la fiche d\'abord.');
  return { img: prod, name: v('f_name'), price: v('f_price'), rank: v('f_rank'), value: v('f_value') || ' ', label: v('f_label'), title: v('f_title'), rows, shown: Math.min(rows.length, +$('f_shown').value), tag: v('f_tag') || ' ' };
}
function report(L) { const u = $('report'); u.textContent = ''; for (const [ok, t] of L) { const l = document.createElement('li'); l.className = ok ? '' : 'no'; l.textContent = t; u.append(l); } }
async function check(I) {
  const { v, a } = await host('audit'), L = [], add = (ok, y, n) => L.push([!!ok, ok ? y : n]), s1 = x => String(x.toFixed(1)).replace('.', ',') + ' s', S = v.filter(c => !c.ours).sort((x, y) => x.start - y.start), Vo = a.filter(c => !/^son_/.test(c.name)), so = a.filter(c => /^son_/.test(c.name)), end = Math.max(0, ...S.map(c => c.end), ...Vo.map(c => c.end)); if (!v.length && !a.length) throw Error('La timeline est vide.');
  add(I.w == 1080 && I.h == 1920, 'Format 1080 x 1920', `Format ${I.w} x ${I.h} : TikTok attend 1080 x 1920`); add(end >= 60, `Durée ${s1(end)}`, `Durée ${s1(end)} : en dessous d'une minute`);
  let t = 0; const holes = []; for (const c of S) { if (c.start > t + .5 / I.fps) holes.push([t, c.start]); t = Math.max(t, c.end); } if (t < end - .1) holes.push([t, end]); add(!holes.length, 'Aucun trou noir', 'Image noire : ' + holes.slice(0, 4).map(h => `${s1(h[0])} à ${s1(h[1])}`).join(', ') + (holes.length > 4 ? '…' : ''));
  const W = doc.seq == I.seq ? doc.words : [], v0 = Vo.length ? Math.min(...Vo.map(c => c.start)) : 0, first = W.length ? Math.max(v0, W[0].s) : v0; if (!Vo.length) L.push([false, 'Aucune voix']); else { add(first < .3, 'La voix démarre tout de suite', `La voix démarre à ${s1(first)} : enlève le blanc du début (sauf si tu ouvres sur un craquage)`); add(Vo.some(c => /^voix_forte/.test(c.name)), 'Voix forte', 'Voix pas encore passée en voix forte'); }
  const M = v.filter(c => /^mot_/.test(c.name)), ve = Math.max(0, ...Vo.map(c => c.end)); add(M.length, `${many(M.length, 'sous-titre')}`, 'Aucun sous-titre du plugin'); if (M.length && W.length) { const bare = W.filter(w => !M.some(c => c.start < w.e + .1 && c.end > w.s - .1)); add(!bare.length, 'Tous les mots ont leur sous-titre', `${many(bare.length, 'mot')} sans sous-titre, le premier à ${bare.length ? s1(bare[0].s) : ''} : repose-les`); }
  const under = v.filter(c => c.ours && !/^mot_/.test(c.name) && M.some(m => m.track < c.track && m.start < c.end - .01 && m.end > c.start + .01)); if (M.length) add(!under.length, 'Rien ne passe devant les sous-titres', `${many(under.length, 'élément')} devant les sous-titres : repose les sous-titres en dernier`);
  const E = v.filter(c => /^(trans_|effet_|texte_|fiche_)/.test(c.name)).length; add(E <= end / 4 + 1, `Effets bien dosés (${E})`, `${E} effets pour ${s1(end)} : enlèves-en, un toutes les 4 s suffit`); const long = so.filter(c => c.end - c.start > 1.45); add(!long.length, 'Sons courts', `${many(long.length, 'son')} de plus de 1,4 s`);
  const fl = S.filter(c => c.flip).length; if (fl) add(fl == S.length, 'Tous les plans en miroir', `${S.length - fl} plans sur ${S.length} ne sont pas en miroir`); report(L); const n = L.filter(l => !l[0]).length; return n ? `${many(n, 'point')} à regarder.` : 'Tout est bon, tu peux exporter.';
}
async function diag() {        // must answer even when things are broken
  const L = [], t = async (n, f) => { try { const r = await f(); L.push([r !== false, n + (typeof r == 'string' && r ? ' : ' + r : '')]); } catch (e) { L.push([false, n + ' : ' + e.message]); } }; let I;
  await t('Script du plugin', async () => { await boot(); return 'version ' + VERSION; });
  await t('Séquence', async () => { I = await host('info'); return `${I.w} x ${I.h}, ${I.fps.toFixed(2)} images/s, ${I.project ? 'projet enregistré' : 'projet non enregistré'}`; });
  await t('Premiere', async () => { for (const [n, ok, d] of await host('diag')) L.push([ok, n + (d ? ' : ' + d : '')]); return 'répond'; });
  await t('Polices', async () => Object.keys(Draw.FONTS).every(f => document.fonts.check('20px ' + f))); await t('Moteur', async () => (navigator.userAgent.match(/Chrome\/\d+/) || ['?'])[0]);
  if (I) { await t('Écriture sur le disque', async () => { const f = `${await folder(I, 'captures')}/test.txt`; await IO.write(f, new Uint8Array([111, 107])); return await IO.size(f) == 2; }); await t('Capture d\'image', async () => { try { const i = await shot(I.now, 99, await folder(I, 'captures'), 'test_' + stamp()); return `${i.width} x ${i.height}`; } finally { await host('unshoot'); } }); await t('Voix', async () => { const V = await host('voice'), a = await new OfflineAudioContext(1, 48000, 48000).decodeAudioData((await IO.read(V[0].path)).slice().buffer); return `${a.duration.toFixed(1)} s lue`; }); }
  report(L); const n = L.filter(l => !l[0]).length; return n ? `${many(n, 'point')} à corriger : copie le résultat et envoie-le-moi.` : 'Ton Premiere accepte tout.';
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
  const on = i => $(i).checked, done = [], note = []; if (!['a_tight', 'a_plans', 'a_mir', 'a_loud', 'a_zoom', 'a_word', 'a_tr', 'a_subs'].some(on)) throw Error('Coche au moins une étape.');
  let had = (await host('shots')).length; const lay = !had && on('a_plans') && (await host('rushes')).length; if ((on('a_subs') || on('a_word') || lay) && (doc.seq != I.seq || !doc.words.length)) { await listen(I); }
  if (on('a_tight') && !had) { if (/en moins/.test(await tight(I))) done.push('blancs'); }
  if (on('a_loud')) { await loud(I); done.push('voix'); }
  if (lay) { const m = await plans(I); done.push(m.split(' sur V1.')[0]); if (m.split(' sur V1.')[1]) note.push(m.split(' sur V1.')[1].trim()); }
  if (on('a_mir')) try { const L = (await host('shots')).map(c => c.id); if (L.length) await host('mirror', { ids: L }), done.push('miroir'); } catch (e) { note.push(e.message); }
  const S = await host('shots'); if (!S.length && (on('a_zoom') || on('a_tr'))) throw Error('Pose tes plans sur la timeline, ou sélectionne tes rushes dans le panneau Projet.');
  if (on('a_zoom')) { let n = 0; for (const [i, c] of S.entries()) { halt(); if (c.moving) continue; await host('anim', { id: c.id, keys: Draw.MOVE[i % 2 ? 'recul' : 'poussee'][2](c.end - c.start) }); n++; } done.push(many(n, 'zoom')); }
  if (on('a_word')) { const K = Txt.keywords(doc.words); let n = 0; for (const k of K) { halt(); const D = 1.8, sec = Math.round(k.s * I.fps) / I.fps, dup = await host('has', { prefix: 'texte_', start: sec, end: sec + D }); if (dup) continue; const w = await Draw.word(k.text, k.pal), f = await host('slot', { start: sec, end: sec + D }); await placeWord(I, w, sec, D, f, true, k.text); await sound(I, k.son, sec); n++; } done.push(many(n, 'mot') + ' 3D'); }
  if (on('a_tr')) { const R = ['cover_up', 'zoom_in', 'cover_left', 'zoom_in', 'cover_right'], e = +$('a_each').value; let n = 0; for (const [i, c] of S.entries()) { const p = S[i - 1]; if (!i || i % e || c.start - p.end > .05 || c.end - c.start < .5) continue; halt(); if (await host('has', { prefix: 'trans_', start: c.start - .3, end: c.start + .3 })) continue; await transitionAt(I, R[n++ % R.length], c); } done.push(many(n, 'transition')); }
  if (on('a_subs')) { await subtitles(I); done.push('sous-titres'); } return 'Fini : ' + [...new Set(done)].join(', ') + '. ' + note.concat('').join(' ') + 'Regarde ta vidéo en entier avant de l\'exporter.';
}

// what the buttons act on: the selected clips (at the playhead when it is inside, else at their start), or the playhead
const stuck = n => n ? ` Il reste un ancien effet bloqué : clique sur ta vidéo, ouvre « Options d'effet », clique sur « ${n} » (celui sans « hérité ») et appuie sur Suppr. À faire une seule fois.` : '';
const shots = I => I.sel.filter(c => !/^(mot_|texte_|trans_|effet_|fiche_|bandeau|perso)/.test(c.name));
const at = (I, c) => I.now >= c.start - .001 && I.now < c.end - .001 ? I.now : c.start, sec = x => x.toFixed(1).replace('.', ',') + ' s', short = n => '« ' + (n.length > 26 ? n.slice(0, 25) + '…' : n) + ' »';
const on = (fn, each) => async I => { const T = shots(I); if (!T.length) return fn(I); const L = each ? T : T.slice(0, 1); let m; for (const c of L) { halt(); m = await fn(Object.assign({}, I, { now: at(I, c), track: c.track })); } return L.length > 1 ? `Posé sur ${L.length} clips.` : m.replace(/\.$/, ` sur ${short(L[0].name)}, à ${sec(at(I, L[0]))}.`); };
let looking = false; async function look() {      // refresh the target line, when the mouse comes back to the panel
  const el = $('target'), t = tab, place = /effets|assets|textes|personnage|bandeau|fiches|fonds/.test(t); el.style.display = place || /transitions|mouvements|flou|miroir/.test(t) ? '' : 'none'; if (!cep || busy || looking || el.style.display) return; looking = true;
  try { const I = await host('info'), T = shots(I), n = T.length > 1 ? `${T.length} clips sélectionnés` : T.length ? short(T[0].name) : ''; el.textContent = 'Cible : ' + (t == 'transitions' ? (n ? `le début de ${n}` : 'la coupe la plus proche de la tête de lecture') : /flou|miroir/.test(t) ? n || `la vidéo à la tête de lecture (${sec(I.now)})` : t == 'mouvements' ? n || 'aucune. Clique sur un clip dans la timeline' : n ? (T.length > 1 && t != 'effets' ? short(T[0].name) : n) + (T.length > 1 && t == 'effets' ? '' : `, à ${sec(at(I, T[0]))}`) : `la vidéo à la tête de lecture (${sec(I.now)})`); } catch (e) { el.textContent = 'Cible : ' + e.message; } finally { looking = false; }
}

const DO = {
  async transition(I) { const sel = shots(I), cuts = sel.filter(s => s.start > .001); if (sel.length && !cuts.length) throw Error('Ce clip est au tout début : il n\'y a pas de coupe avant lui.'); const L = cuts.length ? cuts : [await host('cut', { now: I.now })]; for (const c of L) await transitionAt(I, pick.tr, c); return L.length > 1 ? L.length + ' transitions posées.' : 'Transition posée.'; },
  async move(I) { if (!I.sel.length) throw Error('Sélectionne au moins un clip.'); const [, son, fn] = Draw.MOVE[pick.mv]; for (const s of I.sel) { const rel = I.now - s.start, D = s.end - s.start; if (/^sec/.test(pick.mv) && (rel < 0 || rel >= D)) throw Error('Place la tête de lecture dans le clip sélectionné.'); await host('anim', { id: s.id, keys: fn(D, I.w / I.h, rel) }); await sound(I, son, pick.mv == 'sortie' ? s.end - .2 : /^sec/.test(pick.mv) ? I.now : s.start); } return 'Animation posée.'; },
  async flip(I, off, all) {
    let L = all ? await host('shots') : shots(I); if (!L.length && !all) L = (await host('shots')).filter(c => I.now >= c.start - .001 && I.now < c.end - .001); if (!L.length) throw Error('Clique sur ta vidéo dans la timeline, ou place la tête de lecture dessus.');
    const r = await host('mirror', { ids: L.map(c => c.id), off: !!off }); return r.done ? `${many(r.done, 'clip')} ${off ? 'à l\'endroit' : 'en miroir'}.` : off ? 'Déjà à l\'endroit.' : 'Déjà en miroir.'; },
  unflip: I => DO.flip(I, true), flipAll: I => DO.flip(I, false, true), unflipAll: I => DO.flip(I, true, true),
  async power(I) {
    let L = I.sel, n = 0; if (!L.length) L = (await host('shots')).filter(c => I.now >= c.start - .001 && I.now < c.end - .001); const s = +$('fl_power').value, w = pick.fk == 'blur' ? 'Flou' : 'Pixels';
    for (const c of L) if (await host('power', { id: c.id, kind: pick.fk, v: Draw.amount(pick.fk, 1, s) }) != null) n++; return n ? `${w} réglé${w == 'Flou' ? '' : 's'} à ${Math.round(s * 100)} % sur ${many(n, 'clip')}.` : `Clique d'abord sur « Poser sur ma vidéo » pour ce clip.`; },
  async veil(I) {
    let left = ''; const V = Draw.VEIL[pick.fv], T = +$('fl_len').value; let L = I.sel, n = 0; if (!L.length) L = (await host('shots')).filter(c => I.now >= c.start - .001 && I.now < c.end - .001); if (!L.length) throw Error('Clique sur ta vidéo dans la timeline, ou place la tête de lecture dessus.');
    for (const c of L) { const D = c.end - c.start, r = I.now - c.start; if (V[1] && (r >= D || r < 0) && !(pick.fv == 'passage' && r < 0)) continue; const pts = Draw.veil(pick.fk, pick.fv, +$('fl_power').value, D, r, Math.min(T, D)); if (!pts) continue; left = await host('filter', { id: c.id, track: c.track, kind: pick.fk, pts }) || left; n++; }
    if (!n) throw Error('Place la tête de lecture dans le clip sélectionné.'); if (pick.fv == 'coup') await sound(I, pick.fk == 'blur' ? 'whoosh' : 'bascule', I.now); if (pick.fv == 'revele') await sound(I, 'pop', I.now); return `${pick.fk == 'blur' ? 'Flou' : 'Pixels'} sur ${many(n, 'clip')}.` + stuck(left); },
  async unveil(I) { let L = I.sel, n = 0, left = ''; if (!L.length) L = (await host('shots')).filter(c => I.now >= c.start - .001 && I.now < c.end - .001); for (const c of L) { const r = await host('unfilter', { id: c.id }); n += r.n; left = r.left || left; } if (left) return stuck(left).trim(); if (!n) throw Error('Pas de flou ni de pixels sur ce clip.'); return 'Image nette. L\'effet reste dans la liste, réglé à zéro.'; },
  async clear(I) { if (!I.sel.length) throw Error('Sélectionne au moins un clip.'); for (const s of I.sel) await host('clear', { id: s.id }); return 'Animation enlevée.'; },
  async effect(I) {
    const [k, id] = pick.ef.split(':');
    if (k == 'ov') { const [, D, son, fn] = Draw.OV[id], f = await host('slot', { track: I.track, start: I.now, end: I.now + D }); await sequence(I, 'effet_' + id, I.now, D, f, (x, i, n, Z) => Draw.aim(x, id, i / Z.fps, Z.W, Z.H, D, AT.x, AT.y, +$('e_size').value)); await sound(I, son, I.now); return 'Effet posé.'; }
    const [, D, son, fn] = Draw.SHOT[id], f = await host('slot', { track: I.track, start: I.now, end: I.now + D }); let a; if (f < 1) throw Error('Place la tête de lecture sur une image.');
    try { a = await shot(I.now, f, await folder(I, 'captures'), stamp()); } finally { await host('unshoot'); }
    await sequence(I, 'effet_' + id, I.now, D, f, (x, i, n, Z) => fn(x, a, (i + 1) / (n + 1), Z.W, Z.H, 1 / (n + 1))); await sound(I, son, I.now); return 'Effet posé.'; },
  async word(I) { const w = await getWord(), D = +$('wdur').value, f = await host('slot', { track: I.track, start: I.now, end: I.now + D }); await placeWord(I, w, I.now, D, f, $('top').checked); await sound(I, 'brille', I.now); return 'Mot 3D posé.'; },
  async guy(I) { const D = +$('gdur').value, f = await host('slot', { track: I.track, start: I.now, end: I.now + D }); await placeGuy(I, I.now, D, f); await sound(I, 'pop', I.now); return 'Personnage posé.'; },
  async bg(I) { const D = +$('bdur').value, f = await host('slot', { track: I.track, start: I.now, end: I.now + D }); await placeBg(I, I.now, D, f); return 'Fond posé.'; },
  async scene(I) {
    const D = Math.max(1.5, +$('gdur').value), n = I.now, w = await getWord(), at = async tr => host('slot', { track: tr, start: n, end: n + D });
    const b = await placeBg(I, n, D, await at(I.track === undefined ? await host('base', { sec: n }) : I.track)), g = await placeGuy(I, n, D, await at(b.track)); await placeWord(I, w, n + .55, D - .55, await at(g.track), true);
    if (n > .001) await transitionAt(I, 'cover_up', { start: n, end: n + D, track: b.track }); await sound(I, 'sparkle', n + .55); return 'Scène posée.'; },
  async grab(I) { const T = shots(I).sort((a, b) => a.start - b.start || a.track - b.track); if (!T.length) throw Error('Sélectionne tes images dans la timeline.'); let n = 0; for (const p of await host('paths', { ids: T.map(c => c.id) })) if (/\.(png|jpe?g|webp|bmp)$/i.test(p.path)) { chainAdd(await blobImg(await IO.read(p.path)), p.name); n++; } if (!n) throw Error('Ces clips ne sont pas des images PNG ou JPG.'); return `${many(n, 'image')} ajoutée${n > 1 ? 's' : ''}. Désactive ou supprime les originaux de la timeline.`; },
  async chain(I) {
    const L = chainL.slice(), id = pick.ch; if (L.length < 2) throw Error('Ajoute au moins deux images à enchaîner.'); const T = chainTimes(L.length, I.now, I.seq), D = T[L.length - 1] + +$('ch_hold').value, o = chainO(), f = await host('slot', { start: I.now, end: I.now + D });
    await sequence(I, 'effet_chaine', I.now, D, f, (x, i, n, Z) => Draw.chain(x, id, L, T, i / Z.fps, Z.W, Z.H, o, Z.fps)); for (const t of T) await sound(I, Draw.CHAIN[id][1], I.now + t); return `${L.length} objets enchaînés.`; },
  async asset(I) {
    const id = pick.as, A = ASSETS[id], back = $('as_back').checked, D = +$('asdur').value, [, kind, share, col, son] = A, hue = pick.ac || col, Z = size(I), e = I.now + D; let track;
    if (back) { const c = shots(I)[0]; if (!c) throw Error('Clique d\'abord, dans la timeline, sur l\'objet qui doit rester devant.'); track = await host('under', { id: c.id, track: c.track, start: I.now, end: e }); } else track = await host('slot', { track: I.track, start: I.now, end: e });
    const px = Math.round(share * +$('as_size').value * Z.H), n = 'effet_asset_' + slug(A[0]);
    if (kind == 'trace') await sequence(I, n, I.now, D, track, (x, i, m, Z) => { const t = i / Z.fps, a = Draw.asset(A, hue, t, px); x.globalAlpha = Math.min(1, (D - t) / .1); x.drawImage(a, AT.x * Z.W - px / 2, AT.y * Z.H - px / 2); x.globalAlpha = 1; });
    else { const f = `${await folder(I, 'images')}/${n}_${stamp()}.png`; await IO.write(f, await bytes(Draw.asset(A, hue, 1, px))); await host('place', { path: f, name: n, sec: I.now, dur: D, track, zoom: Z.zoom, pos: [AT.x, AT.y], keys: Draw.assetKeys(kind, D) }); }
    await sound(I, son, I.now); return 'Asset posé.'; },
  async sfx(I) { const S = SONS[pick.so]; if (!S) throw Error('Choisis un son.'); await sonAt(I, pick.so, I.now, true); return `« ${S[0]} » posé.`; },
  tight, plans, card, check, diag,
  async mirror(I) { const r = await host('mirror', { ids: await targets(I) }); return r.done ? `${many(r.done, 'plan')} en miroir.` : 'Ces plans sont déjà en miroir.'; },
  async fill(I) { const r = await host('fill', { ids: await targets(I) }); return `${many(r.done, 'plan')} en plein écran.` + (r.no ? ` ${r.no} laissé${r.no > 1 ? 's' : ''} : déjà animé${r.no > 1 ? 's' : ''}, ou taille inconnue.` : ''); },
  async see(I) { try { SEEN = await shot(I.now, 99, await folder(I, 'captures'), stamp()); } finally { await host('unshoot'); } return 'Clique dans l\'aperçu, à l\'endroit à montrer.'; },
  async srt(I) { needWords(I); const f = `${await folder(I, 'sous_titres')}/sous_titres_${stamp()}.srt`; await IO.write(f, new TextEncoder().encode(Txt.srt(doc.words, style().mode))); return 'Fichier créé : ' + f; },
  subs: subtitles, listen, loud, voices, speak, auto,
  async fromtext(I) { const file = $('srt').files[0], t = $('txt').value.trim(); let w; if (t) { if (!I.sel.length) throw Error('Sélectionne le clip sur lequel répartir le texte.'); w = Txt.spread(Txt.tokens(t), Math.min(...I.sel.map(s => s.start)), Math.max(...I.sel.map(s => s.end))); } else { if (!file) throw Error('Choisis un fichier SRT ou colle ton texte.'); w = Txt.parseSrt(await file.text()); } if (!w.length) throw Error('Aucun mot trouvé.'); setWords(I, w); return `${w.length} mots prêts.`; },
  async fix(I) { needWords(I); const t = Txt.tokens($('script').value); if (!t.length) throw Error('Colle ton script d\'abord.'); const b = new Set(doc.words.map(w => Txt.bare(w.w))), same = t.filter(x => b.has(Txt.bare(x))).length / t.length; if (same < .4) throw Error('Ce script ne ressemble pas à la voix transcrite. Vérifie que c\'est le bon.'); setWords(I, Txt.align(doc.words, t)); return 'Orthographe corrigée avec ton script.'; },
  async band(I) { const L = [$('b1').value.trim(), $('b2').value.trim()].filter(Boolean); if (!L.length) throw Error('Écris ton bandeau d\'abord.'); const Z = size(I), D = +$('bandur').value, f = `${await folder(I, 'images')}/bandeau_${stamp()}.png`; await IO.write(f, await bytes(Draw.banner(L, pick.bn, Z.W, Z.H))); await host('place', { path: f, name: 'bandeau', sec: I.now, dur: D, track: await host('slot', { track: I.track, start: I.now, end: I.now + D }), zoom: Z.zoom, pos: [.5, .115], keys: [{ p: 'scale', pts: [[0, .9], [.06, 1.04], [.12, 1]] }] }); return 'Bandeau posé.'; },
};
for (const k of ['effect', 'word', 'guy', 'bg', 'scene', 'band', 'card', 'asset']) DO[k] = on(DO[k], k == 'effect');
async function run(fn) { if (busy) return; busy = true; stop = false; $('stop').style.display = 'block'; document.querySelectorAll('.go').forEach(b => b.disabled = true); say('En cours…'); try { say(await fn(fn == diag ? null : await host('info'))); } catch (e) { say(e.message || String(e), true); } finally { busy = false; loadBank().catch(() => {}); $('stop').style.display = 'none'; document.querySelectorAll('.go').forEach(b => b.disabled = false); look(); } }

// ---- interface
function grid(el, list, key, pre = '') { for (const [id, name] of list) { const b = document.createElement('button'); b.textContent = name; b.dataset.k = key; b.dataset.id = pre + id; b.onclick = () => { pick[key] = pre + id; mark(); if (key == 'st') form(); save(); }; $(el).append(b); } }
function mine() { document.querySelectorAll('#st [data-my]').forEach(b => b.remove()); for (const [i, v] of Object.entries(MINE)) { Draw.STYLES[i] = v; grid('st', [[i, v.nom]], 'st'); $('st').lastChild.dataset.my = 1; } if (!Draw.STYLES[pick.st]) pick.st = 'iphone'; }
function mark() { document.querySelectorAll('[data-f]').forEach(d => d.style.display = d.dataset.f == pick.fi ? '' : 'none'); const aimed = Draw.AIM.has(pick.ef.slice(3)); $('aimbox').style.display = aimed ? '' : 'none'; $('view').classList.toggle('aim', aimed && tab == 'effets' || tab == 'assets'); document.querySelectorAll('.grid button[data-k]').forEach(b => b.classList.toggle('on', pick[b.dataset.k] == b.dataset.id)); outs(); document.querySelectorAll('[data-ac]').forEach(b => b.classList.toggle('on', b.dataset.ac == pick.ac)); t0 = performance.now(); if (body) refresh(); }
function show(id) { tab = id; mark(); TABS.forEach(([i]) => $('s_' + i).classList.toggle('on', i == id)); [...$('nav').children].forEach(b => b.classList.toggle('on', b.dataset.t == id)); $('autoson').style.display = /fonds|soustitres|voix|bandeau|plans|controle/.test(id) ? 'none' : ''; t0 = performance.now(); look(); }
let gen = 0; async function refresh() { const n = ++gen; guy = Draw.mascot(body, photo, +$('zoom').value, $('red').checked); const t = $('word').value.trim(), w = t ? await Draw.word(t, pick.pal) : null; if (n == gen) bigWord = w; }
const IDS = ['fl_power', 'fl_len', 'vol', 'ch_how', 'ch_step', 'ch_hold', 'ch_size', 'ch_y', 'ch_pose', 'as_size', 'asdur', 'as_back', 'p_len', 'p_how', 'p_mir', 'keep', 'e_size', 'fdur', 'f_name', 'f_price', 'f_rank', 'f_value', 'f_label', 'f_title', 'f_rows', 'f_shown', 'f_tag', 'a_tight', 'a_plans', 'a_mir', 'key', 'shift', 'script', 'tts', 'b1', 'b2', 'bandur', 'a_loud', 'a_zoom', 'a_word', 'a_tr', 'a_each', 'a_subs', 'word', 'top', 'wdur', 'gdur', 'bdur', 'zoom', 'red', 'snd'];
function save() { try { localStorage.sip = JSON.stringify({ pick, mine: MINE, edit: EDIT, doc, voices: [...$('voices').options].map(o => [o.value, o.textContent]), voice: $('voices').value, v: IDS.map(i => [i, $(i).type == 'checkbox' ? $(i).checked : $(i).value]), photo: photo && photo.src }); } catch (e) {} }
async function load() { try { const s = JSON.parse(localStorage.sip || 'null'); if (!s) return; Object.assign(pick, s.pick); Object.assign(EDIT, s.edit); Object.assign(MINE, s.mine); mine(); if (s.doc) doc = s.doc; (s.voices || []).forEach(([v, n]) => $('voices').append(new Option(n, v))); if (s.voice) $('voices').value = s.voice; s.v.filter(([i]) => $(i)).forEach(([i, v]) => $(i).type == 'checkbox' ? $(i).checked = v : $(i).value = v); if (s.photo) photo = await Draw.img(s.photo); } catch (e) {} }
const VEILH = {"tout": "L'effet reste sur le clip en entier.", "debut": "Le clip commence caché et devient net.", "fin": "Le clip se cache à la fin, bien avant une coupe.", "revele": "Caché depuis le début du clip, l'objet se dévoile à la tête de lecture.", "coup": "Un choc rapide à la tête de lecture.", "passage": "Caché à partir de la tête de lecture, pendant la durée choisie."};
const outs = () => { ['wdur', 'gdur', 'bdur', 'bandur', 'shift', 'fdur', 'p_len', 'keep'].forEach(i => $(i + 'v').textContent = String($(i).value).replace('.', ',') + ' s'); ['ch_step', 'ch_hold', 'asdur', 'fl_len'].forEach(i => $(i + 'v').textContent = (+$(i).value).toFixed(2).replace(/0$/, '').replace('.', ',') + ' s'); $('ch_stepl').style.display = $('ch_how').value == 'reg' ? '' : 'none'; $('fl_powerv').textContent = Math.round($('fl_power').value * 100) + ' %'; $('fl_lenl').style.display = pick.fv == 'tout' ? 'none' : ''; $('fl_help').textContent = VEILH[pick.fv]; $('volv').textContent = (+$('vol').value > 0 ? '+' : '') + $('vol').value + ' dB'; $('a_eachv').textContent = $('a_each').value; $('f_shownv').textContent = $('f_shown').value; };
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
  else if (tab == 'effets') { const [k, id] = pick.ef.split(':'), E = (k == 'ov' ? Draw.OV : Draw.SHOT)[id], D = E[1], u = t % (D + 1) - .4, pic = SEEN || B; x.drawImage(pic, 0, 0, VW, VH); if (u >= 0 && u < D) { x.save(); k == 'ov' ? Draw.aim(x, id, u, VW, VH, D, AT.x, AT.y, +$('e_size').value) : E[3](x, pic, u / D, VW, VH, 1 / 30 / D); x.restore(); } }
  else if (tab == 'flou') { const D = 3, u = t % (D + .3), P = Draw.veil(pick.fk, pick.fv, +$('fl_power').value, D, 1.2, Math.min(+$('fl_len').value, D)); Draw.veiled(x, SEEN || B, pick.fk, Draw.lerp(P, Math.min(u, D)), VW, VH); }
  else if (tab == 'miroir') { x.save(); if (t % 2.4 > .8) { x.translate(VW, 0); x.scale(-1, 1); } x.drawImage(SEEN || B, 0, 0, VW, VH); x.restore(); }
  else if (tab == 'chaine') { x.drawImage(CLEAN2, 0, 0); const L = chainL.length > 1 ? chainL : DEMOL, s = +$('ch_step').value, T = L.map((_, i) => i * ($('ch_how').value == 'reg' ? s : .3)), D = T[T.length - 1] + +$('ch_hold').value; Draw.chain(x, pick.ch, L, T, Math.round(t % D * 30) / 30, VW, VH, chainO()); }
  else if (tab == 'assets') { const A = ASSETS[pick.as], D = +$('asdur').value, u = t % (D + .3), back = $('as_back').checked, o = () => { if (u >= D) return; const px = A[2] * +$('as_size').value * VH, tr = A[1] == 'trace', k = [pick.as, pick.ac, px].join(); if (tr || k != asK) asC = Draw.asset(A, pick.ac || A[3], tr ? u : 1, Math.round(px * 2)), asK = tr ? '' : k; const K = tr ? [] : Draw.assetKeys(A[1], D), q = (p, d) => { const f = K.find(z => z.p == p); if (!f) return d; const P = f.pts, i = P.findIndex(z => z[0] > u); return i < 0 ? P[P.length - 1][1] : i ? P[i - 1][1] + (P[i][1] - P[i - 1][1]) * (u - P[i - 1][0]) / (P[i][0] - P[i - 1][0]) : P[0][1]; }; x.save(); x.globalAlpha = q('opacity', 1); x.translate(AT.x * VW, AT.y * VH); x.rotate(q('rot', 0) * Math.PI / 180); x.scale(q('scale', 1) * px / asC.width, q('scale', 1) * px / asC.width); x.drawImage(asC, -asC.width / 2, -asC.height / 2); x.restore(); }; x.drawImage(back ? CLEAN2 : SEEN || CLEAN, 0, 0, VW, VH); o(); if (back) drawGuy(x, 1); }
  else if (tab == 'fiches') { x.drawImage(CLEAN, 0, 0); const [, y, , fn] = Draw.CARD[pick.fi], k = JSON.stringify([pick.fi, cardData()]) + (prod ? prod.src : ''); if (k != cardK) cardK = k, cardC = fn(cardData(), 540, 960); const z = VW / 540; x.drawImage(cardC, VW / 2 - cardC.width * z / 2, y * VH - cardC.height * z / 2, cardC.width * z, cardC.height * z); }
  else if (/soustitres|auto|voix|plans|controle/.test(tab)) { x.drawImage(CLEAN, 0, 0); const S = style(), L = Txt.chunks(doc.words.length ? doc.words.slice(0, 60) : DEMO, S.mode), T0 = L[0].s, T = L[L.length - 1].e - T0, u = T0 + t % (T + .3), n = L.findIndex(c => u >= c.s && u < c.e), c = L[n]; if (c && Txt.clean(c.text)) { const k = [pick.st, JSON.stringify(EDIT[pick.st] || 0), c.text, n % 4].join('|'); if (k != capK) capK = k, cap = Draw.caption(Txt.clean(c.text), S, 540, 960, n); const a = Draw.ANIM[S.anim][1], ks = a ? a() : [], q = (p, d) => { const f = ks.find(z => z.p == p); if (!f) return d; const P = f.pts, i = P.findIndex(z => z[0] > u - c.s); if (i < 0) return P[P.length - 1][1]; if (!i) return P[0][1]; const r = (u - c.s - P[i - 1][0]) / (P[i][0] - P[i - 1][0]), A = P[i - 1][1], B = P[i][1]; return Array.isArray(A) ? A.map((v, j) => v + (B[j] - v) * r) : A + (B - A) * r; }, z = q('scale', 1) * VW / 540, p = q('pos', [0, 0]); x.globalAlpha = q('opacity', 1); x.drawImage(cap, VW / 2 - cap.width * z / 2, (S.y + p[1]) * VH - cap.height * z / 2, cap.width * z, cap.height * z); x.globalAlpha = 1; } }
  else if (tab == 'bandeau') { x.drawImage(CLEAN, 0, 0); const L = [$('b1').value.trim(), $('b2').value.trim()].filter(Boolean); if (L.length) { const b = Draw.banner(L, pick.bn, 540, 960), z = VW / 540; x.drawImage(b, VW / 2 - b.width * z / 2, .115 * VH - b.height * z / 2, b.width * z, b.height * z); } }
  else { x.drawImage(BGC[pick.bg], 0, 0); const D = tab == 'textes' ? +$('wdur').value : 2, u = t % (D + .4); if (tab == 'personnage') drawGuy(x, .25 + .75 * Draw.out3(u / .25), 1.4 * Math.sin(u * 2.2)); if (tab == 'textes' && bigWord) Draw.drawWord(x, bigWord, Math.min(u, D), VW, VH, $('top').checked); }
}
let asC, asK, CLEAN2, DEMOL, BGC, CLEAN, cap, capK, cardC, cardK; const DEMO = Txt.spread(Txt.tokens('Désolé mon frérot, mais tu vas le regretter toute ta vie !'), 0, 3.6);
grid('st', Object.entries(Draw.STYLES).map(([i, v]) => [i, v.nom]), 'st'); grid('bn', [['blanc', 'Blanc'], ['noir', 'Noir'], ['rouge', 'Rouge'], ['jaune', 'Jaune']], 'bn');
for (const [v, n] of Object.entries(Draw.FONTS)) $('c_font').append(new Option(n, v)); for (const [v, n] of Object.entries(Draw.ANIM)) $('c_anim').append(new Option(n[0], v));
for (const c of FILLS) { const b = document.createElement('button'); b.style.background = c; b.dataset.c = c; b.setAttribute('aria-label', 'Couleur ' + c); b.onclick = () => edit('fill', c); $('c_fill').append(b); }
C.forEach(k => $('c_' + k).addEventListener('input', e => edit(k, /size|y$|stroke/.test(k) ? +e.target.value : e.target.value))); $('c_reset').onclick = () => { delete EDIT[pick.st]; form(); save(); }; $('mysave').onclick = () => { const n = $('myname').value.trim(); if (!n) return say('Donne un nom à ton style.', true); const i = 'my_' + slug(n); MINE[i] = Object.assign({}, style(), { nom: n }); delete EDIT[i]; mine(); pick.st = i; mark(); form(); save(); say('Style « ' + n + ' » enregistré.'); };
$('mydel').onclick = () => { const i = pick.st; if (!MINE[i]) return say('Choisis d\'abord un de tes styles.', true); delete MINE[i]; delete EDIT[i]; delete Draw.STYLES[i]; mine(); mark(); form(); save(); say('Style supprimé.'); };
$('view').onclick = e => { if (tab != 'assets' && (tab != 'effets' || !Draw.AIM.has(pick.ef.slice(3)))) return; const b = $('view').getBoundingClientRect(); AT.x = (e.clientX - b.left) / b.width; AT.y = (e.clientY - b.top) / b.height; t0 = performance.now() - 300; };
$('copy').onclick = () => { const t = [...$('report').children].map(l => (l.className ? '! ' : 'OK ') + l.textContent).join('\n'); if (!t) return say('Lance d\'abord le test.', true); const a = document.createElement('textarea'); a.value = t; document.body.append(a); a.select(); const ok = document.execCommand('copy'); a.remove(); say(ok ? 'Copié.' : 'Sélectionne le texte et copie-le.', !ok); };
$('f_img').onchange = async e => { const f = e.target.files[0]; if (!f) return; try { prod = await Draw.img(URL.createObjectURL(f)); } catch (x) { say('Cette image ne s\'ouvre pas. Essaie en JPG ou PNG.', true); } };
document.documentElement.addEventListener('mouseenter', look); window.addEventListener('focus', look);
$('stop').onclick = () => { stop = true; say('J\'arrête…'); };
$('srt').onchange = () => { $('txt').value = ''; if ($('srt').files[0]) run(DO.fromtext); }; $('voices').onchange = save;
grid('fi', Object.entries(Draw.CARD).map(([i, v]) => [i, v[0]]), 'fi'); grid('tr1', ['cover_up', 'cover_left', 'cover_right', 'zoom_in', 'pixel'].map(i => [i, Draw.TR[i][0]]), 'tr'); grid('tr2', Object.keys(Draw.TR).slice(5).map(i => [i, Draw.TR[i][0]]), 'tr');
grid('mv', Object.entries(Draw.MOVE).map(([i, v]) => [i, v[0]]), 'mv'); grid('ov', Object.entries(Draw.OV).map(([i, v]) => [i, v[0]]), 'ef', 'ov:'); grid('sh', Object.entries(Draw.SHOT).map(([i, v]) => [i, v[0]]), 'ef', 'sh:'); grid('pal', PALS, 'pal'); grid('bg', BGS, 'bg');
for (const [i, v] of Object.entries(BANK.assets)) IO.read(`${IO.root}/${BANK.dir}${i}.png`).then(blobImg).then(m => { ASSETS[i] = Draw.own(m, v[0], v[1]); tiles(); }).catch(() => {});
function tiles() {      // sounds and assets, by group
  const group = (el, name, cls) => { const h = document.createElement('h3'), g = document.createElement('div'); h.textContent = name; g.className = 'grid ' + (cls || ''); el.append(h, g); return g; }, S = $('so_list'), A = $('as_list'); S.textContent = A.textContent = ''; asK = '';
  const drop = async (o, id, f, back) => { if (!f) throw Error('Ce modèle est fourni avec le plugin : je ne le supprime pas.'); await IO.remove(f); delete o[id]; back(); tiles(); return 'Supprimé de ta banque.'; };
  for (const [g, n] of [['moi', 'Mes ajouts'], ['ref', 'De la vidéo iPhone'], ['banque', 'Ma banque'], ['base', 'De base']]) { const L = Object.entries(SONS).filter(([, v]) => (v[2] || 'base') == g); if (!L.length) continue; const e = group(S, n); for (const [id, v] of L) { const b = document.createElement('button'); b.textContent = '▶ ' + v[0]; b.dataset.k = 'so'; b.dataset.id = id; b.onclick = () => { if ($('so_del').checked) return runLocal(() => drop(SONS, id, v[4], () => pick.so = 'pop')); pick.so = id; mark(); hearSfx(id); save(); }; b.ondblclick = () => { if (!$('so_del').checked) run(DO.sfx); }; e.append(b); } }
  const own = i => /^moi_/.test(i) ? 0 : /^t_/.test(i) ? 1 : 2; ['Mes ajouts', 'Tes images', 'Dans le même style'].forEach((n, k) => { const L = Object.entries(ASSETS).filter(([i]) => own(i) == k); if (!L.length) return; const e = group(A, n, 'pics'); for (const [id, v] of L) { const b = document.createElement('button'), s = document.createElement('span'); s.textContent = v[0]; b.append(Draw.asset(v, v[3], 1, 92), s); b.dataset.k = 'as'; b.dataset.id = id; b.onclick = () => { if ($('as_del').checked) return runLocal(() => drop(ASSETS, id, v.file, () => pick.as = 'hausse')); pick.as = id; $('as_back').checked = /rayon|halo/.test(v[1]); mark(); save(); }; e.append(b); } });
  if (!SONS[pick.so]) pick.so = 'pop'; if (!ASSETS[pick.as]) pick.as = 'hausse'; mark();
}
const force = () => { if (!cep) return; if (busy) { clearTimeout(force.t); force.t = setTimeout(force, 150); return; } run(DO.power); };
$('fl_power').addEventListener('change', force); for (const [n, v] of [['Léger', .2], ['Moyen', .5], ['Fort', .75], ['Max', 1]]) { const b = document.createElement('button'); b.textContent = n; b.onclick = () => { $('fl_power').value = v; outs(); save(); force(); }; $('fl_pre').append(b); }
const runLocal = fn => run(fn); grid('fk', [['blur', 'Flou'], ['pixel', 'Pixels']], 'fk'); grid('fv', Object.entries(Draw.VEIL).map(([i, v]) => [i, v[0]]), 'fv');
 grid('ch', Object.entries(Draw.CHAIN).map(([i, v]) => [i, v[0]]), 'ch');
for (const [id, c] of [['', ''], ...Object.entries(Draw.COL)]) { const b = document.createElement('button'); b.style.background = c || 'conic-gradient(#2bff00,#ffc62e,#ff1414,#c03cff,#2f8bff,#2bff00)'; b.title = id || 'couleur d\'origine'; b.setAttribute('aria-label', id || 'couleur d\'origine'); b.dataset.ac = id; b.onclick = () => { pick.ac = id; mark(); save(); }; $('as_col').append(b); }
$('ch_files').onchange = async e => { const no = []; for (const f of [...e.target.files]) try { chainAdd(await Draw.img(URL.createObjectURL(f)), f.name); } catch (x) { no.push(f.name); } e.target.value = ''; say(no.length ? 'Image refusée : ' + no.join(', ') : `${many(chainL.length, 'objet')} prêt${chainL.length > 1 ? 's' : ''}.`, no.length); };
$('so_files').onchange = e => { const L = [...e.target.files]; e.target.value = ''; if (L.length) run(() => addSfx(L)); }; $('as_files').onchange = e => { const L = [...e.target.files]; e.target.value = ''; if (L.length) run(() => addImg(L)); };
for (const [id, n] of TABS) { const b = document.createElement('button'); b.textContent = n; b.dataset.t = id; b.onclick = () => show(id); $('nav').append(b); }
document.querySelectorAll('[data-do]').forEach(b => b.onclick = () => run(DO[b.dataset.do]));
let tm; document.querySelector('main').addEventListener('input', e => { if (/^(photo|srt|txt|c_.*|f_img|myname|ch_files|so_files|as_files|so_del|as_del|)$/.test(e.target.id)) return; outs(); clearTimeout(tm); tm = setTimeout(() => { t0 = performance.now(); refresh(); save(); }, 150); }); $('snd').onchange = save;
$('photo').onchange = async e => { const f = e.target.files[0]; if (!f) return; try { const i = await Draw.img(URL.createObjectURL(f)), m = Math.min(i.width, i.height), c = Draw.mk(600, 600); c.getContext('2d').drawImage(i, (i.width - m) / 2, (i.height - m) / 2, m, m, 0, 0, 600, 600); photo = await Draw.img(c.toDataURL('image/png')); refresh(); save(); } catch (x) { say('Cette image ne s\'ouvre pas. Essaie en JPG ou PNG.', true); } };
$('reset').onclick = () => { photo = null; $('photo').value = ''; refresh(); save(); };
(async () => { try {
  const id = cep && cep.getExtensionId ? cep.getExtensionId().split('.').pop() : ''; if (TABS.some(t => t[0] == id)) document.body.classList.add('solo');
  await Promise.all(Object.keys(Draw.FONTS).map(f => '72px ' + f).map(f => document.fonts.load(f, 'É€')));
  body = await Draw.img(BODY); await load(); tiles(); outs(); form(); lines(); guy = Draw.mascot(body, photo, +$('zoom').value, false); demoWord = await Draw.word('TOP 3', 'violet'); A = sample(0); B = sample(1); CLEAN = fond('blue'); { const x = CLEAN.getContext('2d'); drawGuy(x, 1); } CLEAN2 = fond('blue'); DEMOL = [['#f4f1ec', '#5fd0ff'], ['#3c3d42', '#c9b8ff'], ['#d7dadf', '#12345a']].map(([a, b]) => { const c = Draw.mk(520, 660), x = c.getContext('2d'), r = (X, Y, w, h, q, f) => { x.fillStyle = f; x.beginPath(); x.moveTo(X + q, Y); x.arcTo(X + w, Y, X + w, Y + h, q); x.arcTo(X + w, Y + h, X, Y + h, q); x.arcTo(X, Y + h, X, Y, q); x.arcTo(X, Y, X + w, Y, q); x.fill(); }; r(0, 0, 330, 640, 54, a); r(190, 20, 320, 640, 54, '#0b0b0d'); r(202, 32, 296, 616, 44, b); r(24, 24, 120, 120, 34, 'rgba(0,0,0,.18)'); r(38, 38, 42, 42, 21, '#111'); r(88, 88, 42, 42, 21, '#111'); return Draw.object(c); }); BGC = { bleu: fond('blue'), vert: fond('green') }; await refresh(); mark(); show(TABS.some(t => t[0] == id) ? id : 'auto'); requestAnimationFrame(loop); window.ready = true; loadBank().catch(() => {});
} catch (e) { say('Erreur au démarrage : ' + e.message, true); } })();
}
