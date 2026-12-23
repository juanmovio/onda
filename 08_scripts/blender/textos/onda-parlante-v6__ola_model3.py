
# onda ola: portable wireless speaker (JBL Charge class), mm units via S
import bpy, bmesh, math
from mathutils import Vector
exec(bpy.data.texts["onda_lib"].as_string())

S = 0.001
R, ZF, RF = 47.0, 41.0, 15.0          # body radius, flat bottom depth, bottom fillet
XB = 95.0                              # fabric half-length
NP = 220                               # profile samples


# ---------- body profile (y, z) in mm, starting at bottom centre, counter-clockwise seen from +x ----------
def profile(n=NP):
    cz = -ZF + RF
    cy = math.sqrt((R - RF) ** 2 - cz ** 2)
    a_t = math.atan2(cz, cy)                       # angle of the circle tangent point
    segs = []
    segs.append(("line", (0.0, -ZF), (cy, -ZF)))
    segs.append(("arc", (cy, cz), RF, -math.pi / 2, a_t))
    segs.append(("arc", (0.0, 0.0), R, a_t, math.pi - a_t))
    segs.append(("arc", (-cy, cz), RF, math.pi - a_t, 1.5 * math.pi))
    segs.append(("line", (-cy, -ZF), (0.0, -ZF)))
    lens = []
    for s in segs:
        if s[0] == "line":
            lens.append(math.dist(s[1], s[2]))
        else:
            lens.append(s[2] * abs(s[4] - s[3]))
    tot = sum(lens)
    pts, nrm, arc = [], [], []
    for i in range(n):
        d = tot * i / n
        acc = 0.0
        for s, L in zip(segs, lens):
            if d <= acc + L + 1e-9:
                f = (d - acc) / L
                if s[0] == "line":
                    p = (s[1][0] + (s[2][0] - s[1][0]) * f, s[1][1] + (s[2][1] - s[1][1]) * f)
                    nn = (0.0, -1.0)
                else:
                    a = s[3] + (s[4] - s[3]) * f
                    p = (s[1][0] + s[2] * math.cos(a), s[1][1] + s[2] * math.sin(a))
                    nn = (math.cos(a), math.sin(a))
                break
            acc += L
        pts.append(p); nrm.append(nn); arc.append(d)
    return pts, nrm, arc, tot


P, N, ARC, PTOT = profile()


def v3(x, y, z):
    return Vector((x * S, y * S, z * S))


