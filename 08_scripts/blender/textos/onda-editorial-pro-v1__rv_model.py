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
    cr, va = isotype_mesh(name + "_logo", 4.3 * MM, c)
    for o, m in ((cr, M["print"]), (va, M["red"])):
        remesh_flat(o)
        o.location = (0, -3.4 * MM, 0.8 * MM)
        shrink_onto(o, pala, 0.012 * MM)
        setm(o, m); parts.append(o)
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
    out = []
    for part in ("base", "tapa"):
        bm = bmesh.new()
        tmp = rounded_box("__tmp", size, rv, rh, c, loc=loc)
        bm.from_mesh(tmp.data)
        bpy.data.objects.remove(tmp, do_unlink=True)
        z = zcut - gap / 2 if part == "base" else zcut + gap / 2
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, 1),
                               clear_outer=(part == "base"), clear_inner=(part == "tapa"))
        edges = [e for e in bm.edges if e.is_boundary]
        for e in edges:
            e.smooth = False
        filled = bmesh.ops.holes_fill(bm, edges=edges, sides=0)
        for f in filled["faces"]:
            f.smooth = False
        o = obj_from_bm(name + "_" + part, bm, c)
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
    zl = zc - 5.0 * MM
    bez = rounded_box(name + "_bisel", (18.0 * MM, 5.0 * MM, 1.0 * MM), 2.5 * MM, 0.35 * MM, c, segv=12, segh=4)
    bez.matrix_world = Matrix.Translation((0, -D_ / 2 + 0.42 * MM, zl)) @ Matrix.Rotation(math.radians(90), 4, 'X')
    setm(bez, M["sensor"]); parts.append(bez)
    led = rounded_box(name + "_led", (14.5 * MM, 2.3 * MM, 1.0 * MM), 1.15 * MM, 0.3 * MM, c, segv=12, segh=4)
    led.matrix_world = Matrix.Translation((0, -D_ / 2 + 0.38 * MM, zl)) @ Matrix.Rotation(math.radians(90), 4, 'X')
    setm(led, M["led"]); parts.append(led)
    cr, va = isotype_mesh(name + "_logo", 19 * MM, c)
    for o, m in ((cr, M["print"]), (va, M["red"])):
        o.matrix_world = Matrix.Translation((0, 1.5 * MM, H_ + 0.015 * MM)) @ Matrix.Rotation(math.radians(-90), 4, 'X')
        setm(o, m); parts.append(o)
    usb = rounded_box(name + "_usb", (9.0 * MM, 3.2 * MM, 1.2 * MM), 1.5 * MM, 0.2 * MM, c, segv=10, segh=3)
    usb.matrix_world = Matrix.Translation((0, D_ / 2 - 0.45 * MM, 9 * MM)) @ Matrix.Rotation(math.radians(90), 4, 'X')
    setm(usb, M["hole"]); parts.append(usb)
    root = bpy.data.objects.new(name, None)
    c.objects.link(root)
    for p in parts:
        p.parent = root
    return root, lid, led


def apply_mods(o):
    with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o], selected_editable_objects=[o]):
        for m in list(o.modifiers):
            bpy.ops.object.modifier_apply(modifier=m.name)


