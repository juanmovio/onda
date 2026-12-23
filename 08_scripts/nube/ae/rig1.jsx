var comp = compById(2);
comp.openInViewer();
var M = layerById(comp, 14);
M.name = "auricular";
M.transform.scale.setValue([4500, 4500, 4500]);
M.transform.position.setValue([540, 960, 0]);
// guide background (not rendered) so checks read against carbón
var bg = comp.layers.addSolid([0.110, 0.106, 0.098], "guia_fondo", 1080, 1920, 1, 12);
bg.guideLayer = true; bg.moveToEnd();
// remove default camera if any, add our own
for (var i = comp.numLayers; i >= 1; i--) { if (comp.layer(i).matchName == "ADBE Camera Layer") comp.layer(i).remove(); }
var cam = comp.layers.addCamera("cam", [540, 960]);
cam.transform.position.setValue([540, 960, -2200]);
cam.transform.pointOfInterest.setValue([540, 960, 0]);
var co = cam.property("ADBE Camera Options Group");
co.property("ADBE Camera Zoom").setValue(2400);
return {camId: cam.id, bgId: bg.id};
