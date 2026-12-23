// onda linea: 20 s horizontal brand film (uno, pro, ola), same suspense language as the vertical pieces.
CW = 1920; CH = 1080;
GLYPHS.l.l = [168, [[60,0,0,0,0,0,60,-750,0,0,0,0,108,-750,0,0,0,0,108,0,0,0,0,0]]];
var ROOT = "C:/Users/pc/Documents/onda/";
var SH = ["sombra", "uno", "pro", "ola", "final"];
var DUR = 21.5, HIT = 16.6, HIT2 = 17.04, CUT = 18.27;
var old = findComp("onda_linea_motion");
if (old) old.remove();
var comp = app.project.items.addComp("onda_linea_motion", CW, CH, 1, DUR, FPS);
comp.bgColor = DEEP;
var items = {};
for (var i = 0; i < SH.length; i++) {
    var nm = "linea_" + SH[i];
    var it = findItem(nm);
    if (it && it.typeName !== "Footage") { it.remove(); it = null; }
    if (!it && new File(ROOT + "cy_linea/" + SH[i] + "/0001.png").exists) {
        OPS.import_footage({path: ROOT + "cy_linea/" + SH[i] + "/0001.png", sequence: true, name: nm});
        it = findItem(nm);
    }
    if (it && it.mainSource) {
        it.mainSource.conformFrameRate = FPS;
        try { it.mainSource.alphaMode = AlphaMode.STRAIGHT; } catch (e) {}
    }
    items[SH[i]] = it;
}

// ---------- backgrounds and stage light
solid(comp, "fondo", DEEP, 0, DUR);
solid(comp, "fondo_build", CARBON, 15.0, HIT);
function stage(name, t0, t1, col, center, reach) {
    var s = solid(comp, name, [0, 0, 0], t0, t1);
    var e = s.property("ADBE Effect Parade").property(fx(s, "ADBE Ramp", {}));
    e.property("Start of Ramp").setValue(center);
    e.property("Start Color").setValue(col);
    e.property("End of Ramp").setValue([center[0], center[1] + reach]);
    e.property("End Color").setValue([0, 0, 0]);
    e.property("Ramp Shape").setValue(2);
    s.blendingMode = BlendingMode.ADD;
    return s;
}
// a red glow that breathes behind the shots; quiet first, then a pulse as the music builds
var glow = stage("luz_suspenso", 0, 15.0, [0.42, 0.07, 0.05], [960, 620], 820);
glow.property("ADBE Transform Group").property("ADBE Opacity").expression =
    "var b = time < 3 ? 0.25 : (time < 13.2 ? 0.45 : 0.5 + 0.5*Math.exp(-((time-13.28)%0.41)*6)); Math.min(100, (12 + 30*b) * Math.min(1, time/1.5))";
var fin = stage("luz_final", HIT, CUT, [0.55, 0.53, 0.5], [960, 460], 900);
keys(fin.property("ADBE Transform Group").property("ADBE Opacity"), [[HIT, 10], [17.4, 28]], 50);

// ---------- shots
function shot(key, t0, dur, s0, s1, r0, r1, fadeIn) {
    var l = items[key] ? shotLayer(comp, items[key], "s_" + key, t0, dur, 0)
                       : solid(comp, "s_" + key + " (pendiente)", [0.08, 0.075, 0.07], t0, t0 + dur);
    var tg = l.property("ADBE Transform Group");
    keys(tg.property("ADBE Scale"), [[t0, [s0, s0]], [t0 + dur, [s1, s1]]], 30);
    if (r0 !== r1) keys(tg.property("ADBE Rotate Z"), [[t0, r0], [t0 + dur, r1]], 30);
    if (fadeIn) keys(tg.property("ADBE Opacity"), [[t0, 0], [t0 + fadeIn, 100]], false);
    // no glow on the 3D shots: it washes out the low-key renders
    return l;
}
var S1 = shot("sombra", 0, 3.0, 100, 105, 0, 0, 0.8);
var S2 = shot("uno", 3.0, 4.0, 102, 108, -0.6, 0.3, 0.15);
var S3 = shot("pro", 7.0, 4.0, 102, 108, 0.6, -0.3, 0.15);
var S4 = shot("ola", 11.0, 4.0, 101, 109, -0.4, 0.4, 0.15);
var S5 = shot("final", HIT, CUT - HIT, 100, 105, 0, 0, 0.0);
try { S5.property("ADBE Effect Parade").property(1).property("Glow Threshold").setValue(96); } catch (e) {}
try { S2.property("ADBE Effect Parade").property(1).property("Glow Threshold").setValue(92); } catch (e) {}
S5.property("ADBE Transform Group").property("ADBE Scale").expression =
    "var t=time-" + HIT2 + "; t<0 ? value : value*(1+0.015*Math.exp(-t*6))";

