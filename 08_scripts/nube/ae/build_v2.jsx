// onda pro v2: 14 s, suspense cut. One script: comp, footage, light, type, grade, audio, save.
var ROOT = "C:/Users/pc/Documents/onda/";
var SH = ["sombra", "copa", "vincha", "encendido", "final"];
var old = findComp("onda_pro_v2");
if (old) old.remove();
var comp = app.project.items.addComp("onda_pro_v2", CW, CH, 1, 14, FPS);
comp.bgColor = DEEP;
var items = {};
for (var i = 0; i < SH.length; i++) {
    var nm = "v2_" + SH[i];
    var it = findItem(nm);
    if (!it) {
        OPS.import_footage({path: ROOT + "cy_v5/" + SH[i] + "/0001.png", sequence: true, name: nm});
        it = findItem(nm);
    }
    it.mainSource.conformFrameRate = FPS;
    try { it.mainSource.alphaMode = AlphaMode.STRAIGHT; } catch (e) {}
    items[SH[i]] = it;
}

// ---------- backgrounds and stage light
solid(comp, "fondo", DEEP, 0, 14);
solid(comp, "fondo_build", CARBON, 9.0, 10.6);
function stage(name, t0, t1, col, center) {
    var s = solid(comp, name, [0, 0, 0], t0, t1);
    var e = s.property("ADBE Effect Parade").property(fx(s, "ADBE Ramp", {}));
    e.property("Start of Ramp").setValue(center);
    e.property("Start Color").setValue(col);
    e.property("End of Ramp").setValue([center[0], center[1] + 1000]);
    e.property("End Color").setValue([0, 0, 0]);
    e.property("Ramp Shape").setValue(2);
    s.blendingMode = BlendingMode.ADD;
    return s;
}
// a red glow that breathes behind the shots, slower then faster (heartbeat)
var glow = stage("luz_suspenso", 0, 9.0, [0.42, 0.07, 0.05], [540, 980]);
glow.property("ADBE Transform Group").property("ADBE Opacity").expression =
    "var b = time < 2.6 ? 0.25 : (time < 6.6 ? 0.5 + 0.5*Math.exp(-((time-2.6)%1.0)*5) : 0.6); Math.min(100, (12 + 30*b) * Math.min(1, time/1.5))";
var fin = stage("luz_final", 10.6, 14, [0.55, 0.53, 0.5], [540, 860]);
keys(fin.property("ADBE Transform Group").property("ADBE Opacity"), [[11.7, 0], [12.6, 26]], 50);

// ---------- shots
function shot(key, t0, dur, s0, s1, r0, r1, fadeIn) {
    var l = shotLayer(comp, items[key], "s_" + key, t0, dur, 0);
    var tg = l.property("ADBE Transform Group");
    keys(tg.property("ADBE Scale"), [[t0, [s0, s0]], [t0 + dur, [s1, s1]]], 30);
    if (r0 !== r1) keys(tg.property("ADBE Rotate Z"), [[t0, r0], [t0 + dur, r1]], 30);
    if (fadeIn) keys(tg.property("ADBE Opacity"), [[t0, 0], [t0 + fadeIn, 100]], false);
    glowFx(l, 88, 40, 0.7);
    return l;
}
var S1 = shot("sombra", 0, 2.6, 100, 107, 0, 0, 0.8);
var S2 = shot("copa", 2.6, 2.0, 103, 109, -1.2, 0.4, 0.15);
var S3 = shot("vincha", 4.6, 2.0, 101, 108, 1.0, -0.5, 0.15);
var S4 = shot("encendido", 6.6, 2.4, 100, 108, 0, 0, 0.2);
// punch when the ring flashes on (8.067)
S4.property("ADBE Transform Group").property("ADBE Scale").expression =
    "var t=time-8.067; t<0 ? value : value*(1+0.035*Math.exp(-t*7))";
var S5 = shot("final", 10.6, 3.4, 106, 100, 0, 0, 0.0);
S5.property("ADBE Transform Group").property("ADBE Scale").expression =
    "var t=time-11.83; t<0 ? value : value*(1+0.02*Math.exp(-t*6))";

