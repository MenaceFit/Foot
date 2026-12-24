// Premiere side (ExtendScript, ES3). Called by panel.js through SIP.run(name, args).
var SIP = {};
SIP.base = {};          // nodeId -> static motion values before we animated the clip
SIP.TPS = 254016000000; // ticks per second

SIP.json = function (v) {
    var i, a, t = typeof v;
    if (v === null || t === "undefined") { return "null"; }
    if (t === "number") { return isFinite(v) ? String(v) : "null"; }
    if (t === "boolean") { return String(v); }
    if (t === "string") {
        a = "\"";
        for (i = 0; i < v.length; i++) {
            var c = v.charCodeAt(i);
            if (c < 32 || c > 126 || c === 34 || c === 92) { a += "\\u" + ("000" + c.toString(16)).slice(-4); } else { a += v.charAt(i); }
        }
        return a + "\"";
    }
    a = [];
    if (v instanceof Array) {
        for (i = 0; i < v.length; i++) { a.push(SIP.json(v[i])); }
        return "[" + a.join(",") + "]";
    }
    for (i in v) { if (v.hasOwnProperty(i)) { a.push(SIP.json(i) + ":" + SIP.json(v[i])); } }
    return "{" + a.join(",") + "}";
};
SIP.run = function (name, args) {
    try { return SIP.json({ ok: SIP.fn[name](args) }); } catch (e) { return SIP.json({ err: String(e.message || e), line: e.line || 0 }); }
};
SIP.seq = function () {
    var s = app.project.activeSequence;
    if (!s) { throw new Error("Ouvre d'abord une séquence dans la timeline."); }
    return s;
};
SIP.time = function (sec) { var t = new Time(); t.seconds = sec; return t; };
SIP.over = function (track, a, b) {     // does this track hold a clip between a and b?
    for (var i = 0; i < track.clips.numItems; i++) {
        var c = track.clips[i];
        if (c.start.seconds < b - 0.001 && c.end.seconds > a + 0.001) { return true; }
    }
    return false;
};
// lowest free video track above `from`, so subtitles placed higher stay on top; adds one if needed
SIP.freeVideo = function (from, a, b) {
    var s = SIP.seq(), n = s.videoTracks.numTracks, i;
    for (i = from + 1; i < n; i++) {
        if (!s.videoTracks[i].isLocked() && !SIP.over(s.videoTracks[i], a, b)) { return i; }
    }
    app.enableQE();
    qe.project.getActiveSequence().addTracks(1, n, 0);
    if (s.videoTracks.numTracks <= n) { throw new Error("Il manque une piste vidéo : clic droit sur les pistes, puis Ajouter une piste."); }
    return n;
};
SIP.baseTrack = function (sec) {        // where to start looking: the shot itself, or our own gradient if it covers it
    var s = SIP.seq(), low = -1, i, j;
    for (i = 0; i < s.videoTracks.numTracks; i++) {
        var t = s.videoTracks[i];
        for (j = 0; j < t.clips.numItems; j++) {
            var c = t.clips[j];
            if (c.start.seconds <= sec + 0.001 && c.end.seconds > sec + 0.001 && (low < 0 || String(c.name).indexOf("fond_") === 0)) { low = i; }
        }
    }
    return low;
};
SIP.topTrack = function (a, b) {
    var s = SIP.seq(), top = -1;
    for (var i = 0; i < s.videoTracks.numTracks; i++) { if (SIP.over(s.videoTracks[i], a, b)) { top = i; } }
    return top;
};
SIP.bin = function () {
    var r = app.project.rootItem;
    for (var i = 0; i < r.children.numItems; i++) {
        if (r.children[i].name === "Style iPhone" && r.children[i].type === ProjectItemType.BIN) { return r.children[i]; }
    }
    return r.createBin("Style iPhone");
};
SIP.importAll = function (paths, numbered) {  // -> the new project items
    var bin = SIP.bin(), seen = {}, out = [], i;
    for (i = 0; i < bin.children.numItems; i++) { seen[bin.children[i].nodeId] = 1; }
    app.project.importFiles(paths, true, bin, !!numbered);
    for (i = 0; i < bin.children.numItems; i++) { if (!seen[bin.children[i].nodeId]) { out.push(bin.children[i]); } }
    if (!out.length) { throw new Error("Premiere n'a pas importé le fichier : " + paths[0]); }
    return out;
};
SIP.clipAt = function (track, sec) {
    for (var i = 0; i < track.clips.numItems; i++) { if (Math.abs(track.clips[i].start.seconds - sec) < 0.03) { return track.clips[i]; } }
    return null;
};
SIP.byId = function (id) {
    var s = SIP.seq();
    for (var i = 0; i < s.videoTracks.numTracks; i++) {
        for (var j = 0; j < s.videoTracks[i].clips.numItems; j++) { if (s.videoTracks[i].clips[j].nodeId === id) { return s.videoTracks[i].clips[j]; } }
    }
    throw new Error("Clip introuvable : sélectionne-le à nouveau.");
};
SIP.prop = function (clip, name) {      // match names, so it works in every language
    var comp = name === "opacity" ? "AE.ADBE Opacity" : "AE.ADBE Motion", idx = { pos: 0, scale: 1, rot: 4, opacity: 0 }[name];
    for (var i = 0; i < clip.components.numItems; i++) { if (clip.components[i].matchName === comp) { return clip.components[i].properties[idx]; } }
    throw new Error("Ce clip n'a pas de réglage Trajectoire.");
};
SIP.trim = function (clip, sec) { if (clip.end.seconds - sec > 0.005) { clip.end = SIP.time(sec); } };
SIP.names = ["scale", "pos", "rot", "opacity"];
SIP.still = function (clip) {           // remember the values the editor had set
    var b = SIP.base[clip.nodeId], i, p, k;
    if (!b) {
        b = {};
        for (i = 0; i < 4; i++) {
            p = SIP.prop(clip, SIP.names[i]);
            k = p.isTimeVarying() ? p.getKeys() : null;
            b[SIP.names[i]] = k && k.length ? p.getValueAtKey(k[0]) : p.getValue();
        }
        SIP.base[clip.nodeId] = b;
    }
    return b;
};
// keys: [{p:"scale", pts:[[seconds from clip start, factor or offset], ...]}]
SIP.animate = function (clip, keys) {
    var b = SIP.still(clip), in0 = clip.inPoint.seconds, sp = 1, i, j;
    try { sp = clip.getSpeed() || 1; } catch (e) { sp = 1; }
    for (i = 0; i < keys.length; i++) {
        var k = keys[i], p = SIP.prop(clip, k.p), v0 = b[k.p];
        if (p.isTimeVarying()) { p.setTimeVarying(false); }
        p.setTimeVarying(true);
        for (j = 0; j < k.pts.length; j++) {
            var t = SIP.time(in0 + k.pts[j][0] * sp), v = k.pts[j][1];
            if (k.p === "scale") { v = v0 * v; } else if (k.p === "rot") { v = v0 + v; } else if (k.p === "pos") { v = [v0[0] + v[0], v0[1] + v[1]]; } else { v = Math.min(100, v0 * v); }
            p.addKey(t);
            p.setValueAtKey(t, v, j === k.pts.length - 1);
        }
    }
};

