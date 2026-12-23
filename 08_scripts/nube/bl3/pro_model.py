import bpy, bmesh, math
from mathutils import Vector, Matrix
exec(bpy.data.texts["rv_lib"].as_string())

S = MM


# ------------------------------------------------------------------ geometry helpers
def rrect(w, h, r, n=8):
    """Rounded rectangle outline (centred), counter-clockwise, as (u, v)."""
    pts = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def superell(a, b, n, count=64):
    out = []
    for k in range(count):
        th = 2 * math.pi * k / count
        c, s = math.cos(th), math.sin(th)
        out.append((a * math.copysign(abs(c) ** (2 / n), c), b * math.copysign(abs(s) ** (2 / n), s)))
    return out


def sweep(name, pts, ups, profile, c, scales=None, caps=True):
    """Sweep a closed 2D profile (u along 'up', v along tangent x up) along a polyline."""
    bm = bmesh.new()
    rings = []
    n = len(pts)
    for i in range(n):
        p = Vector(pts[i])
        T = (Vector(pts[min(n - 1, i + 1)]) - Vector(pts[max(0, i - 1)])).normalized()
        U = Vector(ups[i])
        N = (U - T * U.dot(T)).normalized()
        B = T.cross(N)
        s = scales[i] if scales else 1.0
        rings.append([bm.verts.new(p + N * (u * s) + B * (v * s)) for u, v in profile])
    m = len(profile)
    for i in range(n - 1):
        a, b = rings[i], rings[i + 1]
        for j in range(m):
            bm.faces.new((a[j], a[(j + 1) % m], b[(j + 1) % m], b[j]))
    if caps:
        for ring in (rings[0], rings[-1]):
            f = bm.faces.new(ring)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj_from_bm(name, bm, c)


def loft_closed(name, plan_n, ry, rz, prof, c, steps=128):
    """Revolve a CLOSED (rf, h) cross-section around a superellipse plan (semi-axes ry, rz) -> ring/torus-like body.
    Plan lies in local XY (x <- ry, y <- rz); h goes along local Z."""
    bm = bmesh.new()
    rings = []
    for i in range(steps):
        th = 2 * math.pi * i / steps
        cth, sth = math.cos(th), math.sin(th)
        sx = math.copysign(abs(cth) ** (2 / plan_n), cth); sy = math.copysign(abs(sth) ** (2 / plan_n), sth)
        rings.append([bm.verts.new((ry * sx * rf, rz * sy * rf, h)) for rf, h in prof])
    m = len(prof)
    for i in range(steps):
        a, b = rings[i], rings[(i + 1) % steps]
        for j in range(m):
            bm.faces.new((a[j], b[j], b[(j + 1) % m], a[(j + 1) % m]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj_from_bm(name, bm, c)


def loft_open(name, plan_n, ry, rz, prof, c, steps=128):
    """Open profile from the axis (rf=0) outwards and back to the axis -> closed solid (like pebble_bm)."""
    bm = bmesh.new()
    rings = []
    for i in range(steps):
        th = 2 * math.pi * i / steps
        cth, sth = math.cos(th), math.sin(th)
        sx = math.copysign(abs(cth) ** (2 / plan_n), cth); sy = math.copysign(abs(sth) ** (2 / plan_n), sth)
        rings.append([bm.verts.new((ry * sx * rf, rz * sy * rf, h)) for rf, h in prof])
    m = len(prof)
    for i in range(steps):
        a, b = rings[i], rings[(i + 1) % steps]
        for j in range(m - 1):
            bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-8)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj_from_bm(name, bm, c)


def catmull(points, samples):
    P = [Vector(p) for p in points]
    P = [P[0] + (P[0] - P[1])] + P + [P[-1] + (P[-1] - P[-2])]
    out = []
    segs = len(P) - 3
    for k in range(samples):
        t = k / (samples - 1) * segs
        i = min(segs - 1, int(t)); u = t - i
        p0, p1, p2, p3 = P[i], P[i + 1], P[i + 2], P[i + 3]
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3))
    return out


def subsurf(o, lv=2):
    m = o.modifiers.new("ss", "SUBSURF"); m.levels = 1; m.render_levels = lv
    return o


# ------------------------------------------------------------------ materials
def pmat(name):
    return node_mat(name)


