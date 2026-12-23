import bpy, bmesh, math
from mathutils import Vector, Matrix, Euler
exec(bpy.data.texts["rv_lib"].as_string())


def build_bud(name, side=1, cw="carbon", parent_coll=None):
    M = materials(cw)
    c = coll(name, parent_coll)
    parts = []
    pala = rounded_box(name + "_pala", (9.2 * MM, 6.6 * MM, 24 * MM), 2.6 * MM, 3.0 * MM, c, loc=(0, 0, -6 * MM))
    setm(pala, M["matte"]); parts.append(pala)
    body = uvsphere(name + "_cuerpo", (6.1 * MM, 6.8 * MM, 7.3 * MM), c, loc=(0, 3.5 * MM, 4.2 * MM))
    weighted(body); setm(body, M["gloss"]); parts.append(body)
    # nozzle direction: back (+Y), inward (-x*side), slightly up
    d = Vector((-0.42 * side, 1.0, 0.22)).normalized()
    rotq = Vector((0, 0, 1)).rotation_difference(d)
    base = Vector((0, 3.5 * MM, 4.2 * MM)) + d * 3.0 * MM
    noz = cylinder(name + "_boquilla", 2.75 * MM, 7.0 * MM, c, loc=(0, 0, 3.5 * MM), bevel=0.4 * MM)
    setm(noz, M["gloss"])
    tip_prof = [(2.6, 0.0), (3.4, 0.15), (4.6, 0.7), (5.25, 1.8), (5.45, 3.0), (5.2, 4.3), (4.5, 5.4), (3.4, 6.05), (2.55, 6.15), (2.35, 5.9), (2.35, 0.2), (2.6, 0.0)]
    tip = lathe(name + "_punta", [(r * MM, z * MM) for r, z in tip_prof], c, loc=(0, 0, 4.2 * MM))
    sub = tip.modifiers.new("ss", "SUBSURF"); sub.levels = 1; sub.render_levels = 2
    setm(tip, M["silicone"])
    grill = cylinder(name + "_malla", 2.3 * MM, 0.2 * MM, c, loc=(0, 0, 9.6 * MM), seg=48)
    setm(grill, M["mesh"])
    for o in (noz, tip, grill):
        o.matrix_world = Matrix.Translation(base) @ rotq.to_matrix().to_4x4() @ o.matrix_world
        parts.append(o)
    # logo printed on the front of the paddle
    cr, va = isotype_mesh(name + "_logo", 4.3 * MM, c)
    for o, m in ((cr, M["print"]), (va, M["red"])):
        remesh_flat(o)
        o.location = (0, -3.4 * MM, 0.8 * MM)
        shrink_onto(o, pala, 0.012 * MM)
        setm(o, m); parts.append(o)
    # sensor on the inner side of the body, mic at the foot, charging contacts on the back
    sd = Vector((-0.55 * side, 0.35, 0.55)).normalized()
    sp = Vector((0, 3.5 * MM, 4.2 * MM)) + Vector((sd.x * 6.1 * MM, sd.y * 6.8 * MM, sd.z * 7.3 * MM)) * 0.985
    sen = cylinder(name + "_sensor", 1.3 * MM, 0.25 * MM, c, seg=48, bevel=0.08 * MM)
    sen.matrix_world = Matrix.Translation(sp) @ Vector((0, 0, 1)).rotation_difference(sd).to_matrix().to_4x4()
    setm(sen, M["sensor"]); parts.append(sen)
    mic = cylinder(name + "_mic", 0.45 * MM, 0.3 * MM, c, loc=(0, 0, -18.0 * MM), seg=32)
    setm(mic, M["hole"]); parts.append(mic)
    for k in (-1, 1):
        ct = cylinder(name + "_contacto_%d" % (k + 1), 0.75 * MM, 0.12 * MM, c, seg=48)
        ct.matrix_world = Matrix.Translation((k * 1.6 * MM, 3.28 * MM, -15.0 * MM)) @ Matrix.Rotation(math.radians(90), 4, 'X')
        setm(ct, M["gold"]); parts.append(ct)
    root = bpy.data.objects.new(name, None)
    c.objects.link(root)
    for p in parts:
        p.parent = root
    return root