def mesh_obj(name, verts, faces, c, m=None, uvs=None, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    if uvs is not None:
        uv = me.uv_layers.new(name="UVMap")
        for poly in me.polygons:
            for li, vi in zip(poly.loop_indices, poly.vertices):
                uv.data[li].uv = uvs[vi]
    me.validate()
    if smooth:
        me.shade_smooth()
    o = bpy.data.objects.new(name, me)
    c.objects.link(o)
    if m:
        o.data.materials.append(m)
    return o


def grid_faces(nr, nc, closed=True, flip=False):
    """rings of nc verts (closed loop if closed), nr rings"""
    f = []
    cc = nc if closed else nc - 1
    for r in range(nr - 1):
        for k in range(cc):
            a = r * nc + k
            b = r * nc + (k + 1) % nc
            q = (a, b, b + nc, a + nc)
            f.append(q[::-1] if flip else q)
    return f


# ---------- materials ----------
def fabric_mat(name, color, tint):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    L = nt.links.new
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    p = nt.nodes.new("ShaderNodeBsdfPrincipled")
    L(p.outputs[0], out.inputs[0])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.0 / 0.00062, 1.0 / 0.00062, 1)
    L(tc.outputs["UV"], mp.inputs["Vector"])
    sp = nt.nodes.new("ShaderNodeSeparateXYZ"); L(mp.outputs[0], sp.inputs[0])

    def M(op, a, b=None, v=None):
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
    hA = M("ABSOLUTE", M("SINE", M("MULTIPLY", Y, math.pi)))      # threads running along x
    hB = M("ABSOLUTE", M("SINE", M("MULTIPLY", X, math.pi)))      # threads running around
    # over/under: alternate every 2 threads
    sel = M("MODULO", M("ADD", M("FLOOR", M("MULTIPLY", X, 0.5)), M("FLOOR", M("MULTIPLY", Y, 0.5))), 2.0)
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "FLOAT"
    L(sel, mix.inputs[0]); L(hB, mix.inputs[2]); L(hA, mix.inputs[3])
    h = mix.outputs[0]
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 6
    L(mp.outputs[0], nz.inputs["Vector"])
    hh = M("ADD", M("POWER", h, 0.6), M("MULTIPLY", nz.outputs["Fac"], 0.25))
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.45; bp.inputs["Distance"].default_value = 0.00022
    L(hh, bp.inputs["Height"]); L(bp.outputs[0], p.inputs["Normal"])
    cr = nt.nodes.new("ShaderNodeMix"); cr.data_type = "RGBA"
    cr.inputs[6].default_value = srgb(color); cr.inputs[7].default_value = srgb(tint)
    L(M("MULTIPLY", M("POWER", h, 3.0), 0.55), cr.inputs[0])
    L(cr.outputs[2], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.82
    p.inputs["Sheen Weight"].default_value = 0.55
    p.inputs["Sheen Roughness"].default_value = 0.35
    p.inputs["Sheen Tint"].default_value = srgb("#8A857C")
    return m


def rubber(name, color, rough=0.55, scale=900.0, strength=0.12):
    m = mat(name, color, rough=rough, bump=("noise", scale, strength))
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Specular IOR Level"].default_value = 0.4
    return m


def emissive(name, color, strength):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (0.02, 0.02, 0.02, 1)
    p.inputs["Emission Color"].default_value = srgb(color)
    p.inputs["Emission Strength"].default_value = strength
    p.inputs["Roughness"].default_value = 0.3
    return m


def materials():
    M = {}
    M["fabric"] = fabric_mat("ola_tela", "#1B1A18", "#3A3833")
    M["rubber"] = rubber("ola_goma", "#1A1917", 0.58)
    M["rubber_soft"] = rubber("ola_goma_suave", "#141312", 0.42, 1400, 0.06)
    M["logo"] = rubber("ola_logo_rojo", "#B3322A", 0.42, 1200, 0.05)
    M["hueso"] = rubber("ola_hueso", "#EEEBE4", 0.38, 1200, 0.04)
    M["nacar"] = rubber("ola_nacar_print", "#D6D1C7", 0.5, 1200, 0.03)
    dia = mat("ola_diafragma", "#2B2A28", rough=0.32, metal=0.65, bump=("cepillado", 400, 0.15))
    M["dia"] = dia
    M["port"] = mat("ola_puerto", "#050505", rough=0.6)
    M["metal"] = mat("ola_metal", "#B9B6B0", rough=0.22, metal=1.0)
    M["led_w"] = emissive("ola_led_blanco", "#FFF2E4", 9.0)
    M["led_r"] = emissive("ola_led_rojo", "#FF2414", 9.0)
    M["led_off"] = mat("ola_led_off", "#2A2826", rough=0.15, coat=0.6)
    M["strap"] = fabric_mat("ola_cinta", "#201F1C", "#45423C")
    M["thread"] = rubber("ola_hilo_rojo", "#B3322A", 0.6, 3000, 0.2)
    return M


# ---------- parts ----------
def build_body(c, M):
    xs = []
    x = -XB
    # rolled ends: 4 mm quarter circle turning inward
    roll = [(-91 - 4 * math.sin(a), -4 * (1 - math.cos(a))) for a in [math.pi / 2 * k / 8 for k in range(8, -1, -1)]]
    rings = roll[:-1]
    k = 0
    xx = -91.0
    while xx < 91.0 - 1e-6:
        rings.append((xx, 0.0)); xx += 1.4
    rings.append((91.0, 0.0))
    rings += [(91 + 4 * math.sin(a), -4 * (1 - math.cos(a))) for a in [math.pi / 2 * k / 8 for k in range(1, 9)]]
    verts, uvs = [], []
    nc = NP + 1
    for (x, d) in rings:
        for i in range(nc):
            j = i % NP
            py, pz = P[j]; ny, nz = N[j]
            verts.append(v3(x, py + d * ny, pz + d * nz))
            uvs.append((x * S, (ARC[j] if i < NP else PTOT) * S))
    faces = grid_faces(len(rings), nc, closed=False)
    o = mesh_obj("ola_cuerpo_tela", verts, faces, c, M["fabric"], uvs)
    return o


def bumper_meridian():
    m = [(90.0, -1.2), (90.6, 0.4), (91.6, 1.6), (93.0, 2.3)]
    xx = 94.5
    while xx < 107.0:
        m.append((xx, 2.3)); xx += 1.5
    for k in range(0, 13):
        a = math.pi / 2 * k / 12
        m.append((107.0 + 6.0 * math.sin(a), -3.7 + 6.0 * math.cos(a)))
    for d in (-5.5, -7.5, -9.0):
        m.append((113.0, d))
    for k in range(1, 7):
        a = math.pi / 2 * k / 6
        m.append((113.0 - 1.4 * (1 - math.cos(a)), -9.0 - 1.4 * math.sin(a)))
    for x in (111.0, 109.5, 108.0, 107.2):
        m.append((x, -10.6 - (111.6 - x) * 0.15))
    return m


ZC, RS_OUT, RS_IN = 2.5, 29.5, 22.5   # passive radiator centre z, surround radii


def build_bumper(c, M, sx):
    mer = bumper_meridian()
    verts = []
    for (x, d) in mer:
        for j in range(NP):
            py, pz = P[j]; ny, nz = N[j]
            verts.append(v3(sx * x, py + d * ny, pz + d * nz))
    # annulus down to the surround
    x0, d0 = mer[-1]
    last = [(P[j][0] + d0 * N[j][0], P[j][1] + d0 * N[j][1]) for j in range(NP)]
    for f in (0.25, 0.5, 0.75, 1.0):
        for j in range(NP):
            ly, lz = last[j]
            dy, dz = ly, lz - ZC
            L = math.hypot(dy, dz)
            cy, cz = dy / L * RS_OUT, ZC + dz / L * RS_OUT
            verts.append(v3(sx * x0, ly + (cy - ly) * f, lz + (cz - lz) * f))
    nr = len(mer) + 4
    faces = grid_faces(nr, NP, closed=True, flip=(sx < 0))
    o = mesh_obj("ola_paragolpe_%s" % ("d" if sx > 0 else "i"), verts, faces, c, M["rubber"])
    # feet
    for fy in (-16.0, 16.0):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1)
        f = bpy.context.active_object
        f.name = "ola_pata_%s_%d" % ("d" if sx > 0 else "i", int(fy))
        f.scale = (5.0 * S, 3.2 * S, 1.6 * S)
        f.location = v3(sx * 101.0, fy, -ZF - 2.3 - 0.2)
        link_to(f, c); setm(f, M["rubber_soft"]); bpy.ops.object.shade_smooth()
    return o


