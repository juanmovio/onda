import bpy, math
exec(bpy.data.texts["onda_lib"].as_string())
from mathutils import Euler, Vector

D = MM
CW = globals().get("COLORWAY", "carbon")
PAL = {
    "carbon": dict(shell="#1E1D1B", face="#141312", tip="#2C2A28", stem="#1E1D1B"),
    "hueso": dict(shell="#ECE8E0", face="#F4F1EB", tip="#D9D4CB", stem="#ECE8E0"),
}[CW]

M = {
    "shell": mat("bud_carcasa_" + CW, PAL["shell"], rough=0.34 if CW == "carbon" else 0.22, coat=0.6, bump=("grano", 900, 0.04)),
    "face": mat("bud_cara_" + CW, PAL["face"], rough=0.12, coat=1.0),
    "tip": mat("bud_silicona_" + CW, PAL["tip"], rough=0.55, sss=0.25, sheen=0.3, bump=("grano", 1400, 0.08)),
    "mesh": mat("bud_malla", "#2E2C2A", rough=0.7, metal=0.6, bump=("perforado", 2600, 0.6)),
    "metal": mat("bud_metal", "#C9C4BA", rough=0.18, metal=1.0, bump=("cepillado", 400, 0.05)),
    "red": mat("rojo_senal", "#B3322A", rough=0.28, coat=0.6),
    "glass": mat("bud_sensor", "#050505", rough=0.05, coat=1.0),
}

HR = 9.2
SW, SD = 5.9, 4.9
STEM_X = HR - SW / 2 - 0.2
TOP, BOT = 4.0, -24.5


def build_bud(name, side=1, root_loc=(0, 0, 0)):
    c = coll(name)
    parts = []
    h = cyl(name + "_cabeza", HR * D, 12 * D, rot=(math.radians(90), 0, 0), verts=128, c=c)
    bevel(h, 4.2 * D, segs=10, angle=60); subsurf(h, 1); shade(h); setm(h, M["shell"]); parts.append(h)
    dome = sphere(name + "_domo", 8.0 * D, loc=(0, 4.2 * D, -0.4 * D), scale=(1, 0.62, 0.96), c=c)
    shade(dome); setm(dome, M["shell"]); parts.append(dome)
    face = cyl(name + "_cara", 4.5 * D, 0.5 * D, loc=(0, -6.05 * D, 0), rot=(math.radians(90), 0, 0), verts=128, c=c)
    bevel(face, 0.2 * D, segs=3, angle=30); shade(face); setm(face, M["face"]); parts.append(face)
    ring = torus(name + "_anillo_cara", 4.85 * D, 0.16 * D, loc=(0, -6.0 * D, 0), rot=(math.radians(90), 0, 0), c=c)
    setm(ring, M["metal"]); parts.append(ring)
    nrot = Euler((math.radians(-90 + 14), 0, math.radians(-14 * side)))
    nloc = Vector((-1.2 * side * D, 7.6 * D, 1.4 * D))
    noz = cyl(name + "_boquilla", 3.0 * D, 6.5 * D, loc=nloc, rot=nrot, verts=64, c=c)
    bevel(noz, 0.5 * D, segs=4); shade(noz); setm(noz, M["shell"]); parts.append(noz)
    axis = nrot.to_matrix() @ Vector((0, 0, 1))
    base = nloc + axis * (1.8 * D)
    prof = [(2.6, 0.0), (3.1, 0.6), (4.6, 1.8), (5.6, 3.4), (5.9, 4.6), (5.6, 5.6), (4.6, 6.3), (3.3, 6.6), (2.3, 6.6), (2.2, 5.6), (2.3, 3.0), (2.6, 0.0)]
    tip = lathe(name + "_punta", [(r * D, z * D) for r, z in prof], c=c)
    tip.location = base; tip.rotation_euler = nrot
    subsurf(tip, 1); setm(tip, M["tip"]); parts.append(tip)
    grill = cyl(name + "_malla", 2.25 * D, 0.3 * D, loc=base + axis * (5.9 * D), rot=nrot, verts=48, c=c)
    setm(grill, M["mesh"]); parts.append(grill)
    sens = sphere(name + "_sensor", 1.25 * D, loc=(2.6 * side * D, 8.15 * D, -3.0 * D), scale=(1, 0.32, 0.72), c=c)
    shade(sens); setm(sens, M["glass"]); parts.append(sens)
    vent = box(name + "_ventilacion", (3.2 * D, 1.3 * D, 0.8 * D), loc=(-1.5 * side * D, 0.8 * D, 9.0 * D), c=c)
    bevel(vent, 0.4 * D, segs=4, angle=30); shade(vent); setm(vent, M["mesh"]); parts.append(vent)
    sx = STEM_X * side
    L = TOP - BOT
    stem = box(name + "_palito", (SW * D, SD * D, (L + 2.9) * D), loc=(sx * D, -0.3 * D, (TOP + BOT - 2.9) / 2 * D), c=c)
    bevel(stem, 2.1 * D, segs=10, angle=30)
    bpy.context.view_layer.objects.active = stem
    bpy.ops.object.modifier_apply(modifier="bevel")
    import bmesh as _bm
    bm = _bm.new(); bm.from_mesh(stem.data)
    for zc in (BOT - 0.25, BOT + 0.35):
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        _bm.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, zc * D - stem.location.z), plane_no=(0, 0, 1))
    bm.to_mesh(stem.data); bm.free()
    shade(stem)
    stem.data.materials.clear()
    for mm in (M["shell"], M["red"], M["metal"]):
        stem.data.materials.append(mm)
    for p in stem.data.polygons:
        z = (p.center.z + stem.location.z) / D
        p.material_index = 2 if z < BOT - 0.25 else (1 if z < BOT + 0.35 else 0)
    parts.append(stem)
    for k in range(3):
        g = box(name + "_tactil_%d" % k, (SW * 0.72 * D, 0.12 * D, 0.18 * D), loc=(sx * D, (-0.3 - SD / 2 - 0.01) * D, (-11.5 - k * 1.1) * D), c=c)
        setm(g, M["face"]); parts.append(g)
    for k in (-1, 1):
        ct = cyl(name + "_contacto_%d" % k, 0.55 * D, 0.2 * D, loc=((sx + k * 1.2) * D, -0.3 * D, (BOT - 2.92) * D), verts=32, c=c)
        setm(ct, M["glass"]); parts.append(ct)
    for k, z in enumerate((TOP - 3.5, BOT + 2.2)):
        mic = cyl(name + "_mic_%d" % k, 0.42 * D, 0.3 * D, loc=(sx * D, (-0.3 - SD / 2) * D, z * D), rot=(math.radians(90), 0, 0), verts=24, c=c)
        setm(mic, M["mesh"]); parts.append(mic)
    root = bpy.data.objects.new(name, None)
    c.objects.link(root)
    for p in parts:
        p.parent = root
    root.location = root_loc
    return root
