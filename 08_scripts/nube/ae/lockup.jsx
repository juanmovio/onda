// final lock-up bottom-left so the dongle doesn't cover "pro"
var c = findComp("onda_pro_motion");
var R = ["onda_final", "t_pro_final", "t_tagline", "t_footer"];
for (var k = 0; k < R.length; k++) { var ly = c.layer(R[k]); if (ly) ly.remove(); }
var X = 72;
makeWordmark(c, "onda_final", X + 224, 1590, 1.0, HUESO, 16, 20, 17.9);
makeWord(c, "t_pro_final", "pro", "b", {x: X + 448 + 26, y: 1652, size: 100, align: "left", color: ROJO, t0: 16, t1: 20,
    anim: {at: 18.25, stagger: 0.05, dur: 0.25, dy: 0, scale: 60}});
makeWord(c, "t_tagline", "sonido que se expande.", "l", {x: X, y: 1752, size: 50, align: "left", color: HUESO, t0: 16, t1: 20,
    anim: {at: 18.5, stagger: 0.035, dur: 0.2}});
makeMono(c, "t_footer", "ONDA PRO · 2027", {x: X, y: 1840, size: 24, align: "left", color: NACAR, track: 0.14, t0: 16, t1: 20,
    anim: {at: 19.0, stagger: 0.02, dur: 0.25}});
var T = ["flash", "grado", "vineta", "fundido", "p_track"];
for (var t = 0; t < T.length; t++) { var l = c.layer(T[t]); if (l) l.moveToBeginning(); }
return {n: c.numLayers};