def build_radiator(c, M, sx):
    # surround (rubber half torus, elliptical bulge)
    nphi, nth = 180, 24
    verts = []
    xb = 107.2
    for i in range(nth + 1):
        th = math.pi * i / nth
        r = 26.0 + 3.5 * math.cos(th)
        x = xb + 2.6 * math.sin(th)
        for k in range(nphi):
            ph = 2 * math.pi * k / nphi
            verts.append(v3(sx * x, r * math.cos(ph), ZC + r * math.sin(ph)))
    faces = grid_faces(nth + 1, nphi, closed=True, flip=(sx < 0))
    mesh_obj("ola_suspension_%s" % ("d" if sx > 0 else "i"), verts, faces, c, M["rubber_soft"])
    # diaphragm: shallow dome, rings
    verts = []
    nrr = 30
    for i in range(nrr + 1):
        rr = RS_IN * (1 - i / nrr)
        dome = 1.3 * (1 - (rr / RS_IN) ** 2)
        for k in range(nphi):
            ph = 2 * math.pi * k / nphi
            verts.append(v3(sx * (xb + dome), rr * math.cos(ph), ZC + rr * math.sin(ph)))
    faces = grid_faces(nrr + 1, nphi, closed=True, flip=(sx < 0))
    o = mesh_obj("ola_diafragma_%s" % ("d" if sx > 0 else "i"), verts, faces, c, M["dia"])
    # isotype on the diaphragm: crest (hueso) + trough (rojo)
    Si = 0.155

    def mapper(u, v, h):
        rr = math.hypot(u, v)
        dome = 1.3 * (1 - min(rr / RS_IN, 1) ** 2)
        return v3(sx * (xb + dome + h), sx * u, ZC + v)
    for nm, cxu, top, mm in (("cresta", -46.0, True, M["hueso"]), ("valle", 46.0, False, M["logo"])):
        pts = [(cxu * Si + 46 * Si * math.cos(a), (1 if top else -1) * 46 * Si * math.sin(a))
               for a in [math.pi * (1 - t / 48) for t in range(49)]]
        if not top:
            pts = pts[::-1]
            pts = [(x, y) for (x, y) in pts]
        sweep_stroke("ola_iso_%s_%s" % (nm, "d" if sx > 0 else "i"), pts, 1.5, 0.45, mapper, c, mm, base=-0.15)
    return o


def sweep_stroke(name, pts, w, H, mapper, c, m, base=-0.2, caps=True, nx=9):
    """raised rubber stroke along 2D centreline pts (u, v), width w mm, height H mm, mapped to 3D"""
    # densify
    dense = [pts[0]]
    for a, b in zip(pts[:-1], pts[1:]):
        L = math.dist(a, b)
        n = max(1, int(L / 0.35))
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
        t = (b[0] - a[0], b[1] - a[1]); L = math.hypot(*t) or 1
        tang.append((t[0] / L, t[1] / L))
    rows = []      # (centre, normal2d, widthfactor)
    if caps and not closed:
        for k in range(6, 0, -1):
            f = k / 6
            tx, ty = tang[0]
            rows.append(((pts[0][0] - tx * w / 2 * f, pts[0][1] - ty * w / 2 * f), (-ty, tx), math.sqrt(max(0, 1 - f * f))))
    for i in range(n):
        tx, ty = tang[i]
        rows.append((pts[i], (-ty, tx), 1.0))
    if caps and not closed:
        for k in range(1, 7):
            f = k / 6
            tx, ty = tang[-1]
            rows.append(((pts[-1][0] + tx * w / 2 * f, pts[-1][1] + ty * w / 2 * f), (-ty, tx), math.sqrt(max(0, 1 - f * f))))
    verts = []
    for (cpt, nn, wf) in rows:
        for j in range(nx):
            s = -1 + 2 * j / (nx - 1)
            hh = base + (H - base) * math.sqrt(max(0, 1 - s ** 4)) * (wf ** 0.5)
            off = s * w / 2 * max(wf, 0.02)
            verts.append(mapper(cpt[0] + nn[0] * off, cpt[1] + nn[1] * off, hh))
    nr = len(rows)
    faces = []
    for r in range(nr - 1 + (1 if closed else 0)):
        r2 = (r + 1) % nr
        for j in range(nx - 1):
            a, b = r * nx + j, r * nx + j + 1
            faces.append((a, b, r2 * nx + j + 1, r2 * nx + j))
    return mesh_obj(name, verts, faces, c, m)