// red rings when the ring LED flashes in the final
for (var k = 0; k < 5; k++) {
    var t = 11.85 + k * 0.28;
    var rl = newShape(comp, "anillo_" + k, t, 14);
    var gc = rl.property("ADBE Root Vectors Group").addProperty("ADBE Vector Group").property("ADBE Vectors Group");
    gc.addProperty("ADBE Vector Shape - Ellipse").property("ADBE Vector Ellipse Size").setValue([360, 360]);
    strokeIt(gc, ROJO, 3);
    var rt = rl.property("ADBE Transform Group");
    rt.property("ADBE Position").setValue([540, 780]);
    keys(rt.property("ADBE Scale"), [[t, [100, 100]], [t + 1.8, [560, 560]]], 70);
    keys(rt.property("ADBE Opacity"), [[t, 55], [t + 1.8, 0]], false);
    rl.moveAfter(S5);
}

// ---------- type
var sh = solid(comp, "sombra_texto", [0, 0, 0], 2.6, 9.0);
var m = sh.property("ADBE Mask Parade").addProperty("ADBE Mask Atom");
var ms = new Shape(); ms.vertices = [[-200, 1250], [1280, 1250], [1280, 2100], [-200, 2100]]; ms.closed = true;
m.property("ADBE Mask Shape").setValue(ms);
m.property("ADBE Mask Feather").setValue([0, 420]);
sh.property("ADBE Transform Group").property("ADBE Opacity").setValue(65);

var WORDS = [["silencio.", "CANCELACION PASIVA", 2.6, 4.6, 3.05, HUESO], ["a solas.", "VINCHA DE ACERO \u00b7 CUERO", 4.6, 6.6, 5.05, HUESO],
             ["encend\u00e9.", "ISOTIPO LED \u00b7 ARO ROJO", 6.6, 9.0, 8.0, HUESO]];
for (var w = 0; w < WORDS.length; w++) {
    var W = WORDS[w];
    makeWord(comp, "t_w" + w, W[0], "l", {x: 540, y: 1690, size: fitSize("l", W[0], 820, 190), align: "center", color: W[5],
        t0: W[2], t1: W[3], anim: {at: W[4], stagger: 0.06, dur: 0.45, dy: 30}});
    makeMono(comp, "t_s" + w, W[1], {x: 540, y: 1772, size: 21, align: "center", color: NACAR, track: 0.16, t0: W[2], t1: W[3],
        anim: {at: W[4] + 0.45}});
}
makeMono(comp, "t_label", "ONDA PRO", {x: 72, y: 128, size: 24, align: "left", color: HUESO, track: 0.14, t0: 0.6, t1: 13.4,
    anim: {at: 0.6}});
var cnt = makeMono(comp, "t_cont", "01 / 03", {x: 1008, y: 128, size: 24, align: "right", color: HUESO, track: 0.14, t0: 2.6, t1: 9.0});
cnt.property("ADBE Text Properties").property("ADBE Text Document").expression = "time < 4.6 ? '01 / 03' : (time < 6.6 ? '02 / 03' : '03 / 03')";

// 9.0-10.6: the isotype draws itself, then onda + pro
var S = 3.1;
var iso = makeIsotype(comp, "isotipo_build", 540 - 192 * S / 2, 880, S, 9.0, 10.6, [[9.05, 9.45], [9.45, 9.85]]);
glowFx(iso, 40, 40, 0.8);
iso.property("ADBE Transform Group").property("ADBE Anchor Point").setValue([540, 900]);
iso.property("ADBE Transform Group").property("ADBE Position").setValue([540, 900]);
keys(iso.property("ADBE Transform Group").property("ADBE Scale"), [[9.0, [100, 100]], [10.6, [108, 108]]], 40);
makeWordmark(comp, "onda_build", 540, 1300, 1.25, HUESO, 9.0, 10.6, 9.85);
makeWord(comp, "t_pro_build", "pro", "b", {x: 540, y: 1545, size: 110, align: "center", color: ROJO, t0: 9.0, t1: 10.6,
    anim: {at: 10.2, stagger: 0.04, dur: 0.22, dy: 30}});