// red rings from the headset when the ring LED fires
for (var k = 0; k < 4; k++) {
    var t = 17.05 + k * 0.3;
    var rl = newShape(comp, "anillo_" + k, t, CUT);
    var gc = rl.property("ADBE Root Vectors Group").addProperty("ADBE Vector Group").property("ADBE Vectors Group");
    gc.addProperty("ADBE Vector Shape - Ellipse").property("ADBE Vector Ellipse Size").setValue([300, 300]);
    strokeIt(gc, ROJO, 2.5);
    var rt = rl.property("ADBE Transform Group");
    rt.property("ADBE Position").setValue([960, 470]);
    keys(rt.property("ADBE Scale"), [[t, [100, 100]], [t + 1.8, [620, 620]]], 70);
    keys(rt.property("ADBE Opacity"), [[t, 45], [t + 1.8, 0]], false);
    rl.moveAfter(S5);
}

// ---------- type
var sh = solid(comp, "sombra_texto", [0, 0, 0], 3.0, 15.0);
var m = sh.property("ADBE Mask Parade").addProperty("ADBE Mask Atom");
var ms = new Shape(); ms.vertices = [[-200, 760], [2120, 760], [2120, 1300], [-200, 1300]]; ms.closed = true;
m.property("ADBE Mask Shape").setValue(ms);
m.property("ADBE Mask Feather").setValue([0, 300]);
sh.property("ADBE Transform Group").property("ADBE Opacity").setValue(60);

var WORDS = [["silencio.", "ONDA UNO \u00b7 IN-EAR \u00b7 CANCELACION DE RUIDO", 3.0, 7.0, 3.45],
             ["a solas.", "ONDA PRO \u00b7 VINCHA DE ACERO \u00b7 CUERO", 7.0, 11.0, 7.45],
             ["a pulso.", "ONDA OLA \u00b7 DOBLE RADIADOR PASIVO \u00b7 IP67", 11.0, 15.0, 11.45]];
for (var w = 0; w < WORDS.length; w++) {
    var W = WORDS[w];
    makeWord(comp, "t_w" + w, W[0], "l", {x: 960, y: 930, size: fitSize("l", W[0], 900, 150), align: "center", color: HUESO,
        t0: W[2], t1: W[3], anim: {at: W[4], stagger: 0.06, dur: 0.45, dy: 26}});
    makeMono(comp, "t_s" + w, W[1], {x: 960, y: 998, size: 20, align: "center", color: NACAR, track: 0.16, t0: W[2], t1: W[3],
        anim: {at: W[4] + 0.45}});
}
makeMono(comp, "t_label", "ONDA \u00b7 LINEA 2027", {x: 96, y: 92, size: 22, align: "left", color: HUESO, track: 0.14, t0: 0.6, t1: CUT,
    anim: {at: 0.6}});
var cnt = makeMono(comp, "t_cont", "01 / 03", {x: 1824, y: 92, size: 22, align: "right", color: HUESO, track: 0.14, t0: 3.0, t1: 15.0});
cnt.property("ADBE Text Properties").property("ADBE Text Document").expression = "time < 7 ? '01 / 03' : (time < 11 ? '02 / 03' : '03 / 03')";

// 15.0-16.6: the isotype draws itself, then the wordmark
var S = 2.4;
var iso = makeIsotype(comp, "isotipo_build", 960 - 192 * S / 2, 470, S, 15.0, HIT, [[15.05, 15.45], [15.45, 15.85]]);
glowFx(iso, 40, 40, 0.8);
iso.property("ADBE Transform Group").property("ADBE Anchor Point").setValue([960, 490]);
iso.property("ADBE Transform Group").property("ADBE Position").setValue([960, 490]);
keys(iso.property("ADBE Transform Group").property("ADBE Scale"), [[15.0, [100, 100]], [HIT, [107, 107]]], 40);
makeWordmark(comp, "onda_build", 960, 760, 1.0, HUESO, 15.0, HIT, 15.85);
var bloom = solid(comp, "bloom_build", HUESO, HIT - 0.18, HIT);
keys(bloom.property("ADBE Transform Group").property("ADBE Opacity"), [[HIT - 0.18, 0], [HIT, 90]], false);