def wordmark_polylines():
    """onda wordmark centrelines in letter units (x right, y down), from the brand construction"""
    DY = [-11, 11, -11, 11]
    lines = []

    def circ(cx, cy, r, n=96):
        return [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n + 1)]
    for k, kind in enumerate("onda"):
        x, dy = k * 116, DY[k]
        if kind == "n":
            arc = [(x + 50 + 46 * math.cos(a), 50 + dy - 46 * math.sin(a)) for a in [math.pi * (1 - t / 48) for t in range(49)]]
            lines.append([(x + 4, 100 + dy), (x + 4, 50 + dy)] + arc + [(x + 96, 100 + dy)])
            lines.append([(x + 4, dy), (x + 4, 100 + dy)])
        else:
            lines.append(circ(x + 50, 50 + dy, 47.2))
            if kind == "d":
                lines.append([(x + 96, -52 + dy), (x + 96, 100 + dy)])
            if kind == "a":
                lines.append([(x + 96, dy), (x + 96, 100 + dy)])
    return lines


def build_logo(c, M):
    lines = wordmark_polylines()
    xs = [p[0] for l in lines for p in l]; ys = [p[1] for l in lines for p in l]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    Sw = 122.0 / (max(xs) - min(xs))
    V0 = 2.0

    def mapper(u, v, h):
        a = (v + V0) / R
        rr = R + h
        return v3(u, -rr * math.cos(a), rr * math.sin(a))
    objs = []
    for i, l in enumerate(lines):
        pts = [((x - cx) * Sw, -(y - cy) * Sw) for (x, y) in l]
        objs.append(sweep_stroke("ola_logo_%d" % i, pts, 8 * Sw * 1.55, 1.25, mapper, c, M["logo"], base=-0.3))
    return objs


def rrect(w, h, r, n):
    """rounded rectangle perimeter, n points, uniform by arc length, starting right-middle, ccw"""
    segs = []
    hw, hh = w / 2, h / 2
    L = 2 * (w - 2 * r) + 2 * (h - 2 * r) + 2 * math.pi * r
    out = []
    for i in range(n):
        d = L * i / n
        # walk: right edge up, tr corner, top edge left, tl, left down, bl, bottom right, br, right edge up to start
        e = [("l", (hw, 0), (hw, hh - r)), ("a", (hw - r, hh - r), 0, math.pi / 2), ("l", (hw - r, hh), (-hw + r, hh)),
             ("a", (-hw + r, hh - r), math.pi / 2, math.pi), ("l", (-hw, hh - r), (-hw, -hh + r)),
             ("a", (-hw + r, -hh + r), math.pi, 1.5 * math.pi), ("l", (-hw + r, -hh), (hw - r, -hh)),
             ("a", (hw - r, -hh + r), 1.5 * math.pi, 2 * math.pi), ("l", (hw, -hh + r), (hw, 0))]
        acc = 0
        for s in e:
            sl = math.dist(s[1], s[2]) if s[0] == "l" else r * (s[3] - s[2])
            if d <= acc + sl + 1e-9:
                f = (d - acc) / sl if sl else 0
                if s[0] == "l":
                    out.append((s[1][0] + (s[2][0] - s[1][0]) * f, s[1][1] + (s[2][1] - s[1][1]) * f))
                else:
                    a = s[2] + (s[3] - s[2]) * f
                    out.append((s[1][0] + r * math.cos(a), s[1][1] + r * math.sin(a)))
                break
            acc += sl
    return out


def ring_mesh(name, rings, mapper, c, m, cap=True, flip=False):
    """rings: list of (list of (u,v), h) with equal point counts; closes the last ring with a fan"""
    n = len(rings[0][0])
    verts = []
    for pts, h in rings:
        for (u, v) in pts:
            verts.append(mapper(u, v, h))
    faces = grid_faces(len(rings), n, closed=True, flip=flip)
    if cap:
        pts, h = rings[-1]
        cu = sum(p[0] for p in pts) / n; cv = sum(p[1] for p in pts) / n
        verts.append(mapper(cu, cv, h))
        ci = len(verts) - 1
        base = (len(rings) - 1) * n
        for k in range(n):
            f = (base + k, base + (k + 1) % n, ci)
            faces.append(f[::-1] if flip else f)
    return mesh_obj(name, verts, faces, c, m)


