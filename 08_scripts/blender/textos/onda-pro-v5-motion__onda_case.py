import bpy, bmesh, math
exec(bpy.data.texts["onda_lib"].as_string())
from mathutils import Vector, Euler

D = MM
CW = globals().get("COLORWAY", "carbon")
CASE = {"carbon": "#1C1B19", "hueso": "#ECE8E0"}[CW]
INSIDE = {"carbon": "#262422", "hueso": "#DEDAD2"}[CW]
PRINT = {"carbon": "#9A948A", "hueso": "#4A4743"}[CW]
MC = {
    "case": mat("estuche_" + CW, CASE, rough=0.42 if CW == "carbon" else 0.3, coat=0.35, bump=("grano", 700, 0.05)),
    "inside": mat("estuche_interior_rojo", "#9E2A23", rough=0.85, sheen=0.6, bump=("grano", 1800, 0.18)),
    "print": mat("logo_impreso_" + CW, PRINT, rough=0.35, coat=0.4),
    "metal": bpy.data.materials.get("bud_metal") or mat("bud_metal", "#C9C4BA", rough=0.18, metal=1.0),
    "red": bpy.data.materials.get("rojo_senal") or mat("rojo_senal", "#B3322A", rough=0.28, coat=0.6),
    "port": mat("puerto", "#0B0B0B", rough=0.4),
}
led = bpy.data.materials.get("led") or bpy.data.materials.new("led")
led.use_nodes = True
pl = led.node_tree.nodes["Principled BSDF"]
pl.inputs["Emission Color"].default_value = srgb("#F4F1EB")
pl.inputs["Emission Strength"].default_value = 6.0
MC["led"] = led

R0 = 31.0
H_BASE, H_TOP = 24.0, 32.0
HINGE = Vector((0, (R0 + 0.6) * D, (H_BASE + 0.2) * D))


def merge(o, dist=1e-6):
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=dist)
    bm.to_mesh(o.data); bm.free()
    return o


def annulus(bm, cx, cy, ro, ri, seg=96, a0=0.0, a1=2 * math.pi):
    full = abs(a1 - a0 - 2 * math.pi) < 1e-6
    n = seg if full else seg + 1
    outer, inner = [], []
    for k in range(n):
        a = a0 + (a1 - a0) * k / seg
        outer.append(bm.verts.new((cx + ro * math.cos(a), cy + ro * math.sin(a), 0)))
        inner.append(bm.verts.new((cx + ri * math.cos(a), cy + ri * math.sin(a), 0)))
    for k in range(seg):
        k2 = (k + 1) % n if full else k + 1
        bm.faces.new((outer[k], outer[k2], inner[k2], inner[k]))


def quad(bm, x, y, w, h):
    v = [bm.verts.new(p) for p in ((x, y, 0), (x + w, y, 0), (x + w, y + h, 0), (x, y + h, 0))]
    bm.faces.new(v)


def wordmark_mesh(name, width_mm, c):
    T, GAP, ASC, OSC, OV = 8, 16, 52, 11, 1.2
    bm = bmesh.new()
    dys = (-OSC, OSC, -OSC, OSC)
    x = 0
    annulus(bm, x + 50, -(50 + dys[0]), 50 + OV, 50 + OV - T); x += 100 + GAP
    dy = dys[1]
    quad(bm, x, -(100 + dy), T, 100)
    annulus(bm, x + 50, -(50 + dy), 50, 50 - T, seg=48, a0=0, a1=math.pi)
    quad(bm, x + 100 - T, -(100 + dy), T, 50); x += 100 + GAP
    dy = dys[2]
    annulus(bm, x + 50, -(50 + dy), 50 + OV, 50 + OV - T)
    quad(bm, x + 100 - T, -(100 + dy), T, 100 + ASC); x += 100 + GAP
    dy = dys[3]
    annulus(bm, x + 50, -(50 + dy), 50 + OV, 50 + OV - T)
    quad(bm, x + 100 - T, -(100 + dy), T, 100)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); c.objects.link(o)
    k = width_mm / 448.0 * D
    for v in me.vertices:
        v.co.x = (v.co.x - 224) * k
        v.co.y = (v.co.y + 24) * k
    return o


