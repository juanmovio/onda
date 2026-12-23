// build 2: type, isotype build, final lock-up
var comp = findComp("onda_pro_motion");
comp.openInViewer();
var DETW = [["costura roja.", "COSTURA ROJA \u00b7 CUERO"], ["metal.", "ACERO \u00b7 REGULABLE"], ["confort.", "ALMOHADILLAS MEMORY FOAM"],
            ["aro led.", "ARO LED ROJO"], ["voz clara.", "MIC DESMONTABLE"], ["luz propia.", "ISOTIPO LED"],
            ["2.4 ghz.", "RECEPTOR USB INALAMBRICO"], ["sello propio.", "ISOTIPO GRABADO"]];
var DROPW = ["7.1", "envolvente.", "53 mm.", "graves.", "sin cables.", "30 horas.", "onda", "pro."];
var out = [];

// bottom shade for the type over the detail shots and the drop
var sh = solid(comp, "sombra_texto", [0, 0, 0], 2, 16);
var m = sh.property("ADBE Mask Parade").addProperty("ADBE Mask Atom");
var ms = new Shape(); ms.vertices = [[-200, 1180], [1280, 1180], [1280, 2100], [-200, 2100]]; ms.closed = true;
m.property("ADBE Mask Shape").setValue(ms);
m.property("ADBE Mask Feather").setValue([0, 420]);
sh.property("ADBE Transform Group").property("ADBE Opacity").setValue(72);
sh.property("ADBE Transform Group").property("ADBE Opacity").expression = "(time>=10 && time<12) ? 0 : value";

// 0-2: encend\u00e9.
var s0 = fitSize("l", "encend\u00e9.", 880, 230);
makeWord(comp, "t_encende", "encend\u00e9.", "l", {x: 540, y: 1655, size: s0, align: "center", color: HUESO, t0: 0, t1: 2,
    anim: {at: 0.9, stagger: 0.07, dur: 0.35, dy: 36}});
makeMono(comp, "t_isotipo_led", "ISOTIPO LED", {x: 540, y: 1740, size: 22, align: "center", color: NACAR, track: 0.14, t0: 0, t1: 2,
    anim: {at: 1.3, stagger: 0.02, dur: 0.2}});

// 2-10: details
for (var d = 0; d < 8; d++) {
    var t = 2 + d, w = DETW[d][0];
    makeWord(comp, "t_det_" + d, w, "b", {x: 540, y: 1705, size: fitSize("b", w, 940, 200), align: "center", color: (d === 5 ? ROJO : HUESO),
        t0: t, t1: t + 1, anim: {at: t + 0.04, stagger: 0.03, dur: 0.3, dy: 80}});
    makeMono(comp, "t_spec_" + d, DETW[d][1], {x: 540, y: 1784, size: 21, align: "center", color: NACAR, track: 0.14, t0: t, t1: t + 1,
        anim: {at: t + 0.22, stagger: 0.012, dur: 0.18}});
    makeMono(comp, "t_cont_" + d, "0" + (d + 1) + " / 08", {x: 1008, y: 128, size: 24, align: "right", color: HUESO, track: 0.14, t0: t, t1: t + 1});
}
// progress bar
var pb = newShape(comp, "barra_progreso", 2, 10);
var pr = pb.property("ADBE Root Vectors Group");
var g1 = pr.addProperty("ADBE Vector Group"); g1.name = "seg";
var r1 = g1.property("ADBE Vectors Group").addProperty("ADBE Vector Shape - Rect");
r1.property("ADBE Vector Rect Size").setValue([109, 3]);
g1.property("ADBE Vectors Group").addProperty("ADBE Vector Graphic - Fill").property("ADBE Vector Fill Color").setValue(ROJO);
var g2 = pr.addProperty("ADBE Vector Group"); g2.name = "fondo";
var r2 = g2.property("ADBE Vectors Group").addProperty("ADBE Vector Shape - Rect");
r2.property("ADBE Vector Rect Size").setValue([936, 3]); r2.property("ADBE Vector Rect Position").setValue([540, 162]);
g2.property("ADBE Vectors Group").addProperty("ADBE Vector Graphic - Fill").property("ADBE Vector Fill Color").setValue(SOMBRA);
var segp = pr.property("seg").property("ADBE Vectors Group").property(1).property("ADBE Vector Rect Position");
segp.expression = "var k=Math.max(0,Math.min(7,Math.floor(time-2))); [72+117*k+58.5, 162]";

// 12-16: drop words
for (var b = 0; b < 8; b++) {
    var tb = 12 + 0.5 * b, wd = DROPW[b];
    makeWord(comp, "t_drop_" + b, wd, "b", {x: 540, y: 1745, size: fitSize("b", wd, 1000, 300), align: "center", color: (b === 2 ? ROJO : HUESO),
        t0: tb, t1: tb + 0.5, anim: {at: tb, stagger: 0.025, dur: 0.2, dy: 110}});
    makeMono(comp, "t_dcont_" + b, "0" + (b + 1) + " / 08", {x: 1008, y: 128, size: 24, align: "right", color: HUESO, track: 0.14, t0: tb, t1: tb + 0.5});
}

// 10-12: the isotype draws itself, then onda + pro
var S = 3.1;
var iso = makeIsotype(comp, "isotipo_build", 540 - 192 * S / 2, 880, S, 10, 12, [[10.05, 10.58], [10.58, 11.1]]);
glowFx(iso, 40, 40, 0.8);
keys(iso.property("ADBE Transform Group").property("ADBE Scale"), [[10, [100, 100]], [12, [106, 106]]], 40);
iso.property("ADBE Transform Group").property("ADBE Anchor Point").setValue([540, 900]);
iso.property("ADBE Transform Group").property("ADBE Position").setValue([540, 900]);
makeWordmark(comp, "onda_build", 540, 1300, 1.25, HUESO, 10, 12, 11.1);
makeWord(comp, "t_pro_build", "pro", "b", {x: 540, y: 1545, size: 110, align: "center", color: ROJO, t0: 10, t1: 12,
    anim: {at: 11.55, stagger: 0.04, dur: 0.22, dy: 30}});
var bloom = solid(comp, "bloom_build", HUESO, 11.8, 12);
keys(bloom.property("ADBE Transform Group").property("ADBE Opacity"), [[11.8, 0], [12, 90]], false);

// 16-20: final lock-up
makeWordmark(comp, "onda_final", 540 - 95, 1600, 1.25, HUESO, 16, 20, 17.9);
makeWord(comp, "t_pro_final", "pro", "b", {x: 540 + 236, y: 1662, size: 118, align: "left", color: ROJO, t0: 16, t1: 20,
    anim: {at: 18.25, stagger: 0.05, dur: 0.25, dy: 0, scale: 60}});
makeWord(comp, "t_tagline", "sonido que se expande.", "l", {x: 540, y: 1790, size: 54, align: "center", color: HUESO, t0: 16, t1: 20,
    anim: {at: 18.5, stagger: 0.035, dur: 0.2}});
makeMono(comp, "t_footer", "ONDA PRO \u00b7 2027", {x: 540, y: 1862, size: 24, align: "center", color: NACAR, track: 0.14, t0: 16, t1: 20,
    anim: {at: 19.0, stagger: 0.02, dur: 0.25}});
makeMono(comp, "t_label", "ONDA PRO", {x: 72, y: 128, size: 24, align: "left", color: HUESO, track: 0.14, t0: 0.3, t1: 19.4,
    anim: {at: 0.3, stagger: 0.03, dur: 0.3}});
return {layers: comp.numLayers};