SIP.fn = {
    info: function () {
        var s = SIP.seq(), sel = [], i, j;
        for (i = 0; i < s.videoTracks.numTracks; i++) {
            for (j = 0; j < s.videoTracks[i].clips.numItems; j++) {
                var c = s.videoTracks[i].clips[j];
                if (c.isSelected()) { sel.push({ id: c.nodeId, start: c.start.seconds, end: c.end.seconds, track: i, name: c.name }); }
            }
        }
        return { w: s.frameSizeHorizontal, h: s.frameSizeVertical, fps: SIP.TPS / Number(s.timebase), now: s.getPlayerPosition().seconds,
            seq: String(s.sequenceID || s.name), sel: sel, project: String(app.project.path || ""), docs: Folder.myDocuments.fsName };
    },
    // the cut nearest to the playhead on the lowest track that has one
    cut: function (a) {
        var s = SIP.seq(), best = null, i, j;
        for (i = 0; i < s.videoTracks.numTracks; i++) {
            for (j = 0; j < s.videoTracks[i].clips.numItems; j++) {
                var c = s.videoTracks[i].clips[j], d = Math.abs(c.start.seconds - a.now);
                if (c.start.seconds > 0.001 && String(c.name).indexOf("mot_") !== 0 && (!best || d < best.d - 0.001)) {
                    best = { d: d, id: c.nodeId, start: c.start.seconds, end: c.end.seconds, track: i };
                }
            }
        }
        if (!best || best.d > 1.5) { throw new Error("Aucune coupe près de la tête de lecture. Place-la sur une coupe, ou sélectionne le clip d'après."); }
        return best;
    },
    slot: function (a) {    // free track for something laid over the shot
        var from = a.track === undefined || a.track === null ? SIP.baseTrack(a.start) : a.track;
        return SIP.freeVideo(a.top ? SIP.topTrack(a.start, a.end) : from, a.start, a.end);
    },
    base: function (a) { return SIP.baseTrack(a.sec); },
    // frame capture: hide the tracks from `hide` up, export one frame, then `unshoot` puts everything back
    shoot: function (a) {
        var s = SIP.seq(), i;
        app.enableQE();
        if (!SIP.saved) {
            SIP.saved = { pos: s.getPlayerPosition().ticks, mute: [] };
            for (i = a.hide; i < s.videoTracks.numTracks; i++) {
                if (!s.videoTracks[i].isMuted()) { s.videoTracks[i].setMute(1); SIP.saved.mute.push(i); }
            }
        }
        var per = Number(s.timebase), f = Math.round(a.sec * SIP.TPS / per);
        s.setPlayerPosition(String(f * per));
        var q = qe.project.getActiveSequence();
        q.exportFramePNG(q.CTI.timecode, new File(a.path).fsName);
        return true;
    },
    unshoot: function () {
        if (!SIP.saved) { return false; }
        var s = SIP.seq(), m = SIP.saved.mute, pos = SIP.saved.pos;
        SIP.saved = null;
        for (var i = 0; i < m.length; i++) { s.videoTracks[m[i]].setMute(0); }
        s.setPlayerPosition(String(pos));
        return true;
    },
    // a: {path, numbered, fps, name, sec, dur, track, srcH, pos, keys}
    place: function (a) {
        var s = SIP.seq(), it = SIP.importAll([new File(a.path).fsName], a.numbered)[0];
        if (a.name) { it.name = a.name; }
        if (a.numbered) { it.setOverrideFrameRate(a.fps); }
        var room = a.dur, tr = a.track;
        if (!a.numbered) {              // stills and loops are longer than we need: shorten the source first
            it.setInPoint(0, 4); it.setOutPoint(a.dur, 4);
            var len = it.getOutPoint().seconds - it.getInPoint().seconds;
            if (!(Math.abs(len - a.dur) < 0.1)) { room = a.dur + 12; }  // refused: look for a track with room to land long
        }
        if (SIP.over(s.videoTracks[tr], a.sec, a.sec + room)) { tr = SIP.freeVideo(tr, a.sec, a.sec + room); }
        s.videoTracks[tr].overwriteClip(it, a.sec);
        var c = SIP.clipAt(s.videoTracks[tr], a.sec);
        if (!c) { throw new Error("Le clip n'est pas arrivé sur la piste V" + (tr + 1) + ". Vérifie qu'elle n'est pas verrouillée."); }
        SIP.trim(c, a.sec + a.dur);
        if (a.zoom && Math.abs(a.zoom - 1) > 0.001) { SIP.prop(c, "scale").setValue(100 * a.zoom, true); }
        if (a.pos) { SIP.prop(c, "pos").setValue(a.pos, true); }
        if (a.keys) { SIP.animate(c, a.keys); }
        return { id: c.nodeId, track: tr, start: c.start.seconds, end: c.end.seconds };
    },
    sound: function (a) {
        var s = SIP.seq(), n = s.audioTracks.numTracks, tr = -1, i, bin = SIP.bin(), it = null;
        for (i = 0; i < bin.children.numItems; i++) { if (bin.children[i].name === a.name) { it = bin.children[i]; } }
        if (!it) { it = SIP.importAll([new File(a.path).fsName], false)[0]; it.name = a.name; }
        for (i = 1; i < n; i++) { if (!s.audioTracks[i].isLocked() && !SIP.over(s.audioTracks[i], a.sec, a.sec + a.dur)) { tr = i; break; } }
        if (tr < 0) {
            app.enableQE();
            qe.project.getActiveSequence().addTracks(0, 0, 1, 1, n);
            if (s.audioTracks.numTracks <= n) { throw new Error("Il manque une piste audio libre pour le son : ajoute une piste."); }
            tr = n;
        }
        s.audioTracks[tr].overwriteClip(it, a.sec);
        return tr;
    },
    anim: function (a) { SIP.animate(SIP.byId(a.id), a.keys); return true; },
    clear: function (a) {
        var c = SIP.byId(a.id), b = SIP.still(c), i, p;
        for (i = 0; i < 4; i++) { p = SIP.prop(c, SIP.names[i]); if (p.isTimeVarying()) { p.setTimeVarying(false); p.setValue(b[SIP.names[i]], true); } }
        return true;
    },
    // subtitles: import every image once, then lay the words down in order (each one trims the previous)
    wordsImport: function (a) {
        var f = [], i;
        for (i = 0; i < a.paths.length; i++) { f.push(new File(a.paths[i]).fsName); }
        var got = SIP.importAll(f, false);
        SIP.words = {};
        for (i = 0; i < got.length; i++) { SIP.words[String(got[i].name).replace(/\.png$/i, "")] = got[i]; }
        return got.length;
    },
    // take away the captions we laid before (this sequence only)
    clearWords: function () {
        var s = SIP.seq(), n = 0, i, j;
        for (i = 0; i < s.videoTracks.numTracks; i++) {
            for (j = s.videoTracks[i].clips.numItems - 1; j >= 0; j--) {
                if (String(s.videoTracks[i].clips[j].name).indexOf("mot_") === 0) { s.videoTracks[i].clips[j].remove(false, false); n++; }
            }
        }
        return n;
    },
    // is one of our clips (name prefix) already there?
    has: function (a) {
        var s = SIP.seq(), i, j, c;
        for (i = 0; i < s.videoTracks.numTracks; i++) {
            for (j = 0; j < s.videoTracks[i].clips.numItems; j++) {
                c = s.videoTracks[i].clips[j];
                if (String(c.name).indexOf(a.prefix) === 0 && c.start.seconds < a.end - 0.001 && c.end.seconds > a.start + 0.001) { return true; }
            }
        }
        return false;
    },
    goto: function (a) { SIP.seq().setPlayerPosition(String(Math.round(a.sec * SIP.TPS))); return true; },
    // shots to dress: clips of the lowest filled video track
    shots: function () {
        var s = SIP.seq(), i, j, out = [], c, p;
        for (i = 0; i < s.videoTracks.numTracks && !out.length; i++) {
            for (j = 0; j < s.videoTracks[i].clips.numItems; j++) {
                c = s.videoTracks[i].clips[j]; p = SIP.prop(c, "scale");
                out.push({ id: c.nodeId, start: c.start.seconds, end: c.end.seconds, track: i, moving: p.isTimeVarying() });
            }
        }
        out.sort(function (a, b) { return a.start - b.start; });
        return out;
    },
    // the voice: selected audio clips, else our loud voice, else the first audio track that is not effects
    voice: function () {
        var s = SIP.seq(), pick = [], loud = [], first = null, i, j;
        for (i = 0; i < s.audioTracks.numTracks; i++) {
            var row = [];
            for (j = 0; j < s.audioTracks[i].clips.numItems; j++) {
                var c = s.audioTracks[i].clips[j], nm = String(c.name), path = "", sp = 1;
                if (nm.indexOf("son_") === 0 || c.disabled) { continue; }
                try { path = c.projectItem.getMediaPath(); } catch (e) { path = ""; }
                try { sp = c.getSpeed() || 1; } catch (e2) { sp = 1; }
                var o = { id: c.nodeId, name: nm, path: String(path), start: c.start.seconds, end: c.end.seconds, in0: c.inPoint.seconds, speed: sp, track: i };
                row.push(o);
                if (c.isSelected()) { pick.push(o); }
                if (nm.indexOf("voix_") === 0) { loud.push(o); }
            }
            if (row.length && !first) { first = row; }
        }
        var r = pick.length ? pick : loud.length ? loud : first;
        if (!r) { throw new Error("Aucune voix trouvée : mets ta voix sur une piste audio, ou sélectionne-la."); }
        for (i = 0; i < r.length; i++) { if (!r[i].path) { throw new Error("Cette voix est dans une séquence imbriquée : exporte-la en WAV et pose ce fichier."); } }
        return r;
    },
    // lay audio pieces cut like the original ones, then switch the originals off. a: {path, name, parts:[{sec, in0, dur, off}]}
    audio: function (a) {
        var s = SIP.seq(), it = SIP.importAll([new File(a.path).fsName], false)[0], lo = 1e9, hi = 0, tr = -1, i, j, k;
        it.name = a.name;
        for (i = 0; i < a.parts.length; i++) { lo = Math.min(lo, a.parts[i].sec); hi = Math.max(hi, a.parts[i].sec + a.parts[i].dur); }
        for (i = 0; i < s.audioTracks.numTracks; i++) { if (!s.audioTracks[i].isLocked() && !SIP.over(s.audioTracks[i], lo, hi)) { tr = i; break; } }
        if (tr < 0) {
            tr = s.audioTracks.numTracks;
            app.enableQE();
            qe.project.getActiveSequence().addTracks(0, 0, 1, 1, tr);
            if (s.audioTracks.numTracks <= tr) { throw new Error("Il manque une piste audio libre : ajoute une piste."); }
        }
        for (i = 0; i < a.parts.length; i++) {
            var p = a.parts[i];
            it.setInPoint(p.in0, 4); it.setOutPoint(p.in0 + p.dur, 4);
            s.audioTracks[tr].overwriteClip(it, p.sec);
            var c = SIP.clipAt(s.audioTracks[tr], p.sec);
            if (!c || Math.abs(c.inPoint.seconds - p.in0) > 0.05) { throw new Error("Premiere n'a pas découpé la voix comme prévu. Annule avec Ctrl+Z."); }
            SIP.trim(c, p.sec + p.dur);
        }
        for (i = 0; i < a.parts.length; i++) {
            for (j = 0; a.parts[i].off && j < s.audioTracks.numTracks; j++) {
                for (k = 0; k < s.audioTracks[j].clips.numItems; k++) { if (s.audioTracks[j].clips[k].nodeId === a.parts[i].off) { s.audioTracks[j].clips[k].disabled = true; } }
            }
        }
        return tr;
    },
    words: function (a) {
        var s = SIP.seq(), t = s.videoTracks[a.track], i;
        for (i = 0; i < a.items.length; i++) {
            var w = a.items[i], it = SIP.words[w.img];
            if (!it) { throw new Error("Image de sous-titre manquante : " + w.img); }
            t.overwriteClip(it, w.sec);
            var c = SIP.clipAt(t, w.sec);
            if (!c) { throw new Error("Un sous-titre n'est pas arrivé sur la piste."); }
            SIP.trim(c, w.end);
            if (a.zoom && Math.abs(a.zoom - 1) > 0.001) { SIP.prop(c, "scale").setValue(100 * a.zoom, false); }
            SIP.prop(c, "pos").setValue([0.5, a.y], false);
            if (a.keys) { SIP.animate(c, a.keys); }
        }
        return a.items.length;
    }
};