def build_top(c, M):
    # rubber control strip on top, buttons and icons
    def top_map(u, v, h):          # u along x, v towards the back (+y)
        a = v / R
        rr = R + h
        return v3(u, rr * math.sin(a), rr * math.cos(a))
    n = 160
    W, H, Rr = 76.0, 15.0, 7.5
    rings = []
    for e, h in ((0.0, -0.3), (0.25, 0.35), (0.6, 0.62), (1.1, 0.7)):
        rings.append((rrect(W - 2 * e, H - 2 * e, Rr - e, n), h))
    ring_mesh("ola_tira_botones", rings, top_map, c, M["rubber"])
    icons = {}
    xs = [-27.0, -13.5, 0.0, 13.5, 27.0]
    for i, bx in enumerate(xs):
        brings = []
        for e, h in ((0.0, 0.5), (0.2, 1.4), (0.6, 2.0), (1.3, 2.3), (2.2, 2.4)):
            brings.append(([(bx + p[0], p[1]) for p in rrect(10.4 - 2 * e, 10.4 - 2 * e, 3.6 - min(e, 3.0), 96)], h))
        ring_mesh("ola_boton_%d" % i, brings, top_map, c, M["rubber"])

    def icon_map(bx):
        return lambda u, v, h: top_map(bx + u, v, 2.4 + h)
    iw, ih = 0.75, 0.22
    # power
    arc = [(2.1 * math.cos(a), 2.1 * math.sin(a)) for a in [math.radians(120 - t * 300 / 40) for t in range(41)]]
    sweep_stroke("ola_ic_power_a", arc, iw, ih, icon_map(xs[0]), c, M["nacar"], base=-0.1)
    sweep_stroke("ola_ic_power_b", [(0, 0.2), (0, 2.8)], iw, ih, icon_map(xs[0]), c, M["nacar"], base=-0.1)
    # bluetooth
    bt = [(-1.3, -1.25), (1.35, 1.2), (0.0, 2.6), (0.0, -2.6), (1.35, -1.2), (-1.3, 1.25)]
    sweep_stroke("ola_ic_bt", bt, iw * 0.9, ih, icon_map(xs[1]), c, M["nacar"], base=-0.1)
    # play
    tri = [(-1.1, -2.0), (2.0, 0.0), (-1.1, 2.0), (-1.1, -2.0)]
    sweep_stroke("ola_ic_play", tri, iw, ih, icon_map(xs[2]), c, M["nacar"], base=-0.1)
    # minus / plus
    sweep_stroke("ola_ic_menos", [(-2.0, 0), (2.0, 0)], iw, ih, icon_map(xs[3]), c, M["nacar"], base=-0.1)
    sweep_stroke("ola_ic_mas_a", [(-2.0, 0), (2.0, 0)], iw, ih, icon_map(xs[4]), c, M["nacar"], base=-0.1)
    sweep_stroke("ola_ic_mas_b", [(0, -2.0), (0, 2.0)], iw, ih, icon_map(xs[4]), c, M["nacar"], base=-0.1)
    # LEDs: power (white) in front of the power button, battery row (3 lit red-white, 2 off)
    leds = [(xs[0], -6.3, "led_w")] + [(-6.0 + 3.0 * k, -6.3, "led_w" if k < 3 else "led_off") for k in range(5)]
    for i, (lx, lv, mk) in enumerate(leds):
        r = 0.55 if i else 0.7
        lr = [([(lx + r * math.cos(2 * math.pi * k / 32), lv + r * math.sin(2 * math.pi * k / 32)) for k in range(32)], 0.72)]
        ring_mesh("ola_led_%d" % i, lr, top_map, c, M[mk])
    # Bluetooth LED (red-ish accent) in front of BT
    lr = [([(xs[1] + 0.7 * math.cos(2 * math.pi * k / 32), -6.3 + 0.7 * math.sin(2 * math.pi * k / 32)) for k in range(32)], 0.72)]
    ring_mesh("ola_led_bt", lr, top_map, c, M["led_r"])


def build_rear(c, M):
    # USB-C port plate on the back, lower
    PH0 = math.radians(-22)

    def back_map(u, v, h):
        a = PH0 + v / R
        rr = R + h
        return v3(u, rr * math.cos(a), rr * math.sin(a))
    n = 128
    outer = rrect(28.0, 14.0, 5.0, n)
    slot = rrect(9.2, 3.4, 1.65, n)
    rings = [(outer, -0.3)]
    for e, h in ((0.3, 0.6), (0.9, 1.0)):
        rings.append((rrect(28.0 - 2 * e, 14.0 - 2 * e, 5.0 - e, n), h))
    for f in (0.35, 0.7, 0.92):
        o2 = rrect(28.0 - 1.8, 14.0 - 1.8, 4.1, n)
        rings.append(([(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f) for a, b in zip(o2, slot)], 1.0))
    rings.append((rrect(9.6, 3.8, 1.85, n), 0.95))
    rings.append((slot, 0.75))
    ring_mesh("ola_placa_usb", rings, back_map, c, M["rubber"], cap=False)
    walls = [(slot, 0.75), (slot, -2.6), (rrect(8.6, 2.8, 1.35, n), -2.8)]
    ring_mesh("ola_puerto_usb", walls, back_map, c, M["port"], cap=True)
    tongue = [(rrect(6.6, 0.7, 0.3, 48), -2.75), (rrect(6.6, 0.7, 0.3, 48), -0.9)]
    ring_mesh("ola_lengua_usb", tongue, back_map, c, M["metal"], cap=True)


