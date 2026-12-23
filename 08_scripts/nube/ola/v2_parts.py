NP = 240
P, N, ARC, PTOT = profile(240)


# =====================================================================  v2: barrel body, knit fabric, sculpted ends
def bs(x):
    """barrel scale of the body cross-section along x"""
    x = max(-XB, min(XB, x))
    return 1.0 - 0.075 * (x / XB) ** 2


def bodypt(x, j, d):
    s = bs(x)
    py, pz = P[j]; ny, nz = N[j]
    return v3(x, s * py + d * ny, s * pz + d * nz)


# ---------- materials ----------
def knit_mat(name, base, top, gap, pitch=0.00105, bump=0.9):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    L = nt.links.new
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    p = nt.nodes.new("ShaderNodeBsdfPrincipled")
    L(p.outputs[0], out.inputs[0])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.0 / pitch, 1.0 / (pitch * 0.86), 1)
    L(tc.outputs["UV"], mp.inputs["Vector"])
    sp = nt.nodes.new("ShaderNodeSeparateXYZ"); L(mp.outputs[0], sp.inputs[0])

    def M(op, a, b=None):
        n = nt.nodes.new("ShaderNodeMath"); n.operation = op
        for i, x in enumerate((a, b)):
            if x is None:
                continue
            if isinstance(x, (int, float)):
                n.inputs[i].default_value = x
            else:
                L(x, n.inputs[i])
        return n.outputs[0]
    X, Y = sp.outputs[0], sp.outputs[1]
    row = M("FLOOR", Y)
    Xo = M("ADD", X, M("MULTIPLY", M("MODULO", row, 2.0), 0.5))       # staggered rows
    fx = M("SUBTRACT", M("FRACT", Xo), 0.5)
    fy = M("SUBTRACT", M("FRACT", Y), 0.5)
    d = M("SQRT", M("ADD", M("MULTIPLY", fx, fx), M("MULTIPLY", M("MULTIPLY", fy, fy), 1.35)))
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"
    mr.inputs["From Min"].default_value = 0.14; mr.inputs["From Max"].default_value = 0.5
    mr.inputs["To Min"].default_value = 1.0; mr.inputs["To Max"].default_value = 0.0
    L(d, mr.inputs["Value"])
    nub = mr.outputs[0]
    # yarn striations inside each nub (two plies twisted)
    stri = M("MULTIPLY", M("ABSOLUTE", M("SINE", M("MULTIPLY", M("ADD", Xo, M("MULTIPLY", Y, 0.6)), math.pi * 4))), 0.18)
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.8; nz.inputs["Detail"].default_value = 4
    L(mp.outputs[0], nz.inputs["Vector"])
    fuzz = nt.nodes.new("ShaderNodeTexNoise"); fuzz.inputs["Scale"].default_value = 18.0; fuzz.inputs["Detail"].default_value = 2
    L(mp.outputs[0], fuzz.inputs["Vector"])
    h = M("ADD", M("ADD", nub, M("MULTIPLY", stri, nub)), M("MULTIPLY", fuzz.outputs["Fac"], 0.12))
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.00045
    L(h, bp.inputs["Height"]); L(bp.outputs[0], p.inputs["Normal"])
    # colour: dark gaps, lighter nub tops, slight large-scale variation
    cr = nt.nodes.new("ShaderNodeMix"); cr.data_type = "RGBA"
    cr.inputs[6].default_value = srgb(gap); cr.inputs[7].default_value = srgb(top)
    L(M("POWER", nub, 0.7), cr.inputs[0])
    cv = nt.nodes.new("ShaderNodeMix"); cv.data_type = "RGBA"; cv.blend_type = "MULTIPLY"
    L(cr.outputs[2], cv.inputs[6]); cv.inputs[7].default_value = (1.0, 1.0, 1.0, 1)
    L(M("MULTIPLY", nz.outputs["Fac"], 0.25), cv.inputs[0])
    L(cv.outputs[2], p.inputs["Base Color"])
    rr = nt.nodes.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = 0.92; rr.inputs["To Max"].default_value = 0.68
    L(nub, rr.inputs["Value"]); L(rr.outputs[0], p.inputs["Roughness"])
    p.inputs["Sheen Weight"].default_value = 0.45
    p.inputs["Sheen Roughness"].default_value = 0.4
    p.inputs["Sheen Tint"].default_value = srgb("#77736B")
    p.inputs["Specular IOR Level"].default_value = 0.35
    return m