def fabric_hex(name, color, scale=900.0, strength=0.55):
    m, nt, b = pmat(name)
    set_in(b, "Base Color", (*color, 1)); set_in(b, "Roughness", 0.86); set_in(b, "Sheen Weight", 0.6); set_in(b, "Sheen Roughness", 0.4)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.feature = 'DISTANCE_TO_EDGE'; vor.inputs["Scale"].default_value = scale
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[1].position = 0.12
    nt.links.new(vor.outputs["Distance"], ramp.inputs["Fac"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = strength; bump.inputs["Distance"].default_value = 0.0004
    nt.links.new(ramp.outputs["Color"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = 'RGBA'
    mix.inputs["A"].default_value = (*[c * 0.45 for c in color], 1); mix.inputs["B"].default_value = (*color, 1)
    nt.links.new(ramp.outputs["Color"], mix.inputs["Factor"]); nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
    return m


def fabric_weave(name, color, scale=1600.0, strength=0.5):
    m, nt, b = pmat(name)
    set_in(b, "Roughness", 0.8); set_in(b, "Sheen Weight", 0.7); set_in(b, "Sheen Roughness", 0.35)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    w1 = nt.nodes.new("ShaderNodeTexWave"); w1.wave_type = 'BANDS'; w1.bands_direction = 'X'; w1.inputs["Scale"].default_value = scale
    w2 = nt.nodes.new("ShaderNodeTexWave"); w2.wave_type = 'BANDS'; w2.bands_direction = 'Z'; w2.inputs["Scale"].default_value = scale
    for w in (w1, w2):
        w.inputs["Distortion"].default_value = 0.0
        nt.links.new(tc.outputs["Object"], w.inputs["Vector"])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'
    nt.links.new(w1.outputs["Fac"], mul.inputs[0]); nt.links.new(w2.outputs["Fac"], mul.inputs[1])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = strength; bump.inputs["Distance"].default_value = 0.0003
    nt.links.new(mul.outputs[0], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = 'RGBA'
    mix.inputs["A"].default_value = (*[c * 0.35 for c in color], 1); mix.inputs["B"].default_value = (*color, 1)
    nt.links.new(mul.outputs[0], mix.inputs["Factor"]); nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
    return m


def leather(name, color):
    m, nt, b = pmat(name)
    set_in(b, "Base Color", (*color, 1)); set_in(b, "Roughness", 0.42); set_in(b, "Specular IOR Level", 0.5)
    set_in(b, "Coat Weight", 0.25); set_in(b, "Coat Roughness", 0.3)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 2600
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.22; bump.inputs["Distance"].default_value = 0.00015
    nt.links.new(vor.outputs["Distance"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 40
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = 0.36; mr.inputs["To Max"].default_value = 0.5
    nt.links.new(nz.outputs["Fac"], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], b.inputs["Roughness"])
    return m


def plastic(name, color, rough, coat=0.0):
    m, nt, b = pmat(name)
    set_in(b, "Base Color", (*color, 1)); set_in(b, "Roughness", rough)
    if coat:
        set_in(b, "Coat Weight", coat); set_in(b, "Coat Roughness", 0.05)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 25
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = rough * 0.92; mr.inputs["To Max"].default_value = rough * 1.08
    nt.links.new(nz.outputs["Fac"], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], b.inputs["Roughness"])
    return m


def metal(name, color, rough):
    m, nt, b = pmat(name)
    set_in(b, "Base Color", (*color, 1)); set_in(b, "Metallic", 1.0); set_in(b, "Roughness", rough)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 60; nz.inputs["Detail"].default_value = 2
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = rough * 0.85; mr.inputs["To Max"].default_value = rough * 1.15
    nt.links.new(nz.outputs["Fac"], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], b.inputs["Roughness"])
    return m


def foam(name):
    m, nt, b = pmat(name)
    set_in(b, "Base Color", (0.012, 0.012, 0.013, 1)); set_in(b, "Roughness", 1.0); set_in(b, "Sheen Weight", 1.0); set_in(b, "Sheen Roughness", 0.6)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 1500
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 1.0; bump.inputs["Distance"].default_value = 0.0006
    nt.links.new(vor.outputs["Distance"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def pro_materials():
    M = {}
    M["leather"] = leather("pro_cuero", srgb("#141414"))
    M["redmesh"] = fabric_weave("pro_malla_roja", srgb("#8E1F19"))
    M["pad"] = fabric_hex("pro_almohadilla", srgb("#1A1A1B"))
    M["padin"] = fabric_hex("pro_tela_interior", srgb("#0E0E0F"), scale=2200, strength=0.35)
    M["shell"] = plastic("pro_carcasa", srgb("#1B1B1C"), 0.42)
    M["plate"] = plastic("pro_placa", srgb("#101011"), 0.28, coat=0.6)
    M["block"] = plastic("pro_bloque", srgb("#18181A"), 0.36)
    M["yoke"] = metal("pro_horquilla", srgb("#2A2B2D"), 0.32)
    M["screw"] = metal("pro_tornillo", srgb("#3A3A3C"), 0.25)
    M["rubber"] = plastic("pro_goma", srgb("#151516"), 0.62)
    M["gloss"] = plastic("pro_brillo", srgb("#0B0B0C"), 0.06, coat=1.0)
    M["foam"] = foam("pro_espuma")
    M["usb"] = metal("pro_usb", srgb("#B8B8BA"), 0.18)
    M["hole"] = plastic("pro_hueco", (0.002, 0.002, 0.002), 0.7)
    M["tongue"] = plastic("pro_lengueta", srgb("#1F3E8A"), 0.4)
    return M


def glowing_logo(base, new_name, empty, width, crest_rgb, trough_rgb, strength=8.0):
    """Base material + isotype projected from `empty` (plane = its XZ, outward = -Y), emissive."""
    img = bpy.data.images["onda_isotipo_mask"]
    old = bpy.data.materials.get(new_name)
    if old:
        bpy.data.materials.remove(old)
    m = base.copy(); m.name = new_name
    nt = m.node_tree; N = nt.nodes; Lk = nt.links
    out = next(n for n in N if n.type == 'OUTPUT_MATERIAL')
    b0 = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    tc = N.new("ShaderNodeTexCoord"); tc.object = empty
    sep = N.new("ShaderNodeSeparateXYZ"); Lk.new(tc.outputs["Object"], sep.inputs[0])
    wimg, himg = width * 200 / 192, width * 104 / 192

    def lin(inp, k, off):
        a = N.new("ShaderNodeMath"); a.operation = 'MULTIPLY_ADD'
        Lk.new(inp, a.inputs[0]); a.inputs[1].default_value = k; a.inputs[2].default_value = off
        return a.outputs[0]
    comb = N.new("ShaderNodeCombineXYZ")
    Lk.new(lin(sep.outputs["X"], 1 / wimg, 0.5), comb.inputs[0]); Lk.new(lin(sep.outputs["Z"], 1 / himg, 0.5), comb.inputs[1])
    tex = N.new("ShaderNodeTexImage"); tex.image = img; tex.extension = 'CLIP'; tex.interpolation = 'Cubic'
    Lk.new(comb.outputs[0], tex.inputs[0])
    spc = N.new("ShaderNodeSeparateColor"); Lk.new(tex.outputs["Color"], spc.inputs[0])
    lo = N.new("ShaderNodeMath"); lo.operation = 'GREATER_THAN'; Lk.new(sep.outputs["Y"], lo.inputs[0]); lo.inputs[1].default_value = -0.003
    hi = N.new("ShaderNodeMath"); hi.operation = 'LESS_THAN'; Lk.new(sep.outputs["Y"], hi.inputs[0]); hi.inputs[1].default_value = 0.003
    slab = N.new("ShaderNodeMath"); slab.operation = 'MULTIPLY'; Lk.new(lo.outputs[0], slab.inputs[0]); Lk.new(hi.outputs[0], slab.inputs[1])
    cm = N.new("ShaderNodeMath"); cm.operation = 'MULTIPLY'; Lk.new(spc.outputs[0], cm.inputs[0]); Lk.new(slab.outputs[0], cm.inputs[1])
    tm = N.new("ShaderNodeMath"); tm.operation = 'MULTIPLY'; Lk.new(spc.outputs[1], tm.inputs[0]); Lk.new(slab.outputs[0], tm.inputs[1])
    e1 = N.new("ShaderNodeEmission"); e1.inputs["Color"].default_value = (*crest_rgb, 1); e1.inputs["Strength"].default_value = strength * 0.55
    e2 = N.new("ShaderNodeEmission"); e2.inputs["Color"].default_value = (*trough_rgb, 1); e2.inputs["Strength"].default_value = strength
    m1 = N.new("ShaderNodeMixShader"); Lk.new(cm.outputs[0], m1.inputs[0]); Lk.new(b0.outputs[0], m1.inputs[1]); Lk.new(e1.outputs[0], m1.inputs[2])
    m2 = N.new("ShaderNodeMixShader"); Lk.new(tm.outputs[0], m2.inputs[0]); Lk.new(m1.outputs[0], m2.inputs[1]); Lk.new(e2.outputs[0], m2.inputs[2])
    Lk.new(m2.outputs[0], out.inputs["Surface"])
    m["logo_strength"] = strength
    return m


# ------------------------------------------------------------------ the headset
RX, RZ = 118 * S, 96 * S        # headband outer centreline (ellipse)
CUP_X = 94 * S                  # cup base (pad side) distance from centre
CUP_Z = -92 * S                 # cup centre height
CUP_RY, CUP_RZ = 37 * S, 47 * S  # cup semi-axes (front-back, up-down)
CUP_D = 30 * S


def ellipse_pts(rx, rz, a0, a1, n, x_extra=0.0):
    pts, ups = [], []
    for k in range(n):
        th = math.radians(a0 + (a1 - a0) * k / (n - 1))
        p = (rx * math.sin(th), 0, rz * math.cos(th))
        nrm = Vector((math.sin(th) / rx, 0, math.cos(th) / rz)).normalized()
        pts.append(p); ups.append(nrm)
    return pts, ups


def build_headband(c, M):
    parts = []
    pts, ups = ellipse_pts(RX, RZ, -90, 90, 121)
    # straight legs down into the slider blocks
    legL = [(-RX, 0, -k * S) for k in (4, 8, 12)][::-1]
    legR = [(RX, 0, -k * S) for k in (4, 8, 12)]
    pts = legL + pts + legR
    ups = [(-1, 0, 0)] * 3 + ups + [(1, 0, 0)] * 3
    band = sweep("pro_vincha", pts, ups, rrect(9 * S, 38 * S, 3.6 * S, 6), c)
    subsurf(band); setm(band, M["leather"]); parts.append(band)
    # stitched rim: a fine glossy piping along both edges
    for side in (-1, 1):
        pp, uu = ellipse_pts(RX - 0.2 * S, RZ - 0.2 * S, -88, 88, 121)
        prof = [(1.0 * S * math.cos(2 * math.pi * k / 10), 1.0 * S * math.sin(2 * math.pi * k / 10)) for k in range(10)]
        pip = sweep("pro_ribete_%d" % side, [(p[0], side * 19.2 * S, p[2]) for p in pp], uu, prof, c)
        setm(pip, M["gloss"]); parts.append(pip)
    # red mesh cushion, inside, tapered ends
    pts2, ups2 = ellipse_pts(RX - 13 * S, RZ - 13 * S, -66, 66, 101)
    sc = [0.25 + 0.75 * math.sin(math.pi * k / 100) ** 0.45 for k in range(101)]
    prof = superell(6.5 * S, 15.5 * S, 2.6, 40)
    cush = sweep("pro_almohadilla_vincha", pts2, ups2, prof, c, scales=sc)
    subsurf(cush); setm(cush, M["redmesh"]); parts.append(cush)
    return parts


def build_side(c, M, side):
    """One side: slider block, yoke, cup with plate and glowing logo, pad, inner cloth."""
    parts = []
    sx = side
    # slider block
    blk = rounded_box("pro_bloque_%d" % side, (17 * S, 42 * S, 30 * S), 3.0 * S, 2.6 * S, c, segv=8, segh=6, loc=(sx * RX, 0, -20 * S))
    setm(blk, M["block"]); parts.append(blk)
    for k in (-1, 1):
        sc_ = cylinder("pro_tornillo_%d_%d" % (side, k), 1.7 * S, 1.0 * S, c, seg=32, bevel=0.3 * S)
        sc_.matrix_world = Matrix.Translation((sx * (RX + 8.6 * S), k * 11 * S, -12 * S)) @ Matrix.Rotation(math.radians(90 * sx), 4, 'Y')
        setm(sc_, M["screw"]); parts.append(sc_)
        hx = cylinder("pro_hex_%d_%d" % (side, k), 0.75 * S, 0.6 * S, c, seg=6)
        hx.matrix_world = Matrix.Translation((sx * (RX + 9.15 * S), k * 11 * S, -12 * S)) @ Matrix.Rotation(math.radians(90 * sx), 4, 'Y')
        setm(hx, M["hole"]); parts.append(hx)
    # yoke: two arms around the cup, from the block to the pivots
    YX = sx * (CUP_X + 21 * S)
    ry, rz = CUP_RY + 6.5 * S, (-35 * S - CUP_Z)
    for arm in (-1, 1):
        pts, ups = [], []
        for k in range(48):
            a = math.radians(90 + arm * (100 * k / 47))
            pts.append((YX, ry * math.cos(a), CUP_Z + rz * math.sin(a)))
            ups.append((0, math.cos(a), math.sin(a)))
        ym = sweep("pro_horquilla_%d_%d" % (side, arm), pts, ups, rrect(5.5 * S, 7.5 * S, 2.0 * S, 5), c)
        subsurf(ym); setm(ym, M["yoke"]); parts.append(ym)
        piv = cylinder("pro_pivote_%d_%d" % (side, arm), 3.4 * S, 6 * S, c, seg=32, bevel=0.5 * S)
        piv.matrix_world = Matrix.Translation((YX, arm * (CUP_RY + 3.2 * S), CUP_Z + rz * math.sin(math.radians(90 + 100 * arm)) * 0 + CUP_Z - CUP_Z)) @ Matrix.Rotation(math.radians(90), 4, 'X')
        piv.location = (YX, arm * (CUP_RY + 3.3 * S), CUP_Z)
        setm(piv, M["block"]); parts.append(piv)
    # vertical stem of the yoke into the block
    stem = rounded_box("pro_vastago_%d" % side, (5.5 * S, 9 * S, 10 * S), 2.0 * S, 1.0 * S, c, segv=6, segh=3, loc=(YX, 0, -37 * S))
    setm(stem, M["yoke"]); parts.append(stem)
    # cup shell: closed loft, base at CUP_X, dome outwards
    prof = [(0.0, 0.0), (0.6, 0.0), (0.94, 0.0)]
    for k in range(1, 7):
        a = math.pi / 2 * k / 6
        prof.append((0.94 + 0.06 * math.sin(a), 3.5 * S * (1 - math.cos(a))))
    prof.append((1.0, 17 * S))
    for k in range(1, 13):
        a = math.pi / 2 * k / 12
        prof.append((1.0 - 0.16 * (1 - math.cos(a)), 17 * S + 10 * S * math.sin(a)))
    for k in range(1, 9):
        f = k / 8
        prof.append((0.84 * (1 - f), 27 * S + 3 * S * (1 - (1 - f) ** 2)))
    cup = loft_open("pro_copa_%d" % side, 3.2, CUP_RY, CUP_RZ, prof, c)
    # orient: local Z -> world +-X, local X -> world Y, local Y -> world Z
    R_ = Matrix(((0, 0, sx, 0), (sx, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    cup.data.transform(Matrix.Translation((sx * CUP_X, 0, CUP_Z)) @ R_)
    setm(cup, M["shell"]); parts.append(cup)
    # outer plate (slightly proud, satin-gloss) carrying the logo
    pprof = [(0.0, 0.0), (0.98, 0.0), (1.0, 0.6 * S), (0.995, 1.6 * S), (0.95, 2.4 * S), (0.82, 2.85 * S), (0.4, 3.0 * S), (0.0, 3.05 * S)]
    plate = loft_open("pro_placa_%d" % side, 3.0, CUP_RY * 0.70, CUP_RZ * 0.70, pprof, c)
    plate.data.transform(Matrix.Translation((sx * (CUP_X + 27.4 * S), 0, CUP_Z)) @ R_)
    setm(plate, M["plate"]); parts.append(plate)
    # mounting ring between cup and pad (glossy, thin)
    ring = loft_closed("pro_aro_%d" % side, 3.2, CUP_RY, CUP_RZ, [(0.95, -1.2 * S), (1.005, -1.2 * S), (1.005, 0.4 * S), (0.95, 0.4 * S)], c)
    ring.data.transform(Matrix.Translation((sx * CUP_X, 0, CUP_Z)) @ R_)
    setm(ring, M["gloss"]); parts.append(ring)
    # ear pad: closed cross-section, inwards (towards the head)
    padp = []
    r0, r1, T = 0.50, 1.05, 23 * S
    for k in range(13):   # outer wall, rounded
        a = math.pi / 2 * k / 12
        padp.append((r1 - 0.10 * (1 - math.cos(a)), -1.5 * S - (T - 8 * S) * 0 - 7 * S * math.sin(a) - 0.0))
    padp = []
    # rounded rectangle in (rf, h) with soft corners, h negative = towards head
    corner = 0.11
    hc = 8 * S
    for cx, cy, a0 in ((r1 - corner, -hc, 0), (r1 - corner, -T + hc, -90), (r0 + corner, -T + hc, 180 + 90), (r0 + corner, -hc, 90)):
        pass
    def arc(cx, ch, ar, ah, a0, a1, n=8):
        return [(cx + ar * math.cos(math.radians(a0 + (a1 - a0) * k / n)), ch + ah * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
    padp += arc(r1 - corner, -hc, corner, hc, 90, 0)          # outer top
    padp += arc(r1 - corner, -T + hc, corner, hc, 0, -90)      # outer bottom (head side)
    padp += arc(r0 + corner, -T + hc, corner, hc, -90, -180)   # inner bottom
    padp += arc(r0 + corner, -hc, corner, hc, 180, 90)          # inner top
    pad = loft_closed("pro_almohadilla_%d" % side, 3.0, CUP_RY, CUP_RZ, padp, c)
    pad.data.transform(Matrix.Translation((sx * (CUP_X - 1.0 * S), 0, CUP_Z)) @ R_)
    subsurf(pad); setm(pad, M["pad"]); parts.append(pad)
    # inner cloth over the driver
    cloth = loft_open("pro_tela_%d" % side, 3.0, CUP_RY * 0.62, CUP_RZ * 0.62, [(0.0, -3 * S), (1.0, -3 * S), (1.0, -1.5 * S), (0.0, -1.5 * S)], c)
    cloth.data.transform(Matrix.Translation((sx * CUP_X, 0, CUP_Z)) @ R_)
    setm(cloth, M["padin"]); parts.append(cloth)
    # volume wheel + button on the back edge of the cup (right side only), charging port bottom
    if side > 0:
        wh = cylinder("pro_rueda", 4.2 * S, 3.0 * S, c, seg=48, bevel=0.4 * S)
        wh.matrix_world = Matrix.Translation((CUP_X + 14 * S, CUP_RY - 0.6 * S, CUP_Z - 12 * S)) @ Matrix.Rotation(math.radians(90), 4, 'Y')
        setm(wh, M["rubber"]); parts.append(wh)
        bt = rounded_box("pro_boton", (6 * S, 2.0 * S, 8 * S), 2.5 * S, 0.5 * S, c, segv=6, segh=3, loc=(CUP_X + 14 * S, CUP_RY + 0.3 * S, CUP_Z + 6 * S))
        setm(bt, M["gloss"]); parts.append(bt)
    return parts, YX


def build_mic(c, M):
    global torus
    parts = []
    base = Vector((-(CUP_X + 12 * S), -CUP_RY * 0.78, CUP_Z - CUP_RZ * 0.62))
    pts = catmull([base, base + Vector((6 * S, -14 * S, -10 * S)), (-82 * S, -66 * S, -152 * S), (-52 * S, -86 * S, -166 * S), (-26 * S, -94 * S, -164 * S)], 90)
    ups = [(0, 0, 1)] * len(pts)
    col = cylinder("pro_mic_conector", 4.6 * S, 11 * S, c, seg=48, bevel=0.8 * S)
    d0 = (Vector(pts[3]) - Vector(pts[0])).normalized()
    col.matrix_world = Matrix.Translation(Vector(pts[0]) + d0 * 2 * S) @ Vector((0, 0, 1)).rotation_difference(d0).to_matrix().to_4x4()
    setm(col, M["rubber"]); parts.append(col)
    ring = cylinder("pro_mic_anillo", 4.8 * S, 1.2 * S, c, seg=48, bevel=0.3 * S)
    ring.matrix_world = Matrix.Translation(Vector(pts[0]) + d0 * 7.5 * S) @ Vector((0, 0, 1)).rotation_difference(d0).to_matrix().to_4x4()
    setm(ring, M["gloss"]); parts.append(ring)
    prof = [(2.5 * S * math.cos(2 * math.pi * k / 20), 2.5 * S * math.sin(2 * math.pi * k / 20)) for k in range(20)]
    boom = sweep("pro_mic_brazo", pts[2:], ups[2:], prof, c)
    setm(boom, M["rubber"]); parts.append(boom)
    # gooseneck ribs on the flexible part
    for k in range(20, 70, 2):
        p = Vector(pts[k]); d = (Vector(pts[k + 1]) - Vector(pts[k - 1])).normalized()
        rb = torus("pro_mic_costilla_%d" % k, 2.45 * S, 0.32 * S, c) if "torus" in globals() else None
        if rb:
            rb.matrix_world = Matrix.Translation(p) @ Vector((0, 0, 1)).rotation_difference(d).to_matrix().to_4x4()
            setm(rb, M["rubber"]); parts.append(rb)
    # foam windscreen
    end = Vector(pts[-1]); dend = (Vector(pts[-1]) - Vector(pts[-3])).normalized()
    fo = uvsphere("pro_mic_espuma", (11.5 * S, 10.5 * S, 15.5 * S), c, loc=(0, 0, 0), seg=64, rings=48)
    fo.data.transform(Matrix.Translation(end + dend * 12 * S) @ Vector((0, 0, 1)).rotation_difference(dend).to_matrix().to_4x4())
    tex = bpy.data.textures.get("pro_ruido_espuma") or bpy.data.textures.new("pro_ruido_espuma", 'CLOUDS')
    tex.noise_scale = 0.0012
    dm = fo.modifiers.new("desplaza", "DISPLACE"); dm.texture = tex; dm.strength = 0.0007; dm.mid_level = 0.5
    sub = fo.modifiers.new("ss", "SUBSURF"); sub.levels = 1; sub.render_levels = 2
    fo.modifiers.move(1, 0)
    setm(fo, M["foam"]); parts.append(fo)
    return parts


def torus(name, R, r, c, seg=48, rseg=12):
    bm = bmesh.new()
    rings = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        ring = []
        for j in range(rseg):
            b = 2 * math.pi * j / rseg
            ring.append(bm.verts.new(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b))))
        rings.append(ring)
    for i in range(seg):
        A, B = rings[i], rings[(i + 1) % seg]
        for j in range(rseg):
            bm.faces.new((A[j], B[j], B[(j + 1) % rseg], A[(j + 1) % rseg]))
    return obj_from_bm(name, bm, c)


def build_dongle(c, M):
    parts = []
    body = rounded_box("pro_dongle", (19 * S, 8.5 * S, 46 * S), 3.8 * S, 1.6 * S, c, segv=8, segh=5, loc=(0, 0, 23 * S))
    setm(body, M["block"]); parts.append(body)
    band = rounded_box("pro_dongle_franja", (19.3 * S, 8.8 * S, 2.0 * S), 3.9 * S, 0.3 * S, c, segv=8, segh=2, loc=(0, 0, 41 * S))
    setm(band, M["gloss"]); parts.append(band)
    shell = rounded_box("pro_usb_carcasa", (12 * S, 4.5 * S, 12 * S), 0.4 * S, 0.2 * S, c, segv=3, segh=2, loc=(0, 0, 52 * S))
    setm(shell, M["usb"]); parts.append(shell)
    mouth = rounded_box("pro_usb_boca", (11 * S, 3.6 * S, 1.0 * S), 0.2 * S, 0.1 * S, c, segv=2, segh=1, loc=(0, 0, 57.6 * S))
    setm(mouth, M["hole"]); parts.append(mouth)
    tg = rounded_box("pro_usb_lengua", (10.6 * S, 1.6 * S, 9 * S), 0.2 * S, 0.1 * S, c, segv=2, segh=1, loc=(0, 0.7 * S, 53.4 * S))
    setm(tg, M["tongue"]); parts.append(tg)
    for k in (-1, 1):
        win = rounded_box("pro_usb_ventana_%d" % k, (2.6 * S, 0.3 * S, 2.6 * S), 0.3 * S, 0.05 * S, c, segv=2, segh=1, loc=(k * 3 * S, -2.3 * S, 54.5 * S))
        setm(win, M["hole"]); parts.append(win)
    return parts