def build_strap(c, M):
    PHS = math.radians(58)          # angle from +y towards +z where the strap sits

    def smap(u, v, h):
        a = PHS + v / R
        rr = R + h
        return v3(u, rr * math.cos(a), rr * math.sin(a))
    # centreline height along x
    def hx(x):
        ax = abs(x)
        if ax >= 44:
            return 1.2
        if ax >= 30:
            t = (44 - ax) / 14
            return 1.2 + 5.0 * (3 * t * t - 2 * t * t * t)
        return 6.2 + 0.6 * (1 - (x / 30) ** 2)
    W, T = 17.0, 1.9
    xs = [-50 + k * 0.5 for k in range(201)]
    sec = []
    m = 16
    for j in range(m):                       # rounded rectangle section (v, dh)
        a = 2 * math.pi * j / m
        sec.append((W / 2 * max(-1, min(1, 1.25 * math.cos(a))), T / 2 * math.sin(a)))
    verts = []
    for x in xs:
        h = hx(x)
        for (v, dh) in sec:
            verts.append(smap(x, v, h + dh + T / 2))
    faces = grid_faces(len(xs), m, closed=True)
    faces.append(tuple(range(m))[::-1]); faces.append(tuple(range((len(xs) - 1) * m, len(xs) * m)))
    mesh_obj("ola_correa", verts, faces, c, M["strap"])
    # red stitching (dashes on the top face, both edges)
    for side in (-1, 1):
        for k in range(-30, 31):
            x0 = k * 1.6
            if abs(x0) > 47:
                continue
            pts = [(x0 - 0.55, side * (W / 2 - 1.6)), (x0 + 0.55, side * (W / 2 - 1.6))]
            hh = hx(x0) + T + 0.02
            sweep_stroke("ola_hilo_%d_%d" % (side, k), pts, 0.45, 0.25, lambda u, v, h, hh=hh: smap(u, v, hh + h), c, M["thread"], base=-0.1, nx=5)
    # anchors
    for sx in (-1, 1):
        rings = []
        for e, h in ((0.0, -0.2), (0.6, 2.2), (1.4, 3.6), (2.6, 4.1)):
            rings.append(([(sx * 47.5 + p[0], p[1]) for p in rrect(9.0 - 2 * e, W + 4 - 2 * e, 3.2 - min(e, 2.8), 80)], h))
        ring_mesh("ola_anclaje_%d" % sx, rings, smap, c, M["rubber"])


def join_prefix(c, prefix, name):
    objs = [o for o in c.objects if o.name.startswith(prefix)]
    if len(objs) < 2:
        return objs[0] if objs else None
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    objs[0].name = name
    return objs[0]