var bloom = solid(comp, "bloom_build", HUESO, 10.42, 10.6);
keys(bloom.property("ADBE Transform Group").property("ADBE Opacity"), [[10.42, 0], [10.6, 90]], false);

// final lock-up, bottom left
var X = 72;
makeWordmark(comp, "onda_final", X + 224, 1590, 1.0, HUESO, 10.6, 14, 12.35);
makeWord(comp, "t_pro_final", "pro", "b", {x: X + 448 + 26, y: 1652, size: 100, align: "left", color: ROJO, t0: 10.6, t1: 14,
    anim: {at: 12.75, stagger: 0.05, dur: 0.25, dy: 0, scale: 60}});
makeWord(comp, "t_tagline", "sonido que se expande.", "l", {x: X, y: 1752, size: 50, align: "left", color: HUESO, t0: 10.6, t1: 14,
    anim: {at: 12.95, stagger: 0.03, dur: 0.2}});
makeMono(comp, "t_footer", "ONDA PRO \u00b7 2027", {x: X, y: 1840, size: 24, align: "left", color: NACAR, track: 0.14, t0: 10.6, t1: 14,
    anim: {at: 13.25}});

// ---------- flashes, grade, fade
var fl = solid(comp, "flash", [1, 1, 1], 0, 14);
fl.blendingMode = BlendingMode.ADD;
var op = fl.property("ADBE Transform Group").property("ADBE Opacity");
var cuts = [[8.067, 45], [10.6, 70], [11.83, 35]];
var kl = [[0, 0]];
for (var c = 0; c < cuts.length; c++) { kl.push([cuts[c][0] - 1 / FPS, 0]); kl.push([cuts[c][0], cuts[c][1]]); kl.push([cuts[c][0] + 4 / FPS, 0]); }
keys(op, kl, false);
var adj = comp.layers.addSolid([1, 1, 1], "grado", CW, CH, 1);
adj.adjustmentLayer = true;
fx(adj, "ADBE Noise", {"Amount of Noise": 4});
var vig = solid(comp, "vineta", [0, 0, 0], 0, 14);
var vm = vig.property("ADBE Mask Parade").addProperty("ADBE Mask Atom");
var vs = new Shape(), k0 = 0.5523, cx = 540, cy = 960, rx = 760, ry = 1250;
vs.vertices = [[cx, cy - ry], [cx + rx, cy], [cx, cy + ry], [cx - rx, cy]];
vs.inTangents = [[-rx * k0, 0], [0, -ry * k0], [rx * k0, 0], [0, ry * k0]];
vs.outTangents = [[rx * k0, 0], [0, ry * k0], [-rx * k0, 0], [0, -ry * k0]];
vs.closed = true;
vm.property("ADBE Mask Shape").setValue(vs); vm.inverted = true;
vm.property("ADBE Mask Feather").setValue([600, 600]);
vig.property("ADBE Transform Group").property("ADBE Opacity").setValue(60);
var fade = solid(comp, "fundido", [0, 0, 0], 13.45, 14);
keys(fade.property("ADBE Transform Group").property("ADBE Opacity"), [[13.45, 0], [14, 100]], false);
// order: fade on top, then vignette, grade, flash
fl.moveToBeginning(); adj.moveToBeginning(); vig.moveToBeginning(); fade.moveToBeginning();
// audio
var au = findItem("p2_track");
if (!au) { OPS.import_footage({path: ROOT + "ae/p2_track.wav", name: "p2_track"}); au = findItem("p2_track"); }
var al = comp.layers.add(au); al.startTime = 0;
// render queue
var rq = app.project.renderQueue;
while (rq.numItems > 0) rq.item(1).remove();
var ri = rq.items.add(comp);
ri.applyTemplate("Best Settings");
ri.outputModule(1).applyTemplate("H.264 - Match Render Settings - 40 Mbps");
ri.outputModule(1).file = new File(ROOT + "motion/onda-pro-v2.mp4");
app.project.save(new File(ROOT + "ae/onda-pro-motion-v2.aep"));
return {layers: comp.numLayers, id: comp.id};