def build_bud2(name, side=1, cw="carbon", parent_coll=None, voxel=0.00011):
    """One molded shell: paddle + body + nozzle collar unioned, voxel-remeshed and smoothed so the
    junctions read as real moulded fillets. Matte paddle, gloss head (two-finish part)."""
    M = materials(cw)
    c = coll(name, parent_coll)
    pala = rounded_box(name + "_cuerpo", (9.0 * MM, 6.4 * MM, 25 * MM), 2.7 * MM, 3.2 * MM, c, loc=(0, 0, -7 * MM))
    body = uvsphere(name + "_tmpb", (6.4 * MM, 6.6 * MM, 7.0 * MM), c, loc=(0, 3.4 * MM, 3.6 * MM))
    d = Vector((-0.45 * side, 1.0, 0.2)).normalized()
    rotq = Vector((0, 0, 1)).rotation_difference(d)
    base = Vector((0, 3.4 * MM, 3.6 * MM)) + d * 2.5 * MM
    collar = cylinder(name + "_tmpc", 3.1 * MM, 7.0 * MM, c, loc=(0, 0, 3.5 * MM), bevel=0.6 * MM)
    collar.matrix_world = Matrix.Translation(base) @ rotq.to_matrix().to_4x4()
    for o in (body, collar):
        apply_mods(o)
    apply_mods(pala)
    for o in (body, collar):
        b = pala.modifiers.new("u_" + o.name, "BOOLEAN"); b.operation = 'UNION'; b.object = o; b.solver = 'EXACT'
    apply_mods(pala)
    for o in (body, collar):
        bpy.data.objects.remove(o, do_unlink=True)
    rm = pala.modifiers.new("vox", "REMESH"); rm.mode = 'VOXEL'; rm.voxel_size = voxel; rm.adaptivity = 0.0
    apply_mods(pala)
    sm = pala.modifiers.new("lisa", "SMOOTH"); sm.factor = 0.9; sm.iterations = 8
    apply_mods(pala)
    for p in pala.data.polygons:
        p.use_smooth = True
    pala.data.materials.clear(); pala.data.materials.append(M["matte"]); pala.data.materials.append(M["gloss"])
    for p in pala.data.polygons:
        x, y, z = p.center
        matte = (y < 0.9 * MM and z < 6.2 * MM) or z < -2.0 * MM
        p.material_index = 0 if matte else 1
    parts = [pala]
    noz = cylinder(name + "_boquilla", 2.45 * MM, 3.0 * MM, c, loc=(0, 0, 8.2 * MM), bevel=0.3 * MM)
    setm(noz, M["gloss"])
    tip_prof = [(2.45, 0.0), (3.3, 0.15), (4.5, 0.7), (5.15, 1.8), (5.35, 3.0), (5.1, 4.3), (4.4, 5.4), (3.3, 6.05), (2.45, 6.15), (2.25, 5.9), (2.25, 0.2), (2.45, 0.0)]
    tip = lathe(name + "_punta", [(r * MM, z * MM) for r, z in tip_prof], c, loc=(0, 0, 7.6 * MM))
    sub = tip.modifiers.new("ss", "SUBSURF"); sub.levels = 1; sub.render_levels = 2
    setm(tip, M["silicone"])
    grill = cylinder(name + "_malla", 2.2 * MM, 0.15 * MM, c, loc=(0, 0, 13.0 * MM), seg=48)
    setm(grill, M["mesh"])
    for o in (noz, tip, grill):
        o.matrix_world = Matrix.Translation(base) @ rotq.to_matrix().to_4x4() @ o.matrix_world
        parts.append(o)
    cr, va = isotype_mesh(name + "_logo", 4.2 * MM, c)
    for o, m in ((cr, M["print"]), (va, M["red"])):
        remesh_flat(o)
        o.location = (0, -3.6 * MM, 0.6 * MM)
        shrink_onto(o, pala, 0.01 * MM)
        setm(o, m); parts.append(o)
    sd = Vector((-0.6 * side, 0.45, 0.4)).normalized()
    sp = Vector((0, 3.4 * MM, 3.6 * MM)) + Vector((sd.x * 6.4 * MM, sd.y * 6.6 * MM, sd.z * 7.0 * MM)) * 0.97
    sen = cylinder(name + "_sensor", 1.2 * MM, 0.3 * MM, c, seg=48, bevel=0.08 * MM)
    sen.matrix_world = Matrix.Translation(sp) @ Vector((0, 0, 1)).rotation_difference(sd).to_matrix().to_4x4()
    setm(sen, M["sensor"]); parts.append(sen)
    mic = cylinder(name + "_mic", 0.42 * MM, 0.3 * MM, c, loc=(0, 0, -19.55 * MM), seg=32)
    setm(mic, M["hole"]); parts.append(mic)
    for k in (-1, 1):
        ct = cylinder(name + "_contacto_%d" % (k + 1), 0.72 * MM, 0.12 * MM, c, seg=48)
        ct.matrix_world = Matrix.Translation((k * 1.5 * MM, 3.17 * MM, -16.0 * MM)) @ Matrix.Rotation(math.radians(90), 4, 'X')
        setm(ct, M["gold"]); parts.append(ct)
    root = bpy.data.objects.new(name, None)
    c.objects.link(root)
    for p in parts:
        p.parent = root
    return root