def rib_mat(name, base):
    """passive radiator diaphragm: moulded chevron ribs"""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    L = nt.links.new
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    p = nt.nodes.new("ShaderNodeBsdfPrincipled"); L(p.outputs[0], out.inputs[0])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sp = nt.nodes.new("ShaderNodeSeparateXYZ"); L(tc.outputs["UV"], sp.inputs[0])

    def M(op, a, b=None):
        n = nt.nodes.new("ShaderNodeMath"); n.operation = op
        for i, x in enumerate((a, b)):
            if x is None:
                continue
            if isinstance(x, (int, float)):
                n.inputs[i].default_value = x
            else:
                L(x, n.inputs[i])
        return n.outputs[0]
    U, V = sp.outputs[0], sp.outputs[1]          # metres on the radiator plane
    t = M("DIVIDE", M("ADD", M("MULTIPLY", M("ABSOLUTE", U), 0.85), V), 0.0021)
    tri = M("ABSOLUTE", M("SUBTRACT", M("FRACT", t), 0.5))
    rib = nt.nodes.new("ShaderNodeMapRange"); rib.interpolation_type = "SMOOTHSTEP"
    rib.inputs["From Min"].default_value = 0.08; rib.inputs["From Max"].default_value = 0.26
    L(tri, rib.inputs["Value"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 1.0; bp.inputs["Distance"].default_value = 0.0005
    L(rib.outputs[0], bp.inputs["Height"]); L(bp.outputs[0], p.inputs["Normal"])
    p.inputs["Base Color"].default_value = srgb(base)
    p.inputs["Roughness"].default_value = 0.5
    p.inputs["Specular IOR Level"].default_value = 0.45
    return m


def materials2():
    M = {}
    M["fabric"] = knit_mat("ola2_tela", "#141312", "#2B2926", "#050504")
    M["strap"] = knit_mat("ola2_cinta", "#151412", "#2E2C29", "#060505", pitch=0.0009, bump=0.8)
    M["rubber"] = rubber("ola2_goma", "#222120", 0.5, 2200, 0.05)
    M["rubber_dark"] = rubber("ola2_goma_osc", "#121110", 0.55, 2200, 0.05)
    M["surround"] = rubber("ola2_suspension", "#0E0E0D", 0.38, 2600, 0.03)
    M["dia"] = rib_mat("ola2_diafragma", "#1B1A19")
    M["graphite"] = mat("ola2_grafito", "#2A2927", rough=0.3, coat=0.25)
    M["red"] = mat("ola2_rojo", "#B3322A", rough=0.32, coat=0.2)
    M["print"] = mat("ola2_impresion", "#E9E5DD", rough=0.45)
    M["mold"] = rubber("ola2_relieve", "#3A3835", 0.55, 2600, 0.03)
    M["pill"] = mat("ola2_pastilla", "#6E6A64", rough=0.22, coat=0.5)
    M["port"] = mat("ola_puerto", "#050505", rough=0.6)
    M["metal"] = mat("ola_metal", "#B9B6B0", rough=0.22, metal=1.0)
    M["led_w"] = emissive("ola_led_blanco", "#FFF2E4", 6.0)
    return M


# ---------- body ----------
def build_body2(c, M):
    rings = [(-91 - 4 * math.sin(a), -4 * (1 - math.cos(a))) for a in [math.pi / 2 * k / 8 for k in range(8, 0, -1)]]
    xx = -91.0
    while xx < 91.0 - 1e-6:
        rings.append((xx, 0.0)); xx += 1.2
    rings.append((91.0, 0.0))
    rings += [(91 + 4 * math.sin(a), -4 * (1 - math.cos(a))) for a in [math.pi / 2 * k / 8 for k in range(1, 9)]]
    verts, uvs = [], []
    nc = NP + 1
    for (x, d) in rings:
        s = bs(x)
        for i in range(nc):
            j = i % NP
            verts.append(bodypt(x, j, d))
            uvs.append((x * S, (ARC[j] if i < NP else PTOT) * s * S))
    faces = grid_faces(len(rings), nc, closed=False)
    return mesh_obj("ola_cuerpo_tela", verts, faces, c, M["fabric"], uvs)


# ---------- sculpted end: bumper, recess, radiator ----------
RA, RB, RZ, RN = 19.0, 21.5, 2.5, 2.6       # radiator superellipse half-width, half-height, centre z, exponent
SB = bs(XB)


def sellipse(a, b, ph, n=RN):
    c, s = math.cos(ph), math.sin(ph)
    return (a * math.copysign(abs(c) ** (2 / n), c), b * math.copysign(abs(s) ** (2 / n), s))


def lobe(j):
    ny, nz = N[j]
    th = math.atan2(nz, ny)
    return ((1 + math.cos(4 * th - math.pi)) / 2) ** 4


def end_meridian(L):
    dr = 3.0 + 2.4 * L
    xe = 113.5 + 2.2 * L
    m = [(89.5, -1.6), (90.4, 0.2), (91.6, 1.5)]
    for k in range(1, 9):                       # swell up to the rim
        t = k / 8
        m.append((91.6 + (xe - 7.0 - 91.6) * t, 1.5 + (dr - 1.5) * math.sin(t * math.pi / 2)))
    for k in range(1, 11):                      # rounded outer corner r=7
        a = math.pi / 2 * k / 10
        m.append((xe - 7.0 + 7.0 * math.sin(a), dr - 7.0 + 7.0 * math.cos(a)))
    m.append((xe, -5.0)); m.append((xe - 0.15, -6.5))
    for k in range(1, 7):                       # inner lip r=2.5
        a = math.pi / 2 * k / 6
        m.append((xe - 0.15 - 2.5 * (1 - math.cos(a)), -6.5 - 2.5 * math.sin(a)))
    for k in range(1, 7):                       # recess wall, sloping deeper
        t = k / 6
        m.append((xe - 2.65 - (xe - 2.65 - 103.0) * t, -9.0 - 4.0 * t))
    return m


def end_pt(sx, x, j, d):
    py, pz = P[j]; ny, nz = N[j]
    return v3(sx * x, SB * py + d * ny, SB * pz + d * nz)


def build_end(c, M, sx):
    tag = "d" if sx > 0 else "i"
    mers = [end_meridian(lobe(j)) for j in range(NP)]
    nm = len(mers[0])
    verts = []
    for k in range(nm):
        for j in range(NP):
            x, d = mers[j][k]
            verts.append(end_pt(sx, x, j, d))
    # flat annulus from the recess contour to the surround's outer edge (superellipse)
    last = []
    for j in range(NP):
        x, d = mers[j][-1]
        py, pz = P[j]; ny, nz = N[j]
        last.append((SB * py + d * ny, SB * pz + d * nz))
    for f in (0.2, 0.45, 0.7, 0.9, 1.0):
        for j in range(NP):
            ly, lz = last[j]
            ph = math.atan2((lz - RZ) / (RB + 4.6), ly / (RA + 4.6))
            ey, ez = sellipse(RA + 4.6, RB + 4.6, ph)
            verts.append(v3(sx * 103.0, ly + (ey - ly) * f, lz + (ez + RZ - lz) * f))
    faces = grid_faces(nm + 5, NP, closed=True, flip=(sx < 0))
    mesh_obj("ola_paragolpe_%s" % tag, verts, faces, c, M["rubber"])
    # surround: rolled rubber edge around the radiator
    nphi, nth = 200, 20
    verts = []
    for i in range(nth + 1):
        th = math.pi * i / nth
        e = 2.3 + 2.3 * math.cos(th)
        x = 103.0 + 1.8 * math.sin(th)
        for k in range(nphi):
            ph = 2 * math.pi * k / nphi
            ey, ez = sellipse(RA + e, RB + e, ph)
            verts.append(v3(sx * x, ey, RZ + ez))
    faces = grid_faces(nth + 1, nphi, closed=True, flip=(sx < 0))
    mesh_obj("ola_suspension_%s" % tag, verts, faces, c, M["surround"])
    # diaphragm (rings to centre), UV = plane coordinates for the ribs
    verts, uvs = [], []
    nrr = 26
    for i in range(nrr + 1):
        f = 1 - i / nrr
        dome = 0.9 * (1 - f * f)
        for k in range(nphi):
            ph = 2 * math.pi * k / nphi
            ey, ez = sellipse(RA * f, RB * f, ph)
            verts.append(v3(sx * (103.0 + dome), ey, RZ + ez))
            uvs.append((sx * ey * S, ez * S))
    faces = grid_faces(nrr + 1, nphi, closed=True, flip=(sx < 0))
    mesh_obj("ola_diafragma_%s" % tag, verts, faces, c, M["dia"], uvs)
    # isotype, raised and glossy: crest graphite, trough red

    def mapper(u, v, h):
        f = max(0.0, 1 - (abs(u) / RA) ** 2 - (abs(v) / RB) ** 2)
        return v3(sx * (103.0 + 0.9 * f + h), sx * u, RZ + v)
    Si = 0.15
    for nmn, cxu, top, mm in (("cresta", -46.0, True, M["graphite"]), ("valle", 46.0, False, M["red"])):
        pts = [(cxu * Si + 46 * Si * math.cos(a), (1 if top else -1) * 46 * Si * math.sin(a))
               for a in [math.pi * (1 - t / 48) for t in range(49)]]
        if not top:
            pts = pts[::-1]
        sweep_badge("ola_iso_%s_%s" % (nmn, tag), pts, 2.4, 1.1, mapper, c, mm, mm)


def sweep_badge(name, pts, w, H, mapper, c, mtop, mside, base=-0.25):
    """raised badge stroke: flat top, chamfered steep sides; top and side materials"""
    dense = [pts[0]]
    for a, b in zip(pts[:-1], pts[1:]):
        Ld = math.dist(a, b)
        n = max(1, int(Ld / 0.3))
        for k in range(1, n + 1):
            dense.append((a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n))
    pts = dense
    closed = math.dist(pts[0], pts[-1]) < 1e-6
    if closed:
        pts = pts[:-1]
    n = len(pts)
    tang = []
    for i in range(n):
        a = pts[(i - 1) % n] if (closed or i > 0) else pts[i]
        b = pts[(i + 1) % n] if (closed or i < n - 1) else pts[i]
        t = (b[0] - a[0], b[1] - a[1]); Lt = math.hypot(*t) or 1
        tang.append((t[0] / Lt, t[1] / Lt))
    SS = [-1.0, -0.96, -0.9, -0.84, -0.8, -0.5, 0.0, 0.5, 0.8, 0.84, 0.9, 0.96, 1.0]
    HH = [base, H * 0.55, H * 0.9, H * 0.985, H, H, H, H, H, H * 0.985, H * 0.9, H * 0.55, base][:len(SS)]
    HH = [base, H * 0.55, H * 0.9, H * 0.985, H, H, H, H, H, H * 0.985, H * 0.9, H * 0.55, base]
    rows = []
    if not closed:
        tx, ty = tang[0]
        for k in range(5, 0, -1):
            f = k / 5
            rows.append(((pts[0][0] - tx * w / 2 * f, pts[0][1] - ty * w / 2 * f), (-ty, tx), math.sqrt(max(0, 1 - f ** 2))))
    for i in range(n):
        tx, ty = tang[i]
        rows.append((pts[i], (-ty, tx), 1.0))
    if not closed:
        tx, ty = tang[-1]
        for k in range(1, 6):
            f = k / 5
            rows.append(((pts[-1][0] + tx * w / 2 * f, pts[-1][1] + ty * w / 2 * f), (-ty, tx), math.sqrt(max(0, 1 - f ** 2))))
    nx = len(SS)
    verts = []
    for (cpt, nn, wf) in rows:
        for j in range(nx):
            hh = base + (HH[j] - base) * min(1.0, wf * 3.0) if wf < 1 else HH[j]
            off = SS[j] * w / 2 * max(wf, 0.03)
            verts.append(mapper(cpt[0] + nn[0] * off, cpt[1] + nn[1] * off, hh))
    nr = len(rows)
    faces, mats = [], []
    for r in range(nr - 1 + (1 if closed else 0)):
        r2 = (r + 1) % nr
        for j in range(nx - 1):
            a, b = r * nx + j, r * nx + j + 1
            faces.append((a, b, r2 * nx + j + 1, r2 * nx + j))
            mats.append(1 if max(abs(SS[j]), abs(SS[j + 1])) > 0.85 else 0)
    o = mesh_obj(name, verts, faces, c, mtop)
    if mside is not mtop:
        o.data.materials.append(mside)
        for poly, mi in zip(o.data.polygons, mats):
            poly.material_index = mi
    return o


# ---------- front: wordmark badge + battery pill ----------
def front_map(u, v, h, V0=0.0):
    r = R * bs(u)
    a = (v + V0) / r
    return v3(u, -(r + h) * math.cos(a), (r + h) * math.sin(a))


def build_logo2(c, M):
    lines = wordmark_polylines()
    xs = [p[0] for l in lines for p in l]; ys = [p[1] for l in lines for p in l]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    Sw = 118.0 / (max(xs) - min(xs))
    mp = lambda u, v, h: front_map(u, v, h, 3.0)
    for i, l in enumerate(lines):
        pts = [((x - cx) * Sw, -(y - cy) * Sw) for (x, y) in l]
        sweep_badge("ola_logo_%d" % i, pts, 8 * Sw * 1.75, 1.6, mp, c, M["graphite"], M["red"])
    # battery pill, vertical, under the logo
    rings = []
    for e, h in ((0.0, -0.2), (0.25, 0.45), (0.6, 0.7), (1.0, 0.78)):
        rings.append(([(p[1], p[0] - 33.0) for p in rrect(12.0 - 2 * e, 3.0 - 2 * e, 1.5 - min(e, 1.4), 64)], h))
    ring_mesh("ola_pastilla", rings, mp, c, M["pill"])


# ---------- top: control pill with printed icons, moulded volume icons, strap grommets ----------
def top_map(u, v, h):
    r = R * bs(u)
    a = v / r
    return v3(u, (r + h) * math.sin(a), (r + h) * math.cos(a))


def build_top2(c, M):
    PV = 4.0                                   # control pill centre, towards the back
    rings = []
    for e, h in ((0.0, -0.2), (0.3, 0.7), (0.7, 1.05), (1.2, 1.15)):
        rings.append(([(p[0], p[1] + PV) for p in rrect(44.0 - 2 * e, 12.0 - 2 * e, 6.0 - e, 140)], h))
    ring_mesh("ola_placa_botones", rings, top_map, c, M["rubber_dark"])
    pm = lambda bx: (lambda u, v, h: top_map(bx + u, PV + v, 1.15 + h))
    iw, ih = 0.55, 0.04
    # power
    arc = [(2.2 * math.cos(a), 2.2 * math.sin(a)) for a in [math.radians(118 - t * 296 / 40) for t in range(41)]]
    sweep_stroke("ola_pr_power_a", arc, iw, ih, pm(0.0), c, M["print"], base=-0.02, caps=False, nx=3)
    sweep_stroke("ola_pr_power_b", [(0, 0.3), (0, 2.9)], iw, ih, pm(0.0), c, M["print"], base=-0.02, caps=False, nx=3)
    # bluetooth
    bt = [(-1.2, -1.2), (1.25, 1.15), (0.0, 2.5), (0.0, -2.5), (1.25, -1.15), (-1.2, 1.2)]
    sweep_stroke("ola_pr_bt", bt, iw, ih, pm(13.0), c, M["print"], base=-0.02, caps=False, nx=3)
    # onda isotype as the "party" button
    for cxu, top in ((-1.15, True), (1.15, False)):
        pts = [(cxu + 1.1 * math.cos(a), (1 if top else -1) * 1.1 * math.sin(a)) for a in [math.pi * (1 - t / 20) for t in range(21)]]
        sweep_stroke("ola_pr_iso_%d" % int(top), pts if top else pts[::-1], iw, ih, pm(-13.0), c, M["print"], base=-0.02, caps=False, nx=3)
    # volume, moulded into the fabric (in front of the pill)
    vm = lambda bx: (lambda u, v, h: top_map(bx + u, -9.0 + v, h))
    sweep_stroke("ola_vol_menos", [(-2.6, 0), (2.6, 0)], 0.9, 0.35, vm(-13.0), c, M["mold"], base=-0.2)
    sweep_stroke("ola_vol_play", [(-1.4, -2.4), (2.4, 0.0), (-1.4, 2.4), (-1.4, -2.4)], 0.9, 0.35, vm(0.0), c, M["mold"], base=-0.2, caps=False)
    sweep_stroke("ola_vol_mas_a", [(-2.6, 0), (2.6, 0)], 0.9, 0.35, vm(13.0), c, M["mold"], base=-0.2)
    sweep_stroke("ola_vol_mas_b", [(0, -2.6), (0, 2.6)], 0.9, 0.35, vm(13.0), c, M["mold"], base=-0.2)
    # power LED, tiny, at the pill's front edge
    lr = [([(0.0 + 0.5 * math.cos(2 * math.pi * k / 24), PV - 4.2 + 0.5 * math.sin(2 * math.pi * k / 24)) for k in range(24)], 1.17)]
    ring_mesh("ola_led", lr, top_map, c, M["led_w"])
    # strap grommets: oval rubber rims with a centre bar
    for gx in (-72.0, 72.0):
        rings = []
        for e, h in ((0.0, -0.3), (0.5, 1.0), (1.2, 1.6), (1.9, 1.5), (2.5, 0.6), (2.7, -1.6)):
            rings.append(([(gx + p[0], p[1]) for p in rrect(11.0 - 2 * e, 16.0 - 2 * e, 5.5 - e, 96)], h))
        ring_mesh("ola_ojal_%d" % int(gx), rings, top_map, c, M["rubber"])
        bar = []
        for e, h in ((0.0, -1.5), (0.3, 0.8), (0.7, 1.15)):
            bar.append(([(gx + p[0], p[1]) for p in rrect(2.6 - 2 * e, 11.0 - 2 * e, 1.3 - min(e, 1.2), 48)], h))
        ring_mesh("ola_ojal_barra_%d" % int(gx), bar, top_map, c, M["rubber"])


# ---------- handle: woven strap arching between the grommets, rubber clips ----------
def build_handle(c, M):
    ztop = R * bs(72.0)
    n = 260
    path = []
    for i in range(n + 1):
        t = math.pi * i / n
        x = -72.0 * math.cos(t)
        z = ztop + 1.5 + 92.0 * (math.sin(t) ** 0.85)
        path.append(Vector((x, 0.0, z)))
    W, T = 13.0, 3.6
    sec = []
    m = 20
    for j in range(m):
        a = 2 * math.pi * j / m
        sec.append((W / 2 * max(-1, min(1, 1.2 * math.cos(a))), T / 2 * max(-1, min(1, 1.25 * math.sin(a)))))
    verts, uvs = [], []
    acc = 0.0
    for i, p in enumerate(path):
        tg = (path[min(i + 1, n)] - path[max(i - 1, 0)]).normalized()
        side = Vector((0, 1, 0))
        up = tg.cross(side).normalized()
        if i:
            acc += (path[i] - path[i - 1]).length
        for j, (w, t) in enumerate(sec):
            q = p + side * w + up * t
            verts.append(v3(q.x, q.y, q.z))
            uvs.append((acc * S, (j / m) * (2 * W + 2 * T) * S))
    faces = grid_faces(n + 1, m, closed=True)
    mesh_obj("ola_manija", verts, faces, c, M["strap"], uvs)
    # rubber clips at both ends (rounded boxes along the strap direction)
    for sx in (-1, 1):
        i = 0 if sx < 0 else n
        i2 = 22 if sx < 0 else n - 22
        p0, p1 = path[i], path[i2]
        mid = (p0 + p1) / 2
        dirv = (p1 - p0).normalized()
        bpy.ops.mesh.primitive_cube_add(size=1)
        cl = bpy.context.active_object
        cl.name = "ola_clip_%d" % sx
        cl.scale = (17.0 * S, 18.5 * S, ((p1 - p0).length + 6.0) * S)
        cl.location = v3(mid.x, mid.y, mid.z - 1.5)
        cl.rotation_euler = dirv.to_track_quat('Z', 'Y').to_euler()
        bv = cl.modifiers.new("bisel", "BEVEL"); bv.width = 4.0 * S; bv.segments = 6; bv.limit_method = 'NONE'
        sd = cl.modifiers.new("sub", "SUBSURF"); sd.levels = 1; sd.render_levels = 2
        link_to(cl, c); setm(cl, M["rubber"]); bpy.ops.object.shade_smooth()
        # pivot cap on the side of the clip
        for sy in (-1, 1):
            bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=4.2 * S, depth=1.6 * S)
            cp = bpy.context.active_object
            cp.name = "ola_clip_tapa_%d_%d" % (sx, sy)
            cp.rotation_euler = (math.pi / 2, 0, 0)
            cp.location = v3(mid.x, sy * 9.6, mid.z - 4.0)
            bv = cp.modifiers.new("bisel", "BEVEL"); bv.width = 0.6 * S; bv.segments = 4
            link_to(cp, c); setm(cp, M["rubber_dark"]); bpy.ops.object.shade_smooth()


def build_rear2(c, M):
    PH0 = math.radians(-20)

    def back_map(u, v, h):
        r = R * bs(u)
        a = PH0 + v / r
        return v3(u, (r + h) * math.cos(a), (r + h) * math.sin(a))
    n = 128
    slot = rrect(9.2, 3.4, 1.65, n)
    rings = [(rrect(22.0, 11.0, 5.0, n), -0.3), (rrect(21.4, 10.4, 4.7, n), 0.55), (rrect(20.4, 9.4, 4.2, n), 0.8)]
    for f in (0.4, 0.8):
        o2 = rrect(20.4, 9.4, 4.2, n)
        rings.append(([(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f) for a, b in zip(o2, slot)], 0.8))
    rings.append((rrect(9.8, 4.0, 1.95, n), 0.72)); rings.append((slot, 0.5))
    ring_mesh("ola_placa_usb", rings, back_map, c, M["rubber_dark"], cap=False)
    ring_mesh("ola_puerto_usb", [(slot, 0.5), (slot, -2.6), (rrect(8.6, 2.8, 1.35, n), -2.8)], back_map, c, M["port"])
    ring_mesh("ola_lengua_usb", [(rrect(6.6, 0.7, 0.3, 48), -2.75), (rrect(6.6, 0.7, 0.3, 48), -0.9)], back_map, c, M["metal"])


def build_all2():
    c = coll("ola")
    for o in list(c.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    M = materials2()
    build_body2(c, M)
    for sx in (1, -1):
        build_end(c, M, sx)
    build_logo2(c, M)
    build_top2(c, M)
    build_handle(c, M)
    build_rear2(c, M)
    join_prefix(c, "ola_logo_", "ola_logo")
    join_prefix(c, "ola_pr_", "ola_impresion")
    join_prefix(c, "ola_vol_", "ola_volumen")
    root = bpy.data.objects.get("ola_root") or bpy.data.objects.new("ola_root", None)
    if root.name not in c.objects:
        c.objects.link(root)
    for o in c.objects:
        if o is not root:
            o.parent = root
    # floor height = lowest point of the speaker
    zmin = min((o.matrix_world @ Vector(b)).z for o in c.objects if o.type == 'MESH' for b in o.bound_box)
    return c, zmin