// CUT: blackout, then the full lock-up, big and centred
var bk = solid(comp, "blackout", [0, 0, 0], CUT, DUR);
var S2i = 1.7;
var isoF = makeIsotype(comp, "isotipo_final", 960 - 192 * S2i / 2, 330, S2i, CUT + 0.12, DUR, [[CUT + 0.12, CUT + 0.42], [CUT + 0.42, CUT + 0.72]]);
glowFx(isoF, 40, 30, 0.6);
isoF.property("ADBE Transform Group").property("ADBE Anchor Point").setValue([960, 330]);
isoF.property("ADBE Transform Group").property("ADBE Position").setValue([960, 320]);
isoF.property("ADBE Transform Group").property("ADBE Scale").setValue([135, 135]);
makeWordmark(comp, "onda_final", 960, 600, 1.55, HUESO, CUT + 0.12, DUR, CUT + 0.55);
makeWord(comp, "t_tagline", "sonido que se expande.", "l", {x: 960, y: 790, size: 58, align: "center", color: HUESO, t0: CUT, t1: DUR,
    anim: {at: CUT + 1.0, stagger: 0.025, dur: 0.22, dy: 14}});
makeWord(comp, "t_linea", "uno . pro . ola", "b", {x: 960, y: 880, size: 40, align: "center", color: ROJO, t0: CUT, t1: DUR,
    anim: {at: CUT + 1.35, stagger: 0.03, dur: 0.2}});
makeMono(comp, "t_footer", "ONDA \u00b7 2027", {x: 960, y: 1000, size: 20, align: "center", color: NACAR, track: 0.2, t0: CUT, t1: DUR,
    anim: {at: CUT + 1.6}});

// ---------- flashes, grade, fade
var fl = solid(comp, "flash", [1, 1, 1], 0, DUR);
fl.blendingMode = BlendingMode.ADD;
var op = fl.property("ADBE Transform Group").property("ADBE Opacity");
var cuts = [[HIT, 70], [HIT2, 30], [CUT + 0.12, 18]];
var kl = [[0, 0]];
for (var c = 0; c < cuts.length; c++) { kl.push([cuts[c][0] - 1 / FPS, 0]); kl.push([cuts[c][0], cuts[c][1]]); kl.push([cuts[c][0] + 4 / FPS, 0]); }
keys(op, kl, false);
var adj = comp.layers.addSolid([1, 1, 1], "grado", CW, CH, 1);
adj.adjustmentLayer = true;
fx(adj, "ADBE Noise", {"Amount of Noise": 4});
var vig = solid(comp, "vineta", [0, 0, 0], 0, DUR);
var vm = vig.property("ADBE Mask Parade").addProperty("ADBE Mask Atom");
var vs = new Shape(), k0 = 0.5523, cx = 960, cy = 540, rx = 1250, ry = 760;
vs.vertices = [[cx, cy - ry], [cx + rx, cy], [cx, cy + ry], [cx - rx, cy]];
vs.inTangents = [[-rx * k0, 0], [0, -ry * k0], [rx * k0, 0], [0, ry * k0]];
vs.outTangents = [[rx * k0, 0], [0, ry * k0], [-rx * k0, 0], [0, -ry * k0]];
vs.closed = true;
vm.property("ADBE Mask Shape").setValue(vs); vm.inverted = true;
vm.property("ADBE Mask Feather").setValue([500, 500]);
vig.property("ADBE Transform Group").property("ADBE Opacity").setValue(60);
var fade = solid(comp, "fundido", [0, 0, 0], 20.9, DUR);
keys(fade.property("ADBE Transform Group").property("ADBE Opacity"), [[20.9, 0], [DUR, 100]], false);
fl.moveToBeginning(); adj.moveToBeginning(); vig.moveToBeginning(); fade.moveToBeginning();
// audio
var au = findItem("linea_track");
if (!au) { OPS.import_footage({path: ROOT + "ae/linea_track.wav", name: "linea_track"}); au = findItem("linea_track"); }
var al = comp.layers.add(au); al.startTime = 0;
// render queue
var rq = app.project.renderQueue;
while (rq.numItems > 0) rq.item(1).remove();
var ri = rq.items.add(comp);
ri.applyTemplate("Best Settings");
ri.outputModule(1).applyTemplate("H.264 - Match Render Settings - 40 Mbps");
ri.outputModule(1).file = new File(ROOT + "motion/onda-linea.mp4");
app.project.save(new File(ROOT + "ae/onda-linea-motion.aep"));
return {layers: comp.numLayers, id: comp.id};