def shrink_axis(o, target, offset, axis):
    m = o.modifiers.new("sw", "SHRINKWRAP")
    m.target = target; m.wrap_method = 'PROJECT'
    m.use_project_x = axis == 'X'; m.use_project_y = axis == 'Y'; m.use_project_z = axis == 'Z'
    m.use_negative_direction = True; m.use_positive_direction = True
    m.offset = offset
    return m


def build_bud3(name, side=1, cw="carbon", parent_coll=None, voxel=0.0001):
    """Glossy stem earbud: ovoid head + long slanted flattened stem, moulded as one shell."""
    M = materials(cw)
    c = coll(name, parent_coll)
    H0 = Vector((0, 2.0 * MM, 4.0 * MM))
    d0 = Vector((-0.85 * side, 0.55, 0.12)).normalized()
    head = uvsphere(name + "_carcasa", (8.8 * MM, 6.1 * MM, 6.5 * MM), c, loc=(0, 0, 0))
    ang = math.atan2(d0.y, d0.x)
    head.data.transform(Matrix.Translation(H0 + d0 * 1.2 * MM) @ Matrix.Rotation(ang, 4, 'Z'))
    lobe = uvsphere(name + "_tmpl", (5.2 * MM, 5.2 * MM, 5.4 * MM), c, loc=H0 + Vector((-2.6 * side * MM, 1.6 * MM, 0.4 * MM)))
    stem = rounded_box(name + "_tmps", (6.9 * MM, 5.4 * MM, 27 * MM), 2.6 * MM, 2.7 * MM, c, loc=(0, 0, -13.5 * MM))
    stem.matrix_world = Matrix.Translation((0.6 * side * MM, -2.4 * MM, 2.8 * MM)) @ Matrix.Rotation(math.radians(14 * side), 4, 'Y') @ Matrix.Rotation(math.radians(-7), 4, 'X')
    d = Vector((-0.85 * side, 0.55, 0.12)).normalized()
    rotq = Vector((0, 0, 1)).rotation_difference(d)
    base = H0 + d * 3.5 * MM
    collar = cylinder(name + "_tmpc", 3.3 * MM, 7.0 * MM, c, loc=(0, 0, 3.5 * MM), bevel=0.7 * MM)
    collar.matrix_world = Matrix.Translation(base) @ rotq.to_matrix().to_4x4()
    stem_mw = stem.matrix_world.copy()
    for o in (stem, collar, head, lobe):
        apply_mods(o)
    for o in (stem, collar):
        o.data.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4)
    for o in (stem, collar, lobe):
        b = head.modifiers.new("u_" + o.name, "BOOLEAN"); b.operation = 'UNION'; b.object = o; b.solver = 'EXACT'
    apply_mods(head)
    for o in (stem, collar, lobe):
        bpy.data.objects.remove(o, do_unlink=True)
    rm = head.modifiers.new("vox", "REMESH"); rm.mode = 'VOXEL'; rm.voxel_size = 0.00032; rm.adaptivity = 0.0
    apply_mods(head)
    sm = head.modifiers.new("lisa", "SMOOTH"); sm.factor = 1.0; sm.iterations = 45
    apply_mods(head)
    ssd = head.modifiers.new("ss", "SUBSURF"); ssd.levels = 2
    apply_mods(head)
    for p in head.data.polygons:
        p.use_smooth = True
    setm(head, M["gloss"])
    parts = [head]
    noz = cylinder(name + "_boquilla", 2.6 * MM, 2.6 * MM, c, loc=(0, 0, 8.6 * MM), bevel=0.3 * MM)
    setm(noz, M["gloss"])
    prof = [(2.6, 0), (4.2, 0.2), (5.4, 0.9), (5.75, 2.0), (5.5, 4.0), (5.0, 6.0), (4.45, 7.2), (3.6, 7.8), (2.65, 7.95), (2.35, 7.65), (2.35, 0.3), (2.6, 0)]
    tip = lathe(name + "_punta", [(r * MM, z * MM) for r, z in prof], c, loc=(0, 0, 8.4 * MM))
    s2 = tip.modifiers.new("ss", "SUBSURF"); s2.levels = 1; s2.render_levels = 2
    setm(tip, M["silicone"])
    grill = cylinder(name + "_malla", 2.25 * MM, 0.15 * MM, c, loc=(0, 0, 15.5 * MM), seg=48)
    setm(grill, M["mesh"])
    for o in (noz, tip, grill):
        o.matrix_world = Matrix.Translation(base) @ rotq.to_matrix().to_4x4() @ o.matrix_world
        parts.append(o)
    # logo on the upper front of the stem, aligned with it
    cr, va = isotype_strip(name + "_logo", 4.8 * MM, c)
    p_on = stem_mw @ Vector((0, 0, -6.0 * MM))
    for o, m in ((cr, M["print_claro"]), (va, M["red"])):
        o.matrix_world = Matrix.Translation((p_on.x, p_on.y - 3.5 * MM, p_on.z)) @ Matrix.Rotation(math.radians(14 * side), 4, 'Y')
        shrink_axis(o, head, 0.012 * MM, 'Y')
        setm(o, m); parts.append(o)
    # sensor on the inner face of the head, mic + contacts at the foot of the stem
    sd = Vector((-0.4 * side, 0.6, 0.6)).normalized()
    sp = H0 + Vector((sd.x * 7.4 * MM, sd.y * 6.8 * MM, sd.z * 7.6 * MM)) * 0.97
    sen = cylinder(name + "_sensor", 1.2 * MM, 0.3 * MM, c, seg=48, bevel=0.08 * MM)
    sen.matrix_world = Matrix.Translation(sp) @ Vector((0, 0, 1)).rotation_difference(sd).to_matrix().to_4x4()
    bpy.data.objects.remove(sen, do_unlink=True)
    foot = stem_mw @ Vector((0, 0, -27.0 * MM))
    mic = cylinder(name + "_mic", 0.4 * MM, 0.3 * MM, c, seg=32)
    mic.matrix_world = Matrix.Translation(foot) @ Matrix.Rotation(math.radians(14 * side), 4, 'Y')
    setm(mic, M["hole"]); parts.append(mic)
    root = bpy.data.objects.new(name, None)
    c.objects.link(root)
    for p in parts:
        p.parent = root
    return root