def build_all():
    c = coll("ola")
    for o in list(c.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    M = materials()
    build_body(c, M)
    for sx in (1, -1):
        build_bumper(c, M, sx)
        build_radiator(c, M, sx)
    build_logo(c, M)
    build_top(c, M)
    build_rear(c, M)
    build_strap(c, M)
    join_prefix(c, "ola_hilo_", "ola_costura")
    join_prefix(c, "ola_logo_", "ola_logo")
    join_prefix(c, "ola_ic_", "ola_iconos")
    # parent everything to a root empty
    root = bpy.data.objects.get("ola_root") or bpy.data.objects.new("ola_root", None)
    if root.name not in c.objects:
        c.objects.link(root)
    for o in c.objects:
        if o is not root:
            o.parent = root
    return c


# ---------- studio: dark seamless, soft key, two rim strips, red kicker ----------
def area(name, size, size_y, loc, energy, color=(1, 1, 1), tgt=(0, 0, 0)):
    o = bpy.data.objects.get(name)
    if o is None:
        ld = bpy.data.lights.new(name, 'AREA')
        o = bpy.data.objects.new(name, ld)
        coll("ola_luces").objects.link(o)
    o.data.shape = 'RECTANGLE'; o.data.size = size; o.data.size_y = size_y
    o.data.energy = energy; o.data.color = color
    o.location = loc
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


def studio():
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    try:
        sc.cycles.device = 'GPU'
    except Exception:
        pass
    sc.cycles.samples = 96; sc.cycles.use_denoising = True
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.render.resolution_x, sc.render.resolution_y = 1350, 1080
    if sc.world is None:
        sc.world = bpy.data.worlds.new("ola_mundo")
    sc.world.use_nodes = True
    bg = next(n for n in sc.world.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs["Color"].default_value = srgb("#161513"); bg.inputs["Strength"].default_value = 0.08
    c = coll("ola_set")
    # seamless sweep (floor curving up behind)
    fl = bpy.data.objects.get("ola_fondo")
    if fl is None:
        prof = []
        for k in range(40):
            if k < 20:
                prof.append((-1.5 + k * 0.075, 0.0))
        r = 0.6
        for k in range(21):
            a = math.pi / 2 * k / 20
            prof.append((0.0 + r * math.sin(a), r * (1 - math.cos(a))))
        prof.append((0.6, 2.0))
        verts, faces = [], []
        for x in (-3.0, 3.0):
            for (y, z) in prof:
                verts.append(Vector((x, y + 0.9, z - (ZF + 4.1) * S)))
        n = len(prof)
        for k in range(n - 1):
            faces.append((k, k + 1, n + k + 1, n + k))
        fl = mesh_obj("ola_fondo", verts, faces, c, None)
        m = mat("ola_fondo_mat", "#100F0E", rough=0.45)
        fl.data.materials.append(m)
    area("ola_clave", 0.9, 0.6, (-0.55, -0.75, 0.55), 22, tgt=(0, 0, 0))
    area("ola_tira_d", 0.05, 0.9, (0.7, 0.45, 0.25), 30, tgt=(0, 0, 0))
    area("ola_tira_i", 0.05, 0.9, (-0.75, 0.40, 0.20), 24, tgt=(0, 0, 0))
    area("ola_cenital", 0.6, 0.6, (0.05, 0.1, 0.9), 8, tgt=(0, 0, 0))
    area("ola_rojo", 0.4, 0.2, (0.3, 0.6, -0.02), 6, color=(1.0, 0.18, 0.12), tgt=(0, 0, 0))
    cam = bpy.data.objects.get("ola_cam")
    if cam is None:
        cam = bpy.data.objects.new("ola_cam", bpy.data.cameras.new("ola_cam"))
        c.objects.link(cam)
    sc.camera = cam
    return cam


def aim(cam, pos, tgt, lens, fstop=8.0):
    cam.location = pos
    cam.rotation_euler = (Vector(tgt) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens
    cam.data.dof.use_dof = True
    cam.data.dof.focus_distance = (Vector(tgt) - Vector(pos)).length
    cam.data.dof.aperture_fstop = fstop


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
        rings.append(([(p[1] + 14.0, p[0] - 35.5) for p in rrect(12.0 - 2 * e, 3.0 - 2 * e, 1.5 - min(e, 1.4), 64)], h))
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
        z = ztop + 1.5 + 74.0 * (math.sin(t) ** 0.7)
        path.append(Vector((x, 0.0, z)))
    W, T = 12.5, 8.5
    sec = []
    m = 28
    for j in range(m):
        a = 2 * math.pi * j / m
        sec.append((W / 2 * math.copysign(abs(math.cos(a)) ** 0.6, math.cos(a)), T / 2 * math.copysign(abs(math.sin(a)) ** 0.6, math.sin(a))))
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
        cl.scale = (16.0 * S, 17.0 * S, ((p1 - p0).length + 6.0) * S)
        cl.location = v3(mid.x, mid.y, mid.z - 1.5)
        cl.rotation_euler = dirv.to_track_quat('Z', 'Y').to_euler()
        bpy.ops.object.select_all(action='DESELECT'); cl.select_set(True); bpy.context.view_layer.objects.active = cl
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        bv = cl.modifiers.new("bisel", "BEVEL"); bv.width = 6.5 * S; bv.segments = 8; bv.limit_method = 'NONE'
        sd = cl.modifiers.new("sub", "SUBSURF"); sd.levels = 1; sd.render_levels = 2
        link_to(cl, c); setm(cl, M["rubber"]); bpy.ops.object.shade_smooth()
        # pivot cap on the side of the clip
        for sy in (-1, 1):
            bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=4.2 * S, depth=1.6 * S)
            cp = bpy.context.active_object
            cp.name = "ola_clip_tapa_%d_%d" % (sx, sy)
            cp.rotation_euler = (math.pi / 2, 0, 0)
            cp.location = v3(mid.x, sy * 8.8, mid.z - 4.0)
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
    # handle removed in v5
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


# =====================================================================  v3: displaced woven mesh fabric + front isotype
def mesh_fabric_mat(name, pitch=0.002, depth=0.0016):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    m.displacement_method = 'BOTH'
    try:
        m.max_vertex_displacement = depth * 1.2
    except Exception:
        pass
    nt = m.node_tree; nt.nodes.clear()
    L = nt.links.new
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    p = nt.nodes.new("ShaderNodeBsdfPrincipled")
    L(p.outputs[0], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.0 / pitch, 1.0 / pitch, 1)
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

    def SS(v, a, b, lo=0.0, hi=1.0):
        r = nt.nodes.new("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHSTEP"
        r.inputs["From Min"].default_value = a; r.inputs["From Max"].default_value = b
        r.inputs["To Min"].default_value = lo; r.inputs["To Max"].default_value = hi
        L(v, r.inputs["Value"]); return r.outputs[0]
    X, Y = sp.outputs[0], sp.outputs[1]
    fx = M("SUBTRACT", M("FRACT", X), 0.5)
    fy = M("SUBTRACT", M("FRACT", Y), 0.5)
    d = M("SQRT", M("ADD", M("MULTIPLY", fx, fx), M("MULTIPLY", fy, fy)))
    pit = SS(d, 0.11, 0.38)                                   # 0 in the deep centre hole, 1 on the yarn
    g = M("ABSOLUTE", M("SUBTRACT", M("ABSOLUTE", fx), M("ABSOLUTE", fy)))
    strand = SS(g, 0.26, 0.04)                                # X strands along the cell diagonals
    edge = M("MAXIMUM", M("ABSOLUTE", fx), M("ABSOLUTE", fy))
    saddle = SS(edge, 0.28, 0.5, 1.0, 0.5)                   # dips where the X arms part (cell edge middles)
    # twisted yarn: fine ribs along each X arm
    tw = M("MULTIPLY", M("ABSOLUTE", M("SINE", M("MULTIPLY", M("ADD", fx, fy), math.pi * 7))), 0.22)
    fib = nt.nodes.new("ShaderNodeTexNoise"); fib.inputs["Scale"].default_value = 6.0; fib.inputs["Detail"].default_value = 5
    L(mp.outputs[0], fib.inputs["Vector"])
    yarn = M("ADD", M("MULTIPLY", M("ADD", M("MULTIPLY", strand, 0.55), 0.45), saddle), M("MULTIPLY", tw, strand))
    h = M("ADD", M("MULTIPLY", pit, yarn), M("MULTIPLY", fib.outputs["Fac"], 0.14))
    dn = nt.nodes.new("ShaderNodeDisplacement")
    dn.inputs["Midlevel"].default_value = 1.0; dn.inputs["Scale"].default_value = depth
    L(h, dn.inputs["Height"]); L(dn.outputs[0], out.inputs["Displacement"])
    # fine fibre bump on top of the true relief
    fz = nt.nodes.new("ShaderNodeTexNoise"); fz.inputs["Scale"].default_value = 40.0; fz.inputs["Detail"].default_value = 2
    L(mp.outputs[0], fz.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.45; bp.inputs["Distance"].default_value = 0.00012
    L(M("ADD", fz.outputs["Fac"], M("MULTIPLY", tw, 2.0)), bp.inputs["Height"]); L(bp.outputs[0], p.inputs["Normal"])
    cr = nt.nodes.new("ShaderNodeMix"); cr.data_type = "RGBA"
    cr.inputs[6].default_value = srgb("#020202"); cr.inputs[7].default_value = srgb("#302E2A")
    L(M("POWER", h, 1.4), cr.inputs[0])
    L(cr.outputs[2], p.inputs["Base Color"])
    L(SS(h, 0.0, 1.0, 0.98, 0.62), p.inputs["Roughness"])
    p.inputs["Sheen Weight"].default_value = 0.5
    p.inputs["Sheen Roughness"].default_value = 0.35
    p.inputs["Sheen Tint"].default_value = srgb("#807B72")
    p.inputs["Specular IOR Level"].default_value = 0.35
    return m


def build_logo3(c, M):
    """front: the isotype (crest + trough) as a raised badge, instead of the wordmark"""
    mp = lambda u, v, h: front_map(u, v, h, 3.0)
    hueso = mat("ola2_hueso", "#EEEBE4", rough=0.32, coat=0.3)
    rojo_os = mat("ola2_rojo_osc", "#6E1B16", rough=0.4)
    Si = 0.21
    w = 8 * Si * 1.7
    for nmn, cxu, top, mt, ms in (("cresta", -46.0, True, hueso, M["graphite"]), ("valle", 46.0, False, M["red"], rojo_os)):
        pts = [(cxu * Si + 46 * Si * math.cos(a), (1 if top else -1) * 46 * Si * math.sin(a))
               for a in [math.pi * (1 - t / 72) for t in range(73)]]
        if not top:
            pts = pts[::-1]
        sweep_badge("ola_logo_%s" % nmn, pts, w, 1.2, mp, c, mt, ms)
    rings = []
    for e, h in ((0.0, -0.2), (0.25, 0.45), (0.6, 0.7), (1.0, 0.78)):
        rings.append(([(p[1] + 0.0, p[0] - 24.0) for p in rrect(12.0 - 2 * e, 3.0 - 2 * e, 1.5 - min(e, 1.4), 64)], h))
    ring_mesh("ola_pastilla", rings, mp, c, M["pill"])


build_logo2 = build_logo3


def fabric_v3():
    o = bpy.data.objects["ola_cuerpo_tela"]
    m = mesh_fabric_mat("ola3_malla")
    o.data.materials.clear(); o.data.materials.append(m)
    for md in list(o.modifiers):
        o.modifiers.remove(md)
    sd = o.modifiers.new("malla", "SUBSURF")
    sd.subdivision_type = 'SIMPLE'
    sd.levels = 0; sd.render_levels = 1
    sd.use_adaptive_subdivision = True
    try:
        sd.adaptive_space = 'PIXEL'; sd.adaptive_pixel_size = 0.8
    except Exception:
        pass
    sc = bpy.context.scene
    sc.cycles.offscreen_dicing_scale = 8.0
    return o
