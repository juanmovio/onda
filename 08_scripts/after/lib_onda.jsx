// onda pro – helpers for the After Effects build (declarations only)
var HUESO = [0.933, 0.922, 0.894], CARBON = [0.110, 0.106, 0.098], ROJO = [0.702, 0.196, 0.165];
var NACAR = [0.839, 0.820, 0.780], SOMBRA = [0.290, 0.278, 0.263], DEEP = [0.045, 0.044, 0.042], BLANCO = [1, 1, 1];
var CW = 1080, CH = 1920, FPS = 30;

function findComp(name) {
    for (var i = 1; i <= app.project.numItems; i++) {
        var it = app.project.item(i);
        if (it.typeName === "Composition" && it.name === name) return it;
    }
    return null;
}

function findItem(name) {
    for (var i = 1; i <= app.project.numItems; i++) if (app.project.item(i).name === name) return app.project.item(i);
    return null;
}

function newShape(comp, name, t0, t1) {
    var l = comp.layers.addShape();
    l.name = name;
    l.property("ADBE Transform Group").property("ADBE Anchor Point").setValue([0, 0]);
    l.property("ADBE Transform Group").property("ADBE Position").setValue([0, 0]);
    if (t0 !== undefined) { l.inPoint = t0; l.outPoint = t1; }
    return l;
}

function keys(prop, list, easeIt) {
    for (var i = 0; i < list.length; i++) prop.setValueAtTime(list[i][0], list[i][1]);
    if (easeIt !== false) {
        for (var k = 1; k <= prop.numKeys; k++) {
            try { ease(prop, k, easeIt === undefined ? 70 : easeIt); } catch (e) {}
        }
    }
}

function hold(prop) {
    for (var k = 1; k <= prop.numKeys; k++) prop.setInterpolationTypeAtKey(k, KeyframeInterpolationType.HOLD, KeyframeInterpolationType.HOLD);
}

function measure(font, txt, track) {
    var w = 0;
    for (var i = 0; i < txt.length; i++) {
        var g = GLYPHS[font][txt.charAt(i)];
        w += g ? g[0] : 300;
    }
    return (w + track * 1000 * Math.max(0, txt.length - 1)) / 1000;
}

function glyphPaths(gc, g, x0, y0, size) {
    var cs = g[1];
    for (var c = 0; c < cs.length; c++) {
        var a = cs[c], V = [], I = [], O = [];
        for (var k = 0; k + 5 < a.length; k += 6) {
            V.push([x0 + a[k] * size / 1000, y0 + a[k + 1] * size / 1000]);
            I.push([a[k + 2] * size / 1000, a[k + 3] * size / 1000]);
            O.push([a[k + 4] * size / 1000, a[k + 5] * size / 1000]);
        }
        var p = gc.addProperty("ADBE Vector Shape - Group");
        var sh = new Shape(); sh.vertices = V; sh.inTangents = I; sh.outTangents = O; sh.closed = true;
        p.property("ADBE Vector Shape").setValue(sh);
    }
}

// A word as a shape layer, one group per letter (font: "b" bold, "l" light, "m" mono).
// opt: {x, y, size, align ("left"|"center"|"right"), color, track (em), t0, t1, anim:{at, stagger, dur, dy, scale}}
function makeWord(comp, name, txt, font, opt) {
    var track = opt.track || 0;
    var size = opt.size;
    var w = measure(font, txt, track) * size;
    var x = opt.x;
    if (opt.align === "center") x -= w / 2;
    if (opt.align === "right") x -= w;
    var l = newShape(comp, name, opt.t0, opt.t1);
    var root = l.property("ADBE Root Vectors Group");
    var centers = [];
    for (var i = 0; i < txt.length; i++) {
        var ch = txt.charAt(i);
        var g = GLYPHS[font][ch];
        if (!g) { x += 0.3 * size + track * size; continue; }
        if (g[1].length) {
            var grp = root.addProperty("ADBE Vector Group");
            grp.name = "l" + i;
            var gc = grp.property("ADBE Vectors Group");
            glyphPaths(gc, g, x, opt.y, size);
            var f = gc.addProperty("ADBE Vector Graphic - Fill");
            f.property("ADBE Vector Fill Color").setValue(opt.color);
            centers.push([grp.name, x + g[0] * size / 2000]);
        }
        x += g[0] * size / 1000 + track * size;
    }
    for (var j = 0; j < centers.length; j++) {
        var tr = root.property(centers[j][0]).property("ADBE Vector Transform Group");
        var pc = [centers[j][1], opt.y];
        tr.property("ADBE Vector Anchor").setValue(pc);
        tr.property("ADBE Vector Position").setValue(pc);
        if (opt.anim) {
            var A = opt.anim, t = A.at + j * (A.stagger || 0), d = A.dur || 0.25;
            var op = tr.property("ADBE Vector Group Opacity");
            keys(op, [[t, 0], [t + d * 0.6, 100]], false);
            if (A.dy) keys(tr.property("ADBE Vector Position"), [[t, [pc[0], pc[1] + A.dy]], [t + d, pc]], 85);
            if (A.scale) keys(tr.property("ADBE Vector Scale"), [[t, [A.scale, A.scale]], [t + d, [100, 100]]], 85);
        }
    }
    l.comment = "w=" + w;
    return l;
}