def build_case3(name="estuche", cw="carbon", parent_coll=None):
    """Pebble case: soft squircle plan, domed lid, flat foot, hairline seam, front indicator panel."""
    M = materials(cw)
    c = coll(name, parent_coll)
    W_, D_, H_ = 62 * MM, 50 * MM, 27 * MM
    zc = 18 * MM
    out = []
    for part in ("base", "tapa"):
        tmp = rounded_box("__tmp", (W_, D_, H_), 19 * MM, 10 * MM, c, segv=16, segh=12, loc=(0, 0, H_ / 2))
        bm = bmesh.new(); bm.from_mesh(tmp.data)
        bpy.data.objects.remove(tmp, do_unlink=True)
        bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if (e.verts[0].co.z > H_ - 0.5 * MM and e.verts[1].co.z > H_ - 0.5 * MM)], cuts=6, use_grid_fill=True)
        for v in bm.verts:
            if v.co.z > H_ * 0.45:
                k = max(0.0, 1 - (v.co.x / (W_ / 2)) ** 2 - (v.co.y / (D_ / 2)) ** 2)
                w = min(1.0, (v.co.z - H_ * 0.45) / (H_ * 0.55))
                v.co.z += 2.4 * MM * k * w
        z = zc - 0.16 * MM if part == "base" else zc + 0.16 * MM
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, 1),
                               clear_outer=(part == "base"), clear_inner=(part == "tapa"))
        edges = [e for e in bm.edges if e.is_boundary]
        for e in edges:
            e.smooth = False
        filled = bmesh.ops.holes_fill(bm, edges=edges, sides=0)
        for f in filled["faces"]:
            f.smooth = False
        o = weighted(obj_from_bm(name + "_" + part, bm, c))
        sub = o.modifiers.new("ss", "SUBSURF"); sub.levels = 1; sub.render_levels = 2
        o.modifiers.move(1, 0)
        setm(o, M["matte"]); o.data.materials.append(M["hole"])
        for p in o.data.polygons:
            if not p.use_smooth:
                p.material_index = 1
        out.append(o)
    base, lid = out
    parts = [base, lid]
    zl = 9.5 * MM
    pan = rounded_box(name + "_panel", (17.0 * MM, 6.4 * MM, 1.0 * MM), 3.1 * MM, 0.3 * MM, c, segv=14, segh=4)
    pan.matrix_world = Matrix.Translation((0, -D_ / 2 + 0.43 * MM, zl)) @ Matrix.Rotation(math.radians(90), 4, 'X')
    setm(pan, M["sensor"]); parts.append(pan)
    led = rounded_box(name + "_led", (9.0 * MM, 1.3 * MM, 1.0 * MM), 0.6 * MM, 0.2 * MM, c, segv=10, segh=3)
    led.matrix_world = Matrix.Translation((0, -D_ / 2 + 0.40 * MM, zl)) @ Matrix.Rotation(math.radians(90), 4, 'X')
    setm(led, M["led"]); parts.append(led)
    cr, va = isotype_mesh(name + "_logo", 16 * MM, c)
    for o, m in ((cr, M["print"]), (va, M["red"])):
        remesh_flat(o)
        o.matrix_world = Matrix.Translation((0, 2.0 * MM, H_ + 6 * MM)) @ Matrix.Rotation(math.radians(-90), 4, 'X')
        shrink_axis(o, lid, 0.012 * MM, 'Z')
        setm(o, m); parts.append(o)
    usb = rounded_box(name + "_usb", (9.0 * MM, 3.2 * MM, 1.2 * MM), 1.5 * MM, 0.2 * MM, c, segv=10, segh=3)
    usb.matrix_world = Matrix.Translation((0, D_ / 2 - 0.45 * MM, 8 * MM)) @ Matrix.Rotation(math.radians(90), 4, 'X')
    setm(usb, M["hole"]); parts.append(usb)
    root = bpy.data.objects.new(name, None)
    c.objects.link(root)
    for p in parts:
        p.parent = root
    return root, lid, led


