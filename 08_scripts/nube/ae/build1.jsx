// build 1: comp, footage, backgrounds, shots with camera moves and glow
var ROOT = "C:/Users/pc/Documents/onda/";
var SH = [["encendido", 1], ["costura", 101], ["tornillos", 151], ["cuero", 201], ["aro", 251], ["mic", 301],
          ["led", 351], ["usb", 401], ["grabado", 451], ["giro", 501], ["final", 601]];
var old = findComp("onda_pro_motion");
if (old) old.remove();
var comp = app.project.items.addComp("onda_pro_motion", CW, CH, 1, 20, FPS);
comp.bgColor = DEEP;
var items = {};
for (var i = 0; i < SH.length; i++) {
    var nm = "cy_" + SH[i][0];
    var it = findItem(nm);
    if (!it) {
        var num = ("0000" + SH[i][1]).slice(-4);
        var r = OPS.import_footage({path: ROOT + "cy_ae/" + SH[i][0] + "/" + num + ".png", sequence: true, name: nm});
        it = findItem(nm);
    }
    it.mainSource.conformFrameRate = FPS;
    try { it.mainSource.alphaMode = AlphaMode.STRAIGHT; } catch (e) {}
    items[SH[i][0]] = it;
}
comp.openInViewer();

// ---------- backgrounds
solid(comp, "fondo_oscuro", DEEP, 0, 10);
solid(comp, "fondo_build", CARBON, 10, 12);
var BEATC = [ROJO, CARBON, CARBON, ROJO, CARBON, ROJO, CARBON, ROJO];
for (var b = 0; b < 8; b++) solid(comp, "fondo_beat_" + (b + 1), BEATC[b], 12 + b * 0.5, 12.5 + b * 0.5);
solid(comp, "fondo_final", CARBON, 16, 20);

// stage light behind the product (additive radial ramp)
function stage(name, t0, t1, col, op, expr) {
    var s = solid(comp, name, [0, 0, 0], t0, t1);
    var nmr = fx(s, "ADBE Ramp", {});
    var e = s.property("ADBE Effect Parade").property(nmr);
    e.property("Start of Ramp").setValue([540, 900]);
    e.property("Start Color").setValue(col);
    e.property("End of Ramp").setValue([540, 1900]);
    e.property("End Color").setValue([0, 0, 0]);
    e.property("Ramp Shape").setValue(2);
    s.blendingMode = BlendingMode.ADD;
    s.property("ADBE Transform Group").property("ADBE Opacity").setValue(op);
    if (expr) s.property("ADBE Transform Group").property("ADBE Opacity").expression = expr;
    return s;
}
var st1 = stage("luz_detalles", 2, 10, [0.45, 0.10, 0.08], 35);
var stp = st1.property("ADBE Effect Parade").property(1).property("Start of Ramp");
keys(stp, [[2, [200, 700]], [6, [880, 1100]], [10, [300, 800]]], 40);
stage("luz_drop", 12, 16, [0.9, 0.88, 0.84], 30, "var tt=(time-12)%0.5; 22+38*Math.exp(-tt*8)");
var stf = stage("luz_final", 16, 20, [0.55, 0.53, 0.5], 0);
keys(stf.property("ADBE Transform Group").property("ADBE Opacity"), [[16.3, 0], [18, 28]], 50);

// ---------- shots
var SHAKE = "var tt=(time-%T%)%0.5; var a=%A%*Math.exp(-tt*9); value+[Math.sin(time*91)*a, Math.cos(time*77)*a]";
function camKeys(l, t, s0, s1, r0, x0) {
    var tg = l.property("ADBE Transform Group");
    keys(tg.property("ADBE Scale"), [[t, [s0, s0]], [t + l.outPoint - l.inPoint, [s1, s1]]], 75);
    if (r0) keys(tg.property("ADBE Rotate Z"), [[t, r0], [t + 0.7, 0]], 80);
    if (x0) keys(tg.property("ADBE Position"), [[t, [540 + x0, 960]], [t + 0.8, [540, 960]]], 80);
}
var L = {};
L.enc = shotLayer(comp, items.encendido, "s_encendido", 0, 2, 0);
camKeys(L.enc, 0, 100, 112, 0, 0);
keys(L.enc.property("ADBE Transform Group").property("ADBE Rotate Z"), [[0, 0], [2, 1.5]], 40);
var DET = ["costura", "tornillos", "cuero", "aro", "mic", "led", "usb", "grabado"];
for (var d = 0; d < 8; d++) {
    var t = 2 + d;
    var l = shotLayer(comp, items[DET[d]], "s_" + DET[d], t, 1, 0.06);
    if (d % 2 === 0) camKeys(l, t, 128, 108, -2.5, -40); else camKeys(l, t, 104, 120, 2.5, 40);
    if (d >= 4) l.property("ADBE Transform Group").property("ADBE Position").expression = SHAKE.replace("%T%", "6").replace("%A%", "9");
    L[DET[d]] = l;
}
L.giro = shotLayer(comp, items.giro, "s_giro", 12, 4, 0, 125);
var gt = L.giro.property("ADBE Transform Group");
gt.property("ADBE Scale").expression = "var tt=(time-12)%0.5; var k=1.12-0.10*Math.min(1,tt*3)+0.05*Math.exp(-tt*8); [100*k,100*k]";
gt.property("ADBE Rotate Z").expression = "var b=Math.floor((time-12)/0.5); var tt=(time-12)%0.5; var r=[-3,2,-2,3,-2,2,-3,0][Math.max(0,Math.min(7,b))]; r*Math.exp(-tt*6)";
gt.property("ADBE Position").expression = SHAKE.replace("%T%", "12").replace("%A%", "14");
var INS = [["led", 13.0, 0.35], ["usb", 14.0, 0.5], ["aro", 15.0, 0.2]];
for (var n = 0; n < 3; n++) {
    var li = shotLayer(comp, items[INS[n][0]], "s_drop_" + INS[n][0], INS[n][1], 0.5, INS[n][2]);
    camKeys(li, INS[n][1], 118, 104, n % 2 ? 2 : -2, 0);
    L["ins" + n] = li;
}
L.fin = shotLayer(comp, items.final, "s_final", 16, 4, 0);
keys(L.fin.property("ADBE Transform Group").property("ADBE Scale"), [[16, [106, 106]], [20, [100, 100]]], 40);
var all = [L.enc, L.giro, L.fin, L.ins0, L.ins1, L.ins2];
for (var q = 0; q < DET.length; q++) all.push(L[DET[q]]);
for (var g = 0; g < all.length; g++) glowFx(all[g], 62, 55, 1.15);
return {comp: comp.id, layers: comp.numLayers};