def build_case(name="estuche"):
    c = coll(name)
    pb = [(0, 0), (20, 0), (25.5, 0.6), (28.8, 2.6), (30.6, 5.8), (31.0, 9.5), (31.0, 23.2), (30.75, 23.85), (30.2, 24.0), (0, 24.0)]
    base = lathe(name + "_base", [(r * D, z * D) for r, z in pb], axis_steps=192, c=c)
    merge(base)
    cutters = []
    for hx, hy, sy, dirx, tx in ((-11.5, 6.0, 12.45, 1, -1.4), (11.5, -12.45, -6.0, -1, 1.4)):
        cutters.append(cyl(name + "_hueco_cabeza", 10.5 * D, 16 * D, loc=(hx * D, hy * D, 18.0 * D), verts=96, c=c))
        cutters.append(cyl(name + "_hueco_punta", 7.4 * D, 12 * D, loc=((hx + tx) * D, (hy - 1.2) * D, 8.5 * D), verts=64, c=c))
        st = box(name + "_hueco_palito", (29.6 * D, 7.6 * D, 16 * D), loc=((hx + 10.25 * dirx) * D, sy * D, 22.3 * D), c=c)
        bevel(st, 2.4 * D, segs=6, angle=30)
        cutters.append(st)
    for ct in cutters:
        boolean(base, ct)
    for ct in cutters:
        bpy.data.objects.remove(ct, do_unlink=True)
    shade(base); setm(base, MC["case"])
    base.data.materials.append(MC["inside"])
    for p in base.data.polygons:
        cz = p.center.z / D
        rr = math.hypot(p.center.x, p.center.y) / D
        if 3.0 < cz < 23.95 and rr < 29.4:
            p.material_index = 1
    pt = [(0, 24.4), (30.2, 24.4), (30.75, 24.55), (31.0, 25.2), (31.0, 26.2), (30.4, 28.6), (28.6, 30.7), (25.5, 31.8), (21.0, 32.0), (0, 32.0)]
    lid = lathe(name + "_tapa", [(r * D, z * D) for r, z in pt], axis_steps=192, c=c)
    merge(lid); shade(lid); setm(lid, MC["case"])
    gk = torus(name + "_junta_roja", (R0 - 0.45) * D, 0.32 * D, loc=(0, 0, 24.2 * D), c=c, maj=192, mino=12)
    setm(gk, MC["red"])
    hg = cyl(name + "_bisagra", 2.1 * D, 15 * D, loc=HINGE, rot=(0, math.radians(90), 0), verts=48, c=c)
    bevel(hg, 0.5 * D, segs=4); shade(hg); setm(hg, MC["metal"])
    port = box(name + "_usb_c", (8.6 * D, 2.0 * D, 3.0 * D), loc=(0, 30.6 * D, 11.0 * D), c=c)
    bevel(port, 1.45 * D, segs=8, angle=30); shade(port); setm(port, MC["port"])
    btn = cyl(name + "_boton", 2.2 * D, 1.2 * D, loc=(-14 * D, 27.5 * D, 11 * D), rot=(math.radians(90), 0, math.radians(-27)), verts=48, c=c)
    bevel(btn, 0.4 * D, segs=4); shade(btn); setm(btn, MC["metal"])
    ld = sphere(name + "_led", 0.9 * D, loc=(0, -30.85 * D, 17.5 * D), scale=(1, 0.4, 1), c=c)
    setm(ld, MC["led"])
    wmk = wordmark_mesh(name + "_logo", 26.0, c)
    wmk.location = (0, -2.0 * D, 32.02 * D)
    setm(wmk, MC["print"])
    lid_root = bpy.data.objects.new(name + "_pivote_tapa", None)
    c.objects.link(lid_root)
    lid_root.location = HINGE
    bpy.context.view_layer.update()
    for o in (lid, wmk):
        o.parent = lid_root
        o.matrix_parent_inverse = lid_root.matrix_world.inverted()
    root = bpy.data.objects.new(name, None); c.objects.link(root)
    for o in (base, gk, hg, port, btn, ld, lid_root):
        o.parent = root
    return root, lid_root


def place_buds_in_case(bud_r, bud_l, case_root):
    for b, (sx, sy, rz) in ((bud_r, (-11.5, 6.0, math.radians(90))), (bud_l, (11.5, -12.45, math.radians(-90)))):
        b.parent = case_root
        b.location = (sx * D, sy * D, 17.6 * D)
        b.rotation_euler = Euler((math.radians(-90), 0, rz), "XYZ")