def isotype_strip(name, width, c, n=64):
    """Isotype as clean quad strips (no ngon fill): crest = top half ring, trough = bottom half ring."""
    r, t = 50.0, 8.0
    total = 4 * r - t
    s = width / total
    out = []
    for nm, cx, top in ((name + "_cresta", r, True), (name + "_valle", r + 2 * r - t, False)):
        bm = bmesh.new()
        a0, a1 = (math.pi, 0.0) if top else (math.pi, 2 * math.pi)
        rows = []
        for k in range(n + 1):
            a = a0 + (a1 - a0) * k / n
            row = []
            for j in range(4):
                rr = r - t * j / 3
                x = (cx - total / 2 + rr * math.cos(a)) * s
                z = (rr * math.sin(a)) * s
                row.append(bm.verts.new((x, 0, z)))
            rows.append(row)
        for k in range(n):
            for j in range(3):
                f = bm.faces.new((rows[k][j], rows[k + 1][j], rows[k + 1][j + 1], rows[k][j + 1]))
        bm.normal_update()
        for f in bm.faces:
            if f.normal.y > 0:
                f.normal_flip()
        out.append(obj_from_bm(nm, bm, c, smooth=False))
    return out


def superellipse(th, n=4.0):
    cth, sth = math.cos(th), math.sin(th)
    return (math.copysign(abs(cth) ** (2 / n), cth), math.copysign(abs(sth) ** (2 / n), sth))