function fitSize(font, txt, width, maxSize) {
    return Math.min(maxSize, width / measure(font, txt, 0));
}

function solid(comp, name, color, t0, t1) {
    var s = comp.layers.addSolid(color, name, CW, CH, 1);
    s.inPoint = t0; s.outPoint = t1;
    return s;
}

function fx(layer, matchName, params) {
    var e = layer.property("ADBE Effect Parade").addProperty(matchName);
    var nm = e.name;
    for (var k in params) {
        try { layer.property("ADBE Effect Parade").property(nm).property(k).setValue(params[k]); } catch (err) {}
    }
    return nm;
}

function glowFx(layer, thr, rad, inten) {
    return fx(layer, "ADBE Glo2", {"Glow Threshold": thr, "Glow Radius": rad, "Glow Intensity": inten});
}

// semicircle path: top (crest) or bottom (trough), centred at (cx, cy), radius r
function halfArc(gc, cx, cy, r, top) {
    var k = 0.5523 * r, s = top ? -1 : 1;
    var p = gc.addProperty("ADBE Vector Shape - Group");
    var sh = new Shape();
    sh.vertices = [[cx - r, cy], [cx, cy + s * r], [cx + r, cy]];
    sh.inTangents = [[0, 0], [-k, 0], [0, s * k]];
    sh.outTangents = [[0, s * k], [k, 0], [0, 0]];
    sh.closed = false;
    p.property("ADBE Vector Shape").setValue(sh);
}

function strokeIt(gc, color, width) {
    var st = gc.addProperty("ADBE Vector Graphic - Stroke");
    st.property("ADBE Vector Stroke Color").setValue(color);
    st.property("ADBE Vector Stroke Width").setValue(width);
    try { st.property("ADBE Vector Stroke Line Cap").setValue(1); } catch (e) {}
    return st;
}

// isotype: crest (hueso) + trough (rojo), left end at (x0, y0), unit scale S (r = 50, t = 8)
function makeIsotype(comp, name, x0, y0, S, t0, t1, draw) {
    var l = newShape(comp, name, t0, t1);
    var root = l.property("ADBE Root Vectors Group");
    var parts = [["crest", x0 + 50 * S, true, HUESO], ["trough", x0 + (50 + 92) * S, false, ROJO]];
    for (var i = 0; i < 2; i++) {
        var grp = root.addProperty("ADBE Vector Group"); grp.name = parts[i][0];
        var gc = grp.property("ADBE Vectors Group");
        halfArc(gc, parts[i][1], y0, 46 * S, parts[i][2]);
        strokeIt(gc, parts[i][3], 8 * S);
        gc.addProperty("ADBE Vector Filter - Trim");
    }
    for (var j = 0; j < 2; j++) {
        var tr = root.property(parts[j][0]).property("ADBE Vectors Group").property("ADBE Vector Filter - Trim");
        var end = tr.property("ADBE Vector Trim End");
        if (draw) keys(end, [[draw[j][0], 0], [draw[j][1], 100]], 60); else end.setValue(100);
    }
    return l;
}