def split_box(name, size, rv, rh, zcut, gap, c, loc):
    """Rounded box cut horizontally into base and lid with a hairline gap; returns (base, lid)."""
    out = []
    for part in ("base", "tapa"):
        bm = bmesh.new()
        tmp = rounded_box("__tmp", size, rv, rh, c, loc=loc)
        bm.from_mesh(tmp.data)
        bpy.data.objects.remove(tmp, do_unlink=True)
        z = zcut - gap / 2 if part == "base" else zcut + gap / 2
        res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, 1),
                                     clear_outer=(part == "base"), clear_inner=(part == "tapa"))
        edges = [e for e in bm.edges if e.is_boundary]
        for e in edges:
            e.smooth = False
        filled = bmesh.ops.holes_fill(bm, edges=edges, sides=0)
        for f in filled["faces"]:
            f.smooth = False
        o = obj_from_bm(name + "_" + part, bm, c)
        for p in o.data.polygons:
            pass
        out.append(weighted(o))
    return out


def build_case(name="estuche", cw="carbon", parent_coll=None):
    M = materials(cw)
    c = coll(name, parent_coll)
    W_, D_, H_ = 60 * MM, 46 * MM, 32 * MM
    zc = 21 * MM
    base, lid = split_box(name, (W_, D_, H_), 15 * MM, 9 * MM, zc, 0.32 * MM, c, (0, 0, H_ / 2))
    setm(base, M["matte"]); setm(lid, M["matte"])
    for o in (base, lid):
        o.data.materials.append(M["hole"])
        for p in o.data.polygons:
            if not p.use_smooth:
                p.material_index = 1
    parts = [base, lid]
    # LED: stadium light bar in a glossy bezel, on the front just under the seam
    zl = zc - 5.0 * MM
    bez = rounded_box(name + "_bisel", (18.0 * MM, 5.0 * MM, 1.0 * MM), 2.5 * MM, 0.35 * MM, c, segv=12, segh=4)
    bez.matrix_world = Matrix.Translation((0, -D_ / 2 + 0.42 * MM, zl)) @ Matrix.Rotation(math.radians(90), 4, 'X')
    setm(bez, M["sensor"]); parts.append(bez)
    led = rounded_box(name + "_led", (14.5 * MM, 2.3 * MM, 1.0 * MM), 1.15 * MM, 0.3 * MM, c, segv=12, segh=4)
    led.matrix_world = Matrix.Translation((0, -D_ / 2 + 0.38 * MM, zl)) @ Matrix.Rotation(math.radians(90), 4, 'X')
    setm(led, M["led"]); parts.append(led)
    # logo on the lid
    cr, va = isotype_mesh(name + "_logo", 19 * MM, c)
    for o, m in ((cr, M["print"]), (va, M["red"])):
        o.matrix_world = Matrix.Translation((0, 1.5 * MM, H_ + 0.015 * MM)) @ Matrix.Rotation(math.radians(-90), 4, 'X')
        setm(o, m); parts.append(o)
    # USB-C at the back
    usb = rounded_box(name + "_usb", (9.0 * MM, 3.2 * MM, 1.2 * MM), 1.5 * MM, 0.2 * MM, c, segv=10, segh=3)
    usb.matrix_world = Matrix.Translation((0, D_ / 2 - 0.45 * MM, 9 * MM)) @ Matrix.Rotation(math.radians(90), 4, 'X')
    setm(usb, M["hole"]); parts.append(usb)
    root = bpy.data.objects.new(name, None)
    c.objects.link(root)
    for p in parts:
        p.parent = root
    # the lid pivots at the back of the seam
    return root, lid, led
