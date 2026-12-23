// build 3: final rings, flashes, grade, audio, save
var ROOT = "C:/Users/pc/Documents/onda/";
var comp = findComp("onda_pro_motion");
comp.openInViewer();
var fin = comp.layer("s_final");
// red rings expanding behind the headset in the final
for (var k = 0; k < 5; k++) {
    var t = 17.45 + k * 0.3;
    var rl = newShape(comp, "anillo_" + k, t, 20);
    var gr = rl.property("ADBE Root Vectors Group").addProperty("ADBE Vector Group");
    var gc = gr.property("ADBE Vectors Group");
    var el = gc.addProperty("ADBE Vector Shape - Ellipse");
    el.property("ADBE Vector Ellipse Size").setValue([360, 360]);
    strokeIt(gc, ROJO, 3);
    var tg = rl.property("ADBE Transform Group");
    tg.property("ADBE Anchor Point").setValue([0, 0]); tg.property("ADBE Position").setValue([540, 760]);
    keys(tg.property("ADBE Scale"), [[t, [100, 100]], [t + 1.8, [560, 560]]], 70);
    keys(tg.property("ADBE Opacity"), [[t, 60], [t + 1.8, 0]], false);
    rl.moveAfter(comp.layer("s_final"));
}
// white flashes on the cuts
var fl = solid(comp, "flash", [1, 1, 1], 0, 20);
fl.blendingMode = BlendingMode.ADD;
var op = fl.property("ADBE Transform Group").property("ADBE Opacity");
var cuts = [[2, 85], [3, 30], [4, 30], [5, 30], [6, 70], [7, 30], [8, 30], [9, 30], [12, 85], [12.5, 35], [13, 35], [13.5, 35], [14, 35], [14.5, 35], [15, 35], [15.5, 35], [16, 60]];
var kl = [[0, 0]];
for (var c = 0; c < cuts.length; c++) { kl.push([cuts[c][0] - 1 / FPS, 0]); kl.push([cuts[c][0], cuts[c][1]]); kl.push([cuts[c][0] + 3 / FPS, 0]); }
keys(op, kl, false);
// grade: grain + vignette + fade out
var adj = comp.layers.addSolid([1, 1, 1], "grado", CW, CH, 1);
adj.adjustmentLayer = true;
fx(adj, "ADBE Noise", {"Amount of Noise": 4});
var vig = solid(comp, "vineta", [0, 0, 0], 0, 20);
var vm = vig.property("ADBE Mask Parade").addProperty("ADBE Mask Atom");
var vs = new Shape(), k0 = 0.5523;
var cx = 540, cy = 960, rx = 760, ry = 1250;
vs.vertices = [[cx, cy - ry], [cx + rx, cy], [cx, cy + ry], [cx - rx, cy]];
vs.inTangents = [[-rx * k0, 0], [0, -ry * k0], [rx * k0, 0], [0, ry * k0]];
vs.outTangents = [[rx * k0, 0], [0, ry * k0], [-rx * k0, 0], [0, -ry * k0]];
vs.closed = true;
vm.property("ADBE Mask Shape").setValue(vs);
vm.inverted = true;
vm.property("ADBE Mask Feather").setValue([600, 600]);
vig.property("ADBE Transform Group").property("ADBE Opacity").setValue(55);
var fade = solid(comp, "fundido", [0, 0, 0], 19.3, 20);
keys(fade.property("ADBE Transform Group").property("ADBE Opacity"), [[19.3, 0], [20, 100]], false);
// audio
var au = findItem("p_track");
if (!au) { OPS.import_footage({path: ROOT + "ae/p_track.wav", name: "p_track"}); au = findItem("p_track"); }
var al = comp.layers.add(au); al.startTime = 0;
app.project.save(new File(ROOT + "ae/onda-pro-motion.aep"));
return {layers: comp.numLayers, saved: app.project.file ? app.project.file.fsName : null};