// "onda" wordmark from its geometry (units: letters 100 wide, gap 16, stroke 8, ascender 52), centred at (cx, cy)
function makeWordmark(comp, name, cx, cy, S, color, t0, t1, at) {
    var l = newShape(comp, name, t0, t1);
    var root = l.property("ADBE Root Vectors Group");
    var X0 = cx - 224 * S, Y0 = cy - 50 * S, T = 8, DY = [-11, 11, -11, 11];
    var kinds = ["o", "n", "d", "a"];
    for (var k = 0; k < 4; k++) {
        var grp = root.addProperty("ADBE Vector Group"); grp.name = "m" + k;
        var gc = grp.property("ADBE Vectors Group");
        var x = X0 + k * 116 * S, dy = DY[k] * S, kind = kinds[k];
        if (kind === "n") {
            var ps = gc.addProperty("ADBE Vector Shape - Group");
            var shs = new Shape(); shs.vertices = [[x + 4 * S, Y0 + dy], [x + 4 * S, Y0 + 100 * S + dy]]; shs.closed = false;
            ps.property("ADBE Vector Shape").setValue(shs);
            var p = gc.addProperty("ADBE Vector Shape - Group");
            var sh = new Shape(), r = 46 * S, c = 0.5523 * r, cxn = x + 50 * S, cyn = Y0 + 50 * S + dy, xl = x + 4 * S, xr = x + 96 * S;
            sh.vertices = [[xl, Y0 + 100 * S + dy], [xl, cyn], [cxn, cyn - r], [xr, cyn], [xr, Y0 + 100 * S + dy]];
            sh.inTangents = [[0, 0], [0, 0], [-c, 0], [0, -c], [0, 0]];
            sh.outTangents = [[0, 0], [0, -c], [c, 0], [0, 0], [0, 0]];
            sh.closed = false;
            p.property("ADBE Vector Shape").setValue(sh);
            strokeIt(gc, color, T * S);
        } else {
            var e = gc.addProperty("ADBE Vector Shape - Ellipse");
            e.property("ADBE Vector Ellipse Size").setValue([2 * 47.2 * S, 2 * 47.2 * S]);
            e.property("ADBE Vector Ellipse Position").setValue([x + 50 * S, Y0 + 50 * S + dy]);
            if (kind !== "o") {
                var p2 = gc.addProperty("ADBE Vector Shape - Group");
                var top = kind === "d" ? -52 : 0;
                var sh2 = new Shape();
                sh2.vertices = [[x + 96 * S, Y0 + top * S + dy], [x + 96 * S, Y0 + 100 * S + dy]];
                sh2.closed = false;
                p2.property("ADBE Vector Shape").setValue(sh2);
            }
            strokeIt(gc, color, T * S);
        }
    }
    for (var j = 0; j < 4; j++) {
        var tr = root.property("m" + j).property("ADBE Vector Transform Group");
        var pc = [X0 + j * 116 * S + 50 * S, Y0 + 100 * S];
        tr.property("ADBE Vector Anchor").setValue(pc);
        tr.property("ADBE Vector Position").setValue(pc);
        if (at !== undefined) {
            var t = at + j * 0.11;
            keys(tr.property("ADBE Vector Group Opacity"), [[t, 0], [t + 0.2, 100]], false);
            keys(tr.property("ADBE Vector Position"), [[t, [pc[0], pc[1] + 26]], [t + 0.32, pc]], 85);
        }
    }
    return l;
}

// a footage layer showing a shot from compStart for dur seconds, starting srcOff seconds into the sequence
function shotLayer(comp, item, name, compStart, dur, srcOff, stretch) {
    var l = comp.layers.add(item);
    l.name = name;
    if (stretch) l.stretch = stretch;
    l.startTime = compStart - (srcOff || 0) * (stretch ? stretch / 100 : 1);
    l.inPoint = compStart;
    l.outPoint = compStart + dur;
    return l;
}

// small labels in a system mono font (IBM Plex Mono is not installed on this machine)
function makeMono(comp, name, txt, opt) {
    var l = comp.layers.addText(txt);
    l.name = name;
    var tp = l.property("ADBE Text Properties").property("ADBE Text Document");
    var d = tp.value;
    d.font = "Consolas"; d.fontSize = opt.size; d.applyFill = true; d.fillColor = opt.color; d.applyStroke = false;
    d.tracking = Math.round((opt.track || 0.14) * 1000);
    tp.setValue(d);
    OPS.set_text({compId: comp.id, layerId: l.id, justification: opt.align || "left"});
    l.property("ADBE Transform Group").property("ADBE Position").setValue([opt.x, opt.y]);
    if (opt.t0 !== undefined) { l.inPoint = opt.t0; l.outPoint = opt.t1; }
    if (opt.anim) keys(l.property("ADBE Transform Group").property("ADBE Opacity"), [[opt.anim.at, 0], [opt.anim.at + 0.25, 100]], false);
    return l;
}
