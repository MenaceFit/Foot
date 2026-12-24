// Premiere side (ExtendScript, ES3). Called by panel.js through SIP.run(name, args).
var SIP = {};
SIP.version = "3.6.0";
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
    try { return SIP.json({ ok: SIP.fn[name](args) }); } catch (e) { SIP.why(name, args, e); return SIP.json({ err: String(e.message || e), line: e.line || 0 }); }
};
SIP.why = function (name, a, e) {       // the effect refused a value: say what it contains, to fix it from a screenshot
    if (name !== "filter" && name !== "power") { return; }
    try { var fx = SIP.fxOf(SIP.byId(a.id), SIP.FX[a.kind]); if (fx) { e.message += " Envoie-moi ce message : Premiere " + app.version + ", " + SIP.props(fx); } } catch (x) { fx = null; }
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

SIP.OURS = /^(mot_|texte_|trans_|effet_|fiche_|bandeau|perso)/;   // things laid over the shots
// native picture size of a project item, null when Premiere does not say
SIP.dims = function (it) {
    try { var m = String(it.getProjectMetadata()).match(/VideoInfo>\s*(\d+)\s*x\s*(\d+)/); return m ? [Number(m[1]), Number(m[2])] : null; } catch (e) { return null; }
};
SIP.fill = function (clip, it) {
    var s = SIP.seq(), d = SIP.dims(it), p = SIP.prop(clip, "scale");
    if (!d || p.isTimeVarying()) { return false; }
    p.setValue(100 * Math.max(s.frameSizeHorizontal / d[0], s.frameSizeVertical / d[1]), true);
    delete SIP.base[clip.nodeId];
    return true;
};
SIP.isFlip = function (n) { return /horizontal/i.test(n) && /flip|retourn|miroir|sym|spiegel|voltea|capovol|invert/i.test(n); };
SIP.flipped = function (clip) {
    var n = 0;                          // two flips cancel out: that is how we turn a clip back
    for (var i = 0; i < clip.components.numItems; i++) { if (SIP.isFlip(clip.components[i].matchName + " " + clip.components[i].displayName)) { n++; } }
    return n % 2 === 1;
};
// the Horizontal Flip effect has another name in each language: try them, then search the list
SIP.flipNames = function () {
    var out = ["AE.ADBE Horizontal Flip", "Horizontal Flip", "Retournement horizontal", "Miroir horizontal"], l = [], i;
    try { l = qe.project.getVideoEffectList(); } catch (e) { l = []; }
    for (i = 0; l && i < l.length; i++) { if (SIP.isFlip(String(l[i]))) { out.unshift(String(l[i])); } }
    return out;
};
SIP.qeClip = function (track, sec) {
    var t = qe.project.getActiveSequence().getVideoTrackAt(track), i, c;
    for (i = 0; i < t.numItems; i++) { c = t.getItemAt(i); if (c && String(c.type) === "Clip" && Math.abs(c.start.secs - sec) < 0.02) { return c; } }
    return null;                        // a transition can start at the same place: never take it for the clip
};
SIP.flips = function (clip) {
    var out = [], i;
    for (i = 0; i < clip.components.numItems; i++) { if (SIP.isFlip(clip.components[i].matchName + " " + clip.components[i].displayName)) { out.push(i); } }
    return out;
};
// flip the picture of one clip: take a flip away when Premiere allows it, else add one
SIP.turn = function (c, tr) {
    var l = SIP.flips(c), was = l.length, names, q, fx, j;
    if (was && SIP.drop(c, l[was - 1])) { return true; }
    q = SIP.qeClip(tr, c.start.seconds);
    if (!q) { return false; }
    names = SIP.flip ? [SIP.flip] : SIP.flipNames();
    for (j = -1; j < names.length && SIP.flips(c).length === was; j++) {
        try {
            fx = j < 0 ? qe.project.getVideoEffectByName("AE.ADBE Horizontal Flip", true) : qe.project.getVideoEffectByName(names[j]);
            if (fx && (fx.name === undefined || (String(fx.name) !== "" && (j >= 0 || SIP.isFlip(String(fx.name)))))) { q.addVideoEffect(fx); }
        } catch (e) { continue; }
        if (j >= 0 && SIP.flips(c).length > was) { SIP.flip = names[j]; }
    }
    return SIP.flips(c).length > was;
};
SIP.motion = function (clip, i) {
    for (var k = 0; k < clip.components.numItems; k++) { if (clip.components[k].matchName === "AE.ADBE Motion") { return clip.components[k].properties[i] || null; } }
    return null;
};
// the effect flips the file, not the framing: a shot moved to the left to keep a face in view must move to the right.
// Positions go from 0 to 1. A small picture laid in a corner stays in its corner.
SIP.across = function (clip) {
    var s = SIP.seq(), d = (clip.projectItem && SIP.dims(clip.projectItem)) || null, pos = SIP.motion(clip, 0), sc = SIP.motion(clip, 1), z, i, k, p, v, b, l;
    if (!pos || !sc) { return false; }
    z = sc.isTimeVarying() ? sc.getValueAtKey(sc.getKeys()[0]) : sc.getValue();
    if (d ? d[0] * z / 100 < s.frameSizeHorizontal * 0.9 : z < 95) { return false; }
    function side(x) { return Math.abs(x) > 4 ? s.frameSizeHorizontal - x : 1 - x; }
    for (i = 0; i < 6; i += 1) {
        if (i !== 0 && i !== 4 && i !== 5) { continue; }
        p = SIP.motion(clip, i);
        if (!p) { continue; }
        k = p.isTimeVarying() ? p.getKeys() : null; l = k ? k.length : 1;
        for (b = 0; b < l; b++) {
            v = k ? p.getValueAtKey(k[b]) : p.getValue();
            if (i === 4) { if (!v) { continue; } v = -v; } else if (i === 5 && Math.abs(v[0]) > 4) { continue; } else { if (Math.abs(v[0] - 0.5) < 0.0001) { continue; } v = [side(v[0]), v[1]]; }
            if (k) { p.setValueAtKey(k[b], v, b === l - 1); } else { p.setValue(v, true); }
        }
    }
    b = SIP.base[clip.nodeId];
    if (b) { b.pos = [side(b.pos[0]), b.pos[1]]; b.rot = -b.rot; }
    return true;
};
SIP.path = function (c) { try { return String(c.projectItem.getMediaPath() || ""); } catch (e) { return ""; } };
SIP.isVideo = function (c) {            // titles have no file: they are never flipped
    if (/\.(mp4|mov|m4v|avi|mkv|webm|mxf|mts|m2ts|mpg|mpeg|wmv|3gp|r3d|braw)$/i.test(SIP.path(c) || String(c.name))) { return true; }
    try { return !!c.projectItem.isSequence(); } catch (e) { return false; }
};
// Premiere's classic blur and mosaic, whose settings we know. Premiere 26 gave their plain names to new effects with
// other settings and renamed the classic ones "(Legacy)" / "(h\u00e9rit\u00e9)": there, never add the plain name.
SIP.OLD = /legacy|h\u00e9rit|herit/i;
SIP.FX = {
    blur: { is: /gauss|gau\u00df/i, mn: /^AE\.ADBE Gaussian Blur/i, id: "AE.ADBE Gaussian Blur 2", names: ["Flou gaussien", "Gaussian Blur"], off: 0 },
    pixel: { is: /mosa(i|\u00ef)/i, mn: /^AE\.ADBE Mosaic/i, id: "AE.ADBE Mosaic", names: ["Mosa\u00efque", "Mosaic"], off: 4000 }
};
SIP.fxNames = function (k) {
    var out = [], l = [], i, n, now = parseFloat(app.version) >= 26;
    try { l = qe.project.getVideoEffectList(); } catch (e) { l = []; }
    for (i = 0; l && i < l.length; i++) { n = String(l[i]); if (k.is.test(n) && SIP.OLD.test(n) === now) { out.push(n); } }
    for (i = 0; i < k.names.length; i++) { out.push(k.names[i] + (now ? (i ? " (Legacy)" : " (h\u00e9rit\u00e9)") : "")); }
    return out;
};
SIP.classic = function (c, k) { return k.mn.test(String(c.matchName)) || (k.is.test(String(c.displayName)) && SIP.OLD.test(String(c.displayName))); };
SIP.fxOf = function (clip, k) {
    for (var i = 0; i < clip.components.numItems; i++) { if (SIP.classic(clip.components[i], k)) { return clip.components[i]; } }
    return null;
};
SIP.drop = function (clip, i) {         // some versions only let scripts delete an effect
    var n = clip.components.numItems, c = clip.components[i];
    try { c.remove(); } catch (e) { return false; }
    return clip.components.numItems < n;
};
// take away the new-style effect that earlier versions of this panel left stuck. -> name of what is still there, or ""
SIP.dropNew = function (clip, k) {
    var i, c, left = "";
    for (i = clip.components.numItems - 1; i >= 0; i--) {
        c = clip.components[i];
        if ((k.is.test(String(c.displayName)) || k.is.test(String(c.matchName))) && !SIP.classic(c, k)) { var n = String(c.displayName); if (!SIP.drop(clip, i)) { left = n; } }
    }
    return left;
};
SIP.props = function (c) {
    var o = [], i, p, v;
    for (i = 0; i < c.properties.numItems; i++) { p = c.properties[i]; try { v = String(p.getValue()); } catch (e) { v = "?"; } o.push(p.displayName + "=" + v.slice(0, 12)); }
    return c.displayName + " [" + c.matchName + "] " + o.join(", ");
};
SIP.eachVideo = function (f) {
    var s = SIP.seq(), i, j;
    for (i = 0; i < s.videoTracks.numTracks; i++) { for (j = 0; j < s.videoTracks[i].clips.numItems; j++) { f(s.videoTracks[i].clips[j], i); } }
};
SIP.audioCount = function () { var s = SIP.seq(), n = 0, i; for (i = 0; i < s.audioTracks.numTracks; i++) { n += s.audioTracks[i].clips.numItems; } return n; };

SIP.fn = {
    // rushes selected in the Project panel (bins are opened), else the bin called Rushes
    rushes: function () {
        var out = [], seen = {}, v, i, j, r = app.project.rootItem;
        SIP.rush = {};
        function add(it) {
            var k, path = "";
            if (!it) { return; }
            if (it.type === ProjectItemType.BIN) { if (it.name !== "Style iPhone") { for (k = 0; k < it.children.numItems; k++) { add(it.children[k]); } } return; }
            try { if (it.isSequence()) { return; } path = String(it.getMediaPath()); } catch (e) { return; }
            var still = /\.(jpe?g|png|webp|tiff?|bmp|heic|psd)$/i.test(path);
            if (seen[it.nodeId] || (!still && !/\.(mp4|mov|m4v|mkv|avi|webm|mxf|mts|m2ts|mpe?g|wmv)$/i.test(path))) { return; }
            seen[it.nodeId] = 1; SIP.rush[it.nodeId] = it;
            var a = 0, b = 5;
            if (!still) { a = it.getInPoint(1).seconds; b = it.getOutPoint(1).seconds; }
            out.push({ id: it.nodeId, name: it.name, in0: a, dur: b - a, still: still });
        }
        try { v = app.getProjectViewIDs(); for (i = 0; v && i < v.length; i++) { var l = app.getProjectViewSelection(v[i]); for (j = 0; l && j < l.length; j++) { add(l[j]); } } } catch (e) { v = null; }
        if (!out.length) { for (i = 0; i < r.children.numItems; i++) { if (/^rush(es)?$/i.test(r.children[i].name)) { add(r.children[i]); } } }
        return out;
    },
    // ready V1 for new shots: only our own shots and captions may go
    planClear: function () {
        var t = SIP.seq().videoTracks[0], i;
        if (t.isLocked()) { throw new Error("La piste V1 est verrouillée."); }
        for (i = 0; i < t.clips.numItems; i++) { if (!/^(plan_|mot_)/.test(t.clips[i].name)) { throw new Error("La piste V1 contient déjà ton montage : je n'y touche pas. Fais-le dans une séquence où V1 est vide."); } }
        for (i = t.clips.numItems - 1; i >= 0; i--) { t.clips[i].remove(false, false); }
        // transitions are pictures of the old cuts: they go too, with their sound
        var s = SIP.seq(), j, k, at = [], c;
        for (i = 1; i < s.videoTracks.numTracks; i++) {
            for (j = s.videoTracks[i].clips.numItems - 1; j >= 0; j--) { c = s.videoTracks[i].clips[j]; if (String(c.name).indexOf("trans_") === 0) { at.push(c.start.seconds); c.remove(false, false); } }
        }
        for (i = 0; at.length && i < s.audioTracks.numTracks; i++) {
            for (j = s.audioTracks[i].clips.numItems - 1; j >= 0; j--) {
                c = s.audioTracks[i].clips[j];
                for (k = 0; k < at.length; k++) { if (String(c.name).indexOf("son_") === 0 && Math.abs(c.start.seconds - at[k]) < 0.02) { c.remove(false, false); break; } }
            }
        }
        return true;
    },
    // a: {items:[{id, in0, dur, sec, still}]}. Shots without their sound, so the voice track is never touched.
    plans: function (a) {
        var s = SIP.seq(), t = s.videoTracks[0], b = SIP.bin(), bin = null, i, n = SIP.audioCount(), miss = 0;
        for (i = 0; i < b.children.numItems; i++) { if (b.children[i].name === "Plans") { bin = b.children[i]; } }
        if (!bin) { bin = b.createBin("Plans"); }
        for (i = 0; i < a.items.length; i++) {
            var x = a.items[i], src = SIP.rush[x.id], /** @type {any} */ any = src, it = src;
            if (!src) { throw new Error("Rush introuvable : sélectionne-les à nouveau."); }
            if (x.still) { src.setInPoint(0, 4); src.setOutPoint(x.dur, 4); } else {
                it = any.createSubClip("plan_" + src.name, SIP.time(x.in0).ticks, SIP.time(x.in0 + x.dur + a.frame).ticks, 0, 1, 0);
                if (!it) { throw new Error("Premiere n'a pas pu découper " + src.name + "."); }
                try { it.moveBin(bin); } catch (e) { it = it; }
            }
            t.overwriteClip(it, x.sec);
            var c = SIP.clipAt(t, x.sec);
            if (!c) { throw new Error("Un plan n'est pas arrivé sur V1."); }
            if (SIP.audioCount() !== n) { throw new Error("Premiere a posé aussi le son du plan. Annule avec Ctrl+Z et préviens-moi."); }
            c.name = "plan_" + src.name;
            SIP.trim(c, x.sec + x.dur);
            if (!SIP.fill(c, src)) { miss++; }
        }
        return miss;
    },
    // mirror clips. a: {ids, all, images, off, toggle, frames: names of our clips made from a capture of the video}
    // ids: these clips ; all: every video of the timeline, on every track. -> {done, had, off, bad: names, stale}
    mirror: function (a) {
        var want = {}, list = [], laid = [], todo = [], bad = [], ok = [], had = 0, stale = 0, off = !!a.off, i, j, c, hit, all;
        app.enableQE();
        for (i = 0; a.ids && i < a.ids.length; i++) { want[a.ids[i]] = 1; }
        SIP.eachVideo(function (v, tr) {
            if (SIP.OURS.test(v.name)) { if (/^trans_/.test(v.name) || (a.frames && a.frames.length && new RegExp("^effet_(" + a.frames.join("|") + ")(_|\\.|$)").test(v.name))) { laid.push([v, tr]); } return; }
            if (a.all ? SIP.isVideo(v) || (a.images && /\.(jpe?g|png|webp|tiff?|bmp|heic)$/i.test(SIP.path(v))) : want[v.nodeId]) { list.push([v, tr]); }
        });
        if (a.toggle && list.length) { off = true; for (i = 0; i < list.length; i++) { if (!SIP.flipped(list[i][0])) { off = false; } } }
        for (i = 0; i < list.length; i++) { if (SIP.flipped(list[i][0]) !== off) { had++; } else { todo.push(list[i]); } }
        for (i = 0; i < todo.length; i++) {
            c = todo[i][0];
            if (SIP.turn(c, todo[i][1])) { SIP.across(c); ok.push(todo[i]); } else { SIP.flip = null; bad.push(String(c.name)); }
        }
        if (todo.length && !ok.length) { throw new Error("Ton Premiere ne me laisse pas poser l'effet miroir (" + bad[0] + "). Fais-le à la main : Effets, Transformation, « " + SIP.flipNames()[0] + " »."); }
        for (i = 0; i < laid.length; i++) {     // our transitions are pictures of the video: they must follow, when all they show was flipped
            c = laid[i][0]; hit = 0; all = 0;
            SIP.eachVideo(function (v, tr) {
                if (tr >= laid[i][1] || SIP.OURS.test(v.name) || !SIP.isVideo(v) || v.start.seconds > c.end.seconds - 0.01 || v.end.seconds < c.start.seconds + 0.01) { return; }
                all++; for (j = 0; j < ok.length; j++) { if (ok[j][0].nodeId === v.nodeId) { hit++; } }
            });
            if (hit && (hit < all || !SIP.turn(c, laid[i][1]))) { stale++; }
        }
        return { done: ok.length, had: had, off: off, bad: bad, stale: stale, seen: list.length };
    },
    // the shot that ends where this one starts
    before: function (a) {
        var t = SIP.seq().videoTracks[a.track], i, c;
        for (i = 0; i < t.clips.numItems; i++) { c = t.clips[i]; if (Math.abs(c.end.seconds - a.start) < 0.05) { return { start: c.start.seconds, end: c.end.seconds }; } }
        return null;
    },
    // blur or mosaic on a clip. a: {id, track, kind, pts: [[seconds from clip start, amount]]} ; amount = part of the height (blur) or blocks in the height (mosaic)
    filter: function (a) {
        var k = SIP.FX[a.kind], c = SIP.byId(a.id), fx = SIP.fxOf(c, k), names, q, e, i, j, before, s = SIP.seq(), d, sp = 1, in0 = c.inPoint.seconds, vals, p, t, left;
        if (!fx) {
            app.enableQE();
            q = SIP.qeClip(a.track, c.start.seconds); names = SIP.fxNames(k).concat([k.id]); before = c.components.numItems;
            if (!q) { throw new Error("Clip introuvable : sélectionne-le à nouveau."); }
            for (i = 0; i < names.length && c.components.numItems === before; i++) {
                try { e = i === names.length - 1 ? qe.project.getVideoEffectByName(names[i], true) : qe.project.getVideoEffectByName(names[i]); if (e && (e.name === undefined || String(e.name) !== "")) { q.addVideoEffect(e); } } catch (e1) { continue; }
            }
            fx = SIP.fxOf(c, k);
            if (!fx) { throw new Error("Ton Premiere ne me laisse pas poser l'effet. Glisse « " + SIP.fxNames(k)[0] + " » sur ton clip depuis le panneau Effets, puis recommence : je le réglerai."); }
        }
        left = SIP.dropNew(c, k);
        d = (c.projectItem && SIP.dims(c.projectItem)) || [s.frameSizeHorizontal, s.frameSizeVertical];
        try { sp = c.getSpeed() || 1; } catch (e2) { sp = 1; }
        vals = function (v) { return a.kind === "blur" ? [v * d[1]] : [Math.max(1, Math.min(4000, Math.round(v * d[0] / d[1]))), Math.max(1, Math.min(4000, Math.round(v)))]; };
        for (i = 0; i < (a.kind === "blur" ? 1 : 2); i++) {
            p = fx.properties[i];
            if (p.isTimeVarying()) { p.setTimeVarying(false); }
            if (a.pts.length === 1) { p.setValue(vals(a.pts[0][1])[i], true); continue; }
            p.setTimeVarying(true);
            for (j = 0; j < a.pts.length; j++) { t = SIP.time(in0 + a.pts[j][0] * sp); p.addKey(t); p.setValueAtKey(t, vals(a.pts[j][1])[i], j === a.pts.length - 1); }
        }
        if (a.kind === "blur") { try { fx.properties[2].setValue(true, true); } catch (e3) { d = null; } }   // no dark edges
        return left;
    },
    // change the strength of an effect already there, keeping its timing. a: {id, kind, v} -> strength read back, null when there is nothing to change
    power: function (a) {
        var k = SIP.FX[a.kind], c = SIP.byId(a.id), fx = SIP.fxOf(c, k), s = SIP.seq(), i, j, p, K, V, ref, top, v, d, q, blur = a.kind === "blur";
        if (!fx) { return null; }
        SIP.dropNew(c, k);
        d = (c.projectItem && SIP.dims(c.projectItem)) || [s.frameSizeHorizontal, s.frameSizeVertical];
        for (i = 0; i < (blur ? 1 : 2); i++) {
            p = fx.properties[i]; q = blur ? d[1] : (i ? 1 : d[0] / d[1]);
            v = blur ? a.v * q : Math.max(1, Math.min(4000, Math.round(a.v * q)));
            if (!p.isTimeVarying()) { if (Number(p.getValue()) === k.off) { return null; } p.setValue(v, true); continue; }
            K = p.getKeys(); V = []; ref = 900 * q; top = blur ? 0 : 4000;
            for (j = 0; j < K.length; j++) { V.push(Number(p.getValueAtKey(K[j]))); top = blur ? Math.max(top, V[j]) : Math.min(top, V[j]); }
            if (blur ? top <= 0 : top >= ref) { return null; }
            for (j = 0; j < K.length; j++) {
                if (blur) { V[j] = V[j] / top * v; } else if (V[j] < ref) { V[j] = Math.max(1, Math.round(ref * Math.pow(v / ref, Math.log(V[j] / ref) / Math.log(top / ref)))); }
                p.setValueAtKey(K[j], V[j], j === K.length - 1);
            }
        }
        p = fx.properties[blur ? 0 : 1];
        if (!p.isTimeVarying() && Math.abs(Number(p.getValue()) - v) > 1) { throw new Error("Ton Premiere garde l'ancienne valeur (" + p.getValue() + " au lieu de " + Math.round(v) + "). Envoie-moi ce message."); }
        return Math.round(v);
    },
    // back to a clean picture. The effect stays in the list, set to nothing: scripts cannot delete it
    unfilter: function (a) {
        var c = SIP.byId(a.id), n = 0, i, z, k, fx, p, left = "", kinds = ["blur", "pixel"];
        for (z = 0; z < 2; z++) {
            k = SIP.FX[kinds[z]]; fx = SIP.fxOf(c, k); i = c.components.numItems;
            left = SIP.dropNew(c, k) || left;
            if (c.components.numItems < i) { n++; }
            if (!fx) { continue; }
            for (i = 0; i < z + 1; i++) { p = fx.properties[i]; if (p.isTimeVarying()) { p.setTimeVarying(false); } p.setValue(k.off, true); }
            n++;
        }
        return { n: n, left: left };
    },
    fill: function (a) {
        var n = 0, no = 0, i, c;
        for (i = 0; i < a.ids.length; i++) { c = SIP.byId(a.ids[i]); if (c.projectItem && SIP.fill(c, c.projectItem)) { n++; } else { no++; } }
        return { done: n, no: no };
    },
    // everything on the timeline, for the check before export
    audit: function () {
        var s = SIP.seq(), v = [], a = [], i, j, c;
        SIP.eachVideo(function (c, tr) { if (!c.disabled) { v.push({ name: String(c.name), start: c.start.seconds, end: c.end.seconds, track: tr, ours: SIP.OURS.test(c.name), flip: SIP.flipped(c) }); } });
        for (i = 0; i < s.audioTracks.numTracks; i++) {
            for (j = 0; j < s.audioTracks[i].clips.numItems; j++) { c = s.audioTracks[i].clips[j]; if (!c.disabled && !s.audioTracks[i].isMuted()) { a.push({ name: String(c.name), start: c.start.seconds, end: c.end.seconds, track: i }); } }
        }
        return { v: v, a: a };
    },
    // what this Premiere allows, without changing anything
    diag: function () {
        var out = [["Version", true, String(app.version)]], s = app.project.activeSequence, l, i, f = [], /** @type {any} */ m;
        try { app.enableQE(); out.push(["Outils avancés (QE)", !!qe.project.getActiveSequence(), ""]); } catch (e) { out.push(["Outils avancés (QE)", false, String(e.message)]); }
        try { l = qe.project.getVideoEffectList(); for (i = 0; l && i < l.length; i++) { if (/horizontal/i.test(String(l[i]))) { f.push(String(l[i])); } } for (i = 0, m = false; i < f.length; i++) { if (SIP.isFlip(f[i])) { m = true; } } out.push(["Effet miroir", m, f.join(", ") || "introuvable dans " + (l ? l.length : 0) + " effets"]); SIP.eachVideo(function (c, tr) { var q; if (c.isSelected()) { q = SIP.qeClip(tr, c.start.seconds); out.push(["Miroir du clip", !!q, (SIP.flipped(c) ? "en miroir" : "à l'endroit") + ", retournements : " + SIP.flips(c).length + ", position : " + String(SIP.motion(c, 0) && SIP.motion(c, 0).getValue())]); } }); } catch (e2) { out.push(["Effet miroir", false, String(e2.message)]); }
        try { m = [SIP.fxNames(SIP.FX.blur), SIP.fxNames(SIP.FX.pixel)]; out.push(["Effet flou", m[0].length > 2, m[0][0]]); out.push(["Effet pixels", m[1].length > 2, m[1][0]]); } catch (e4) { out.push(["Effets flou et pixels", false, String(e4.message)]); }
        SIP.eachVideo(function (c) { var z; if (c.isSelected()) { for (z = 0; z < c.components.numItems; z++) { if (!/^AE\.ADBE (Motion|Opacity)$/.test(c.components[z].matchName)) { out.push(["Effet du clip", true, SIP.props(c.components[z])]); } } } });
        try { out.push(["Sélection du panneau Projet", app.getProjectViewIDs().length > 0, ""]); } catch (e3) { out.push(["Sélection du panneau Projet", false, String(e3.message)]); }
        if (s && s.videoTracks[0].clips.numItems) {
            var c = s.videoTracks[0].clips[0], d = SIP.dims(c.projectItem); m = [];
            for (i = 0; i < c.components.numItems; i++) { m.push(c.components[i].matchName); }
            out.push(["Taille des vidéos", !!d, d ? d.join(" x ") : "non donnée"]);
            out.push(["Réglage Trajectoire", m.join(" ").indexOf("AE.ADBE Motion") >= 0, m.join(", ")]);
        }
        return out;
    },
    info: function () {
        var s = SIP.seq(), sel = [], i, j;
        for (i = 0; i < s.videoTracks.numTracks; i++) {
            for (j = 0; j < s.videoTracks[i].clips.numItems; j++) {
                var c = s.videoTracks[i].clips[j];
                if (c.isSelected()) { sel.push({ id: c.nodeId, start: c.start.seconds, end: c.end.seconds, track: i, name: c.name, flip: SIP.flipped(c) }); }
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
                if (c.start.seconds > 0.001 && !SIP.OURS.test(c.name) && (!best || d < best.d - 0.001)) {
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
    // a free track just under the object, above its background. a: {id, track, start, end}
    under: function (a) {
        var s = SIP.seq(), i, n = s.videoTracks.numTracks, low = -1;
        for (i = 0; i < a.track; i++) { if (SIP.over(s.videoTracks[i], a.start, a.end)) { low = i; } }
        for (i = a.track - 1; i > low && i >= 0; i--) { if (!s.videoTracks[i].isLocked()) { return i; } }
        app.enableQE();
        qe.project.getActiveSequence().addTracks(1, a.track, 0);
        if (s.videoTracks.numTracks > n && !SIP.over(s.videoTracks[a.track], a.start, a.end)) { return a.track; }
        throw new Error("Je n'ai pas pu glisser une piste sous ton objet. Monte ton objet d'une piste, puis recommence.");
    },
    // where the pictures of the selected clips are on the disk
    paths: function (a) {
        var out = [], i, c;
        for (i = 0; i < a.ids.length; i++) { c = SIP.byId(a.ids[i]); out.push({ name: String(c.name), path: c.projectItem ? String(c.projectItem.getMediaPath()) : "" }); }
        return out;
    },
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
    head: function (a) { SIP.seq().setPlayerPosition(String(Math.round(a.sec * SIP.TPS))); return true; },
    // shots to dress: clips of the lowest filled video track
    shots: function () {
        var s = SIP.seq(), i, j, out = [], c, p;
        for (i = 0; i < s.videoTracks.numTracks && !out.length; i++) {
            for (j = 0; j < s.videoTracks[i].clips.numItems; j++) {
                c = s.videoTracks[i].clips[j];
                if (SIP.OURS.test(c.name)) { continue; }
                p = SIP.prop(c, "scale");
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
        var r = first;
        if (pick.length) { r = pick; } else if (loud.length) { r = loud; }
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
        var off = a.off || [];
        for (i = 0; i < a.parts.length; i++) { if (a.parts[i].off) { off.push(a.parts[i].off); } }
        for (i = 0; i < off.length; i++) {
            for (j = 0; j < s.audioTracks.numTracks; j++) {
                for (k = 0; k < s.audioTracks[j].clips.numItems; k++) { if (s.audioTracks[j].clips[k].nodeId === off[i]) { s.audioTracks[j].clips[k].disabled = true; } }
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