def pebble_bm(W_, D_, prof, n_plan=4.2, steps=160):
    """Loft a (radius fraction, z) profile along a superellipse plan -> smooth closed pebble."""
    bm = bmesh.new()
    ring_list = []
    for i in range(steps):
        th = 2 * math.pi * i / steps
        sx, sy = superellipse(th, n_plan)
        ring_list.append([bm.verts.new((W_ / 2 * sx * rf, D_ / 2 * sy * rf, z)) for rf, z in prof])
    m = len(prof)
    for i in range(steps):
        a, b = ring_list[i], ring_list[(i + 1) % steps]
        for j in range(m - 1):
            bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def build_case4(name="estuche", cw="carbon", parent_coll=None):
    M = materials(cw)
    c = coll(name, parent_coll)
    W_, D_, H_ = 62 * MM, 50 * MM, 28 * MM
    zc = 18.5 * MM
    prof = []
    # foot: flat disc -> rounded lower edge -> straight wall -> soft shoulder -> gentle dome
    for k in range(10):
        prof.append((0.86 * k / 9, 0.0))
    for k in range(1, 13):
        a = math.pi / 2 * k / 12
        prof.append((0.86 + 0.14 * math.sin(a), 6.5 * MM * (1 - math.cos(a))))
    for k in range(1, 6):
        prof.append((1.0, 6.5 * MM + (12.5 * MM) * k / 5))
    for k in range(1, 17):
        a = math.pi / 2 * k / 16
        prof.append((1.0 - 0.26 * (1 - math.cos(a)), 19.0 * MM + 6.0 * MM * math.sin(a)))
    for k in range(1, 14):
        f = k / 13
        prof.append((0.74 * (1 - f), 25.0 * MM + 3.0 * MM * (1 - (1 - f) ** 2)))
    out = []
    for part in ("base", "tapa"):
        bm = pebble_bm(W_, D_, prof, n_plan=3.3)
        z = zc - 0.16 * MM if part == "base" else zc + 0.16 * MM
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, 1),
                               clear_outer=(part == "base"), clear_inner=(part == "tapa"))
        edges = [e for e in bm.edges if e.is_boundary]
        for e in edges:
            e.smooth = False
        filled = bmesh.ops.holes_fill(bm, edges=edges, sides=0)
        for f in filled["faces"]:
            f.smooth = False
        o = weighted(obj_from_bm(name + "_" + part, bm, c))
        setm(o, M["matte"]); o.data.materials.append(M["hole"])
        for p in o.data.polygons:
            if not p.use_smooth:
                p.material_index = 1
        out.append(o)
    base, lid = out
    parts = [base, lid]
    zl = 11.0 * MM
    pan = rounded_box(name + "_panel", (17.0 * MM, 6.0 * MM, 1.6 * MM), 2.95 * MM, 0.3 * MM, c, segv=14, segh=4)
    pan.matrix_world = Matrix.Translation((0, -D_ / 2 + 0.72 * MM, zl)) @ Matrix.Rotation(math.radians(90), 4, 'X')
    setm(pan, M["sensor"]); parts.append(pan)
    led = rounded_box(name + "_led", (8.0 * MM, 1.2 * MM, 1.6 * MM), 0.55 * MM, 0.2 * MM, c, segv=10, segh=3)
    led.matrix_world = Matrix.Translation((0, -D_ / 2 + 0.68 * MM, zl)) @ Matrix.Rotation(math.radians(90), 4, 'X')
    setm(led, M["led"]); parts.append(led)
    cr, va = isotype_strip(name + "_logo", 15 * MM, c)
    for o, m in ((cr, M["print"]), (va, M["red"])):
        o.matrix_world = Matrix.Translation((0, 3.0 * MM, H_ + 4 * MM)) @ Matrix.Rotation(math.radians(-90), 4, 'X')
        shrink_axis(o, lid, 0.015 * MM, 'Z')
        setm(o, m); parts.append(o)
    usb = rounded_box(name + "_usb", (9.0 * MM, 3.2 * MM, 2.0 * MM), 1.5 * MM, 0.2 * MM, c, segv=10, segh=3)
    usb.matrix_world = Matrix.Translation((0, D_ / 2 - 0.8 * MM, 9 * MM)) @ Matrix.Rotation(math.radians(90), 4, 'X')
    setm(usb, M["hole"]); parts.append(usb)
    root = bpy.data.objects.new(name, None)
    c.objects.link(root)
    for p in parts:
        p.parent = root
    return root, lid, led
