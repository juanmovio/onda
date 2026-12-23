import bpy, bmesh, math
import numpy as np
from mathutils import Vector, Matrix
exec(bpy.data.texts["pro_model"].as_string(), globals())   # v1 helpers + base materials

# ------------------------------------------------------------------ proportions (v2: rounder band, tilted cups)
RXN, RZN, TE = 106 * S, 98 * S, math.radians(101)
CRY, CRZ = 39 * S, 49 * S
CXL, YXL = -20 * S, -2 * S
YT = -24 * S
CZL = YT - (CRZ + 6 * S)
PAD_T = 22 * S
CUP_TILT = math.radians(6.0)
ARCH = 2.0 * S
BAND_W, BAND_T = 38 * S, 9 * S
R0, R1 = 0.44, 1.07


def si(node, name):
    return next(x for x in node.inputs if x.name == name and x.enabled)


def so(node, name):
    return next(x for x in node.outputs if x.name == name and x.enabled)


def arch(v):
    return ARCH * (v / (BAND_W / 2)) ** 2


def band_end(sx):
    P = Vector((sx * RXN * math.sin(TE), 0, RZN * math.cos(TE)))
    tx, tz = RXN * math.cos(TE), -RZN * math.sin(TE)
    return P, math.atan2(-tx, -tz)


def side_matrix(sx):
    P, a = band_end(sx)
    return Matrix.Translation(P) @ Matrix.Rotation(sx * a, 4, 'Y')


def cup_matrix(sx):
    piv = Vector((sx * YXL, 0, CZL))
    return Matrix.Translation(piv) @ Matrix.Rotation(-sx * CUP_TILT, 4, 'Y') @ Matrix.Translation(-piv)


def densify(poly, step):
    out = []
    n = len(poly)
    for i in range(n):
        a = Vector(poly[i]); b = Vector(poly[(i + 1) % n])
        k = max(1, int((b - a).length / step))
        for j in range(k):
            p = a.lerp(b, j / k); out.append((p.x, p.y))
    return out


def sweep_rings(name, pts, ups, profs, c, caps=True, smooth=True):
    """Like sweep() but with one profile per ring (same vertex count)."""
    bm = bmesh.new()
    rings = []
    n = len(pts)
    for i in range(n):
        p = Vector(pts[i])
        T = (Vector(pts[min(n - 1, i + 1)]) - Vector(pts[max(0, i - 1)])).normalized()
        U = Vector(ups[i]); N = (U - T * U.dot(T)).normalized(); B = T.cross(N)
        rings.append([bm.verts.new(p + N * u + B * v) for u, v in profs[i]])
    m = len(profs[0])
    for i in range(n - 1):
        a, b = rings[i], rings[i + 1]
        for j in range(m):
            bm.faces.new((a[j], a[(j + 1) % m], b[(j + 1) % m], b[j]))
    if caps:
        bm.faces.new(rings[0]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj_from_bm(name, bm, c, smooth=smooth)


def loft_disp(name, plan_n, ry, rz, prof, c, steps, disp=None):
    bm = bmesh.new()
    rings = []
    for i in range(steps):
        th = 2 * math.pi * i / steps
        cth, sth = math.cos(th), math.sin(th)
        ex = math.copysign(abs(cth) ** (2 / plan_n), cth); ey = math.copysign(abs(sth) ** (2 / plan_n), sth)
        ring = []
        for rf, h in prof:
            if disp:
                rf, h = disp(rf, h, th)
            ring.append(bm.verts.new((ry * ex * rf, rz * ey * rf, h)))
        rings.append(ring)
    m = len(prof)
    for i in range(steps):
        a, b = rings[i], rings[(i + 1) % steps]
        for j in range(m):
            bm.faces.new((a[j], b[j], b[(j + 1) % m], a[(j + 1) % m]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj_from_bm(name, bm, c)


# ------------------------------------------------------------------ materials
def soft_bump(m, scale, strength, dist=0.00004, detail=2.0):
    nt = m.node_tree; N = nt.nodes; L = nt.links
    b = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    tc = N.new("ShaderNodeTexCoord")
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = detail
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = strength; bp.inputs["Distance"].default_value = dist
    L.new(nz.outputs["Fac"], bp.inputs["Height"])
    if b.inputs["Normal"].is_linked:
        L.new(b.inputs["Normal"].links[0].from_socket, bp.inputs["Normal"])
    L.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def leather2(name, color, scale, rough=0.45, strength=0.35):
    m, nt, b = pmat(name)
    set_in(b, "Base Color", (*color, 1)); set_in(b, "Roughness", rough)
    set_in(b, "Coat Weight", 0.12); set_in(b, "Coat Roughness", 0.4); set_in(b, "Sheen Weight", 0.12)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nzv = nt.nodes.new("ShaderNodeTexNoise"); nzv.inputs["Scale"].default_value = scale * 0.08; nzv.inputs["Detail"].default_value = 2
    mixv = nt.nodes.new("ShaderNodeMix"); mixv.data_type = 'VECTOR'; si(mixv, "Factor").default_value = 0.015
    nt.links.new(tc.outputs["Object"], si(mixv, "A")); nt.links.new(nzv.outputs["Color"], si(mixv, "B"))
    nt.links.new(tc.outputs["Object"], nzv.inputs["Vector"])
    vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.feature = 'DISTANCE_TO_EDGE'; vor.inputs["Scale"].default_value = scale
    nt.links.new(so(mixv, "Result"), vor.inputs["Vector"])
    vor2 = nt.nodes.new("ShaderNodeTexVoronoi"); vor2.feature = 'DISTANCE_TO_EDGE'; vor2.inputs["Scale"].default_value = scale * 2.3
    nt.links.new(tc.outputs["Object"], vor2.inputs["Vector"])
    a1 = nt.nodes.new("ShaderNodeMath"); a1.operation = 'MULTIPLY_ADD'
    nt.links.new(vor2.outputs["Distance"], a1.inputs[0]); a1.inputs[1].default_value = 0.4
    nt.links.new(vor.outputs["Distance"], a1.inputs[2])
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = 'POWER'; pw.use_clamp = True
    nt.links.new(a1.outputs[0], pw.inputs[0]); pw.inputs[1].default_value = 0.45
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = strength; bump.inputs["Distance"].default_value = 0.0001
    nt.links.new(pw.outputs[0], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 35
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = rough * 0.8; mr.inputs["To Max"].default_value = rough * 1.12
    nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
    cr = nt.nodes.new("ShaderNodeMath"); cr.operation = 'MULTIPLY_ADD'
    nt.links.new(pw.outputs[0], cr.inputs[0]); cr.inputs[1].default_value = -0.1
    nt.links.new(mr.outputs["Result"], cr.inputs[2])
    nt.links.new(cr.outputs[0], b.inputs["Roughness"])
    return m


def emissive(name, color, strength):
    m, nt, b = pmat(name)
    set_in(b, "Base Color", (*color, 1)); set_in(b, "Roughness", 0.3)
    set_in(b, "Emission Color", (*color, 1)); set_in(b, "Emission Strength", strength)
    return m


def pro_materials2():
    M = pro_materials()
    M["leather"] = leather2("pro_cuero", srgb("#161616"), 1700, rough=0.42, strength=0.3)
    M["padleather"] = leather2("pro_cuero_almohadilla", srgb("#19191B"), 3000, rough=0.5, strength=0.28)
    M["shell"] = soft_bump(plastic("pro_carcasa", srgb("#1A1A1B"), 0.5), 9000, 0.05)
    M["block"] = soft_bump(plastic("pro_bloque", srgb("#19191B"), 0.44), 9000, 0.05)
    M["yoke"] = soft_bump(metal("pro_horquilla", srgb("#2E2F32"), 0.36), 5000, 0.06)
    M["redmesh"] = fabric_weave("pro_malla_roja", srgb("#8E1F19"), scale=240, strength=0.3)
    M["plate"] = plastic("pro_placa", srgb("#08080A"), 0.2, coat=0.35)
    set_in(next(n for n in M["plate"].node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), "Specular IOR Level", 0.35)
    pl = next(n for n in M["padleather"].node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    set_in(pl, "Base Color", (0.005, 0.005, 0.0055, 1)); set_in(pl, "Specular IOR Level", 0.28); set_in(pl, "Coat Weight", 0.05); set_in(pl, "Sheen Weight", 0.0)
    bl = next(n for n in M["leather"].node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    set_in(bl, "Base Color", (0.0065, 0.0065, 0.0068, 1)); set_in(bl, "Coat Weight", 0.08)
    m, nt, b = pmat("pro_hilo")
    set_in(b, "Base Color", (*srgb("#A62B22"), 1)); set_in(b, "Roughness", 0.62); set_in(b, "Sheen Weight", 0.7); set_in(b, "Sheen Roughness", 0.4)
    M["thread"] = m
    M["braid"] = fabric_weave("pro_trenzado", srgb("#141415"), scale=4200, strength=0.7)
    M["gold"] = metal("pro_oro", srgb("#D9A441"), 0.22)
    M["nickel"] = metal("pro_niquel", srgb("#6E6E70"), 0.3)
    M["ledred"] = emissive("pro_led_estado", srgb("#FF2A1A"), 14.0)
    M["ledring"] = emissive("pro_aro_led", srgb("#FF2414"), 9.0)
    M["usbplastic"] = plastic("pro_usb_plastico", srgb("#202022"), 0.4)
    return M


# ------------------------------------------------------------------ isotype SDF + LED material
SDF_W, SDF_H = 240.0, 144.0
SDF_PATH = r"C:\Users\pc\Documents\onda\tex\onda_isotipo_sdf.exr"


def sdf_image():
    img = bpy.data.images.get("onda_isotipo_sdf")
    if img is not None and img.size[0] == 2400:
        return img
    W, H = 2400, 1440
    xs = (np.arange(W) + 0.5) / W * SDF_W - SDF_W / 2
    ys = (np.arange(H) + 0.5) / H * SDF_H - SDF_H / 2
    X, Y = np.meshgrid(xs, ys)

    def half(cx, top, join_sign):
        qx = X - cx; qy = Y if top else -Y
        # the end that joins the other stroke continues 3 units past the axis so the union has no seam
        cut = np.where(qx * join_sign > 0, -3.0, 0.0)
        qy2 = qy - cut
        ring = np.abs(np.hypot(qx, np.maximum(qy, 0.0)) - 46.0) - 4.0
        dx = np.abs(np.abs(qx) - 46.0) - 4.0
        below = np.hypot(np.maximum(dx, 0.0), np.minimum(qy2, 0.0))
        return np.where(qy2 >= 0, np.maximum(np.where(qy >= 0, ring, dx), -qy2), below)
    dc = half(-46.0, True, 1.0); dt = half(46.0, False, -1.0)
    B = np.zeros_like(X)
    for cx, sy in ((-46.0, 1.0), (46.0, -1.0)):
        for ang in (22, 90, 158):
            a = math.radians(ang)
            px, py = cx + 46 * math.cos(a), sy * 46 * math.sin(a)
            B += np.exp(-((X - px) ** 2 + (Y - py) ** 2) / (2 * 12.0 ** 2))
    px = np.zeros((H, W, 4), np.float32)
    px[..., 0] = dc / 120 + 0.5; px[..., 1] = dt / 120 + 0.5; px[..., 2] = np.clip(B, 0, 1); px[..., 3] = 1.0
    if img is not None:
        bpy.data.images.remove(img)
    img = bpy.data.images.new("onda_isotipo_sdf", W, H, alpha=True, float_buffer=True)
    img.colorspace_settings.name = 'Non-Color'
    img.pixels.foreach_set(px.ravel())
    img.update()
    img.filepath_raw = SDF_PATH; img.file_format = 'OPEN_EXR'; img.save()
    img.source = 'FILE'; img.filepath = SDF_PATH; img.reload()
    img.colorspace_settings.name = 'Non-Color'
    return img


def led_logo(base, new_name, empty, width, crest, trough, strength=14.0, kind='led', halo=0.03, slab=0.003):
    img = sdf_image()
    old = bpy.data.materials.get(new_name)
    if old:
        bpy.data.materials.remove(old)
    m = base.copy(); m.name = new_name
    nt = m.node_tree; N = nt.nodes; L = nt.links
    out = next(n for n in N if n.type == 'OUTPUT_MATERIAL')
    b0 = next(n for n in N if n.type == 'BSDF_PRINCIPLED')

    def mth(op, a, b=None, c=None, clamp=False):
        n = N.new("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp
        for i, v in enumerate((a, b, c)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                L.new(v, n.inputs[i])
        return n.outputs[0]
    tc = N.new("ShaderNodeTexCoord"); tc.object = empty
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
    X, Y, Z = sep.outputs[0], sep.outputs[1], sep.outputs[2]
    unit = width / 192.0
    cmb = N.new("ShaderNodeCombineXYZ")
    L.new(mth('MULTIPLY_ADD', X, 1 / (SDF_W * unit), 0.5), cmb.inputs[0])
    L.new(mth('MULTIPLY_ADD', Z, 1 / (SDF_H * unit), 0.5), cmb.inputs[1])
    tex = N.new("ShaderNodeTexImage"); tex.image = img; tex.interpolation = 'Cubic'; tex.extension = 'EXTEND'
    L.new(cmb.outputs[0], tex.inputs[0])
    spc = N.new("ShaderNodeSeparateColor"); L.new(tex.outputs["Color"], spc.inputs[0])
    dc = mth('MULTIPLY_ADD', spc.outputs[0], 120.0, -60.0)
    dt = mth('MULTIPLY_ADD', spc.outputs[1], 120.0, -60.0)
    hot = spc.outputs[2]
    d = mth('MINIMUM', dc, dt)
    crestw = mth('MULTIPLY_ADD', mth('SUBTRACT', dt, dc), 0.15, 0.5, clamp=True)
    sl = mth('MULTIPLY', mth('GREATER_THAN', Y, -slab), mth('LESS_THAN', Y, slab))
    lens = mth('MULTIPLY', mth('SUBTRACT', 0.5, d, clamp=True), sl)
    bw = 2.2 if kind == 'led' else 3.0
    h = mth('DIVIDE', d, bw, clamp=True)
    hb = mth('SUBTRACT', 1.0, mth('MULTIPLY', sl, mth('SUBTRACT', 1.0, h)))
    # laser-etched light-guide dots
    k = 1.0 / 0.00038
    cv = N.new("ShaderNodeCombineXYZ"); L.new(mth('MULTIPLY', X, k), cv.inputs[0]); L.new(mth('MULTIPLY', Z, k), cv.inputs[1])
    fr = N.new("ShaderNodeVectorMath"); fr.operation = 'FRACTION'; L.new(cv.outputs[0], fr.inputs[0])
    sb = N.new("ShaderNodeVectorMath"); sb.operation = 'SUBTRACT'; L.new(fr.outputs[0], sb.inputs[0]); sb.inputs[1].default_value = (0.5, 0.5, 0.0)
    ln = N.new("ShaderNodeVectorMath"); ln.operation = 'LENGTH'; L.new(sb.outputs[0], ln.inputs[0])
    dot = mth('LESS_THAN', ln.outputs["Value"], 0.26)
    if kind == 'led':
        hfin = mth('MULTIPLY_ADD', mth('MULTIPLY', lens, dot), 0.06, hb)
    else:
        hfin = hb
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 1.0
    bump.inputs["Distance"].default_value = 0.0005 if kind == 'led' else 0.00035
    L.new(hfin, bump.inputs["Height"])
    if b0.inputs["Normal"].is_linked:
        L.new(b0.inputs["Normal"].links[0].from_socket, bump.inputs["Normal"])
    if kind != 'print':
        L.new(bump.outputs["Normal"], b0.inputs["Normal"])
        if "Coat Normal" in b0.inputs:
            L.new(bump.outputs["Normal"], b0.inputs["Coat Normal"])
    col = N.new("ShaderNodeMix"); col.data_type = 'RGBA'
    L.new(crestw, si(col, "Factor")); si(col, "A").default_value = (*trough, 1); si(col, "B").default_value = (*crest, 1)
    if kind == 'led':
        core = mth('DIVIDE', d, -4.0, clamp=True)
        prof = mth('MULTIPLY_ADD', mth('POWER', core, 0.5), 0.55, 0.45)
        hotf = mth('MULTIPLY_ADD', hot, 0.35, 0.8)
        dotf = mth('MULTIPLY_ADD', dot, 0.14, 0.93)
        cf = mth('MULTIPLY_ADD', crestw, -0.45, 1.0)
        E = mth('MULTIPLY', mth('MULTIPLY', mth('MULTIPLY', prof, hotf), mth('MULTIPLY', dotf, cf)), strength)
        em = N.new("ShaderNodeEmission"); L.new(so(col, "Result"), em.inputs["Color"]); L.new(E, em.inputs["Strength"])
        lb = N.new("ShaderNodeBsdfPrincipled")
        lc = N.new("ShaderNodeMix"); lc.data_type = 'RGBA'
        L.new(crestw, si(lc, "Factor")); si(lc, "A").default_value = (0.32, 0.05, 0.04, 1); si(lc, "B").default_value = (0.75, 0.72, 0.68, 1)
        L.new(so(lc, "Result"), lb.inputs["Base Color"]); lb.inputs["Roughness"].default_value = 0.3
        L.new(bump.outputs["Normal"], lb.inputs["Normal"])
        lensS = N.new("ShaderNodeAddShader"); L.new(em.outputs[0], lensS.inputs[0]); L.new(lb.outputs[0], lensS.inputs[1])
        wall = N.new("ShaderNodeBsdfPrincipled")
        wall.inputs["Base Color"].default_value = (0.22, 0.22, 0.23, 1); wall.inputs["Metallic"].default_value = 1.0; wall.inputs["Roughness"].default_value = 0.18
        L.new(bump.outputs["Normal"], wall.inputs["Normal"])
        wm = mth('MULTIPLY', mth('MULTIPLY', sl, mth('SUBTRACT', 1.0, lens)), mth('MULTIPLY', mth('SUBTRACT', bw, d), 2.0, clamp=True))
        s1 = N.new("ShaderNodeMixShader"); L.new(wm, s1.inputs[0]); L.new(b0.outputs[0], s1.inputs[1]); L.new(wall.outputs[0], s1.inputs[2])
        s2 = N.new("ShaderNodeMixShader"); L.new(lens, s2.inputs[0]); L.new(s1.outputs[0], s2.inputs[1]); L.new(lensS.outputs[0], s2.inputs[2])
        hal = mth('MULTIPLY', mth('MULTIPLY', sl, mth('SUBTRACT', 1.0, lens)),
                  mth('MULTIPLY', mth('EXPONENT', mth('DIVIDE', mth('MAXIMUM', d, 0.0), -6.0)), halo * strength))
        he = N.new("ShaderNodeEmission"); L.new(so(col, "Result"), he.inputs["Color"]); L.new(hal, he.inputs["Strength"])
        s3 = N.new("ShaderNodeAddShader"); L.new(s2.outputs[0], s3.inputs[0]); L.new(he.outputs[0], s3.inputs[1])
        L.new(s3.outputs[0], out.inputs["Surface"])
    else:
        pb = N.new("ShaderNodeBsdfPrincipled")
        if kind == 'print':
            L.new(so(col, "Result"), pb.inputs["Base Color"]); pb.inputs["Roughness"].default_value = 0.6
            if b0.inputs["Normal"].is_linked:
                L.new(b0.inputs["Normal"].links[0].from_socket, pb.inputs["Normal"])
        else:
            pb.inputs["Base Color"].default_value = (0.006, 0.006, 0.006, 1); pb.inputs["Roughness"].default_value = 0.26
            L.new(bump.outputs["Normal"], pb.inputs["Normal"])
        s = N.new("ShaderNodeMixShader"); L.new(lens, s.inputs[0]); L.new(b0.outputs[0], s.inputs[1]); L.new(pb.outputs[0], s.inputs[2])
        L.new(s.outputs[0], out.inputs["Surface"])
    m["logo_strength"] = strength
    return m


def make_empty(name, c, mw, size=0.01):
    e = bpy.data.objects.new(name, None); e.empty_display_size = size; c.objects.link(e)
    e.matrix_world = mw
    return e


# ------------------------------------------------------------------ headband
def band_path(n=181):
    pts, ups = [], []
    for k in range(n):
        th = -TE + 2 * TE * k / (n - 1)
        pts.append(Vector((RXN * math.sin(th), 0, RZN * math.cos(th))))
        ups.append(Vector((math.sin(th) / RXN, 0, math.cos(th) / RZN)).normalized())
    ext = {}
    for sx in (-1, 1):
        P, a = band_end(sx)
        d = Vector((-sx * math.sin(a), 0, -math.cos(a)))
        nr = Vector((sx * math.cos(a), 0, -math.sin(a)))
        ext[sx] = ([P + d * (k * S) for k in (3, 6, 9, 12)], [nr] * 4)
    lp, lu = ext[-1]
    rp, ru = ext[1]
    return lp[::-1] + pts + rp, lu + ups + ru, len(lp)


def stitches(name, pts, ups, i0, i1, v_off, c, pitch=3.6 * S, margin=16 * S):
    seg = pts[i0:i1]
    L = [0.0]
    for a, b in zip(seg[:-1], seg[1:]):
        L.append(L[-1] + (b - a).length)
    bm = bmesh.new()
    s = margin
    while s < L[-1] - margin:
        j = max(1, next(k for k in range(len(L)) if L[k] >= s))
        f = (s - L[j - 1]) / max(1e-9, L[j] - L[j - 1])
        i = i0 + j - 1
        p = pts[i].lerp(pts[i + 1], f)
        T = (pts[i + 1] - pts[i]).normalized()
        U = ups[i].lerp(ups[i + 1], f).normalized()
        Nn = (U - T * U.dot(T)).normalized(); B = T.cross(Nn)
        for v in (v_off, -v_off):
            ctr = p + Nn * (BAND_T / 2 - arch(v) - 0.02 * S) + B * v
            vs = []
            for dx in (-1.25 * S, 1.25 * S):
                for dy in (-0.33 * S, 0.33 * S):
                    for dz in (-0.28 * S, 0.3 * S):
                        vs.append(bm.verts.new(ctr + T * dx + B * dy + Nn * dz))
            for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
                bm.faces.new([vs[k] for k in q])
        s += pitch
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = obj_from_bm(name, bm, c)
    m = o.modifiers.new("ss", "SUBSURF"); m.levels = 1; m.render_levels = 2
    return o


def build_headband2(c, M):
    parts = []
    pts, ups, ne = band_path()
    prof = [(u - arch(v), v) for u, v in densify(rrect(BAND_T, BAND_W, 3.6 * S, 6), 1.4 * S)]
    band = sweep("pro_vincha", pts, ups, prof, c)
    e = make_empty("logo_vincha", c, Matrix.Translation((0, 0, RZN + BAND_T / 2)) @ Matrix.Rotation(math.radians(-90), 4, 'X'))
    setm(band, led_logo(M["leather"], "pro_cuero_logo", e, 0.030, srgb("#FFE9DA"), srgb("#E0261C"), kind='deboss'))
    parts += [band, e]
    for sgn in (-1, 1):
        vc = sgn * (BAND_W / 2 + 0.2 * S)
        pprof = [(-arch(vc) + 1.0 * S * math.cos(2 * math.pi * k / 12), vc + 1.0 * S * math.sin(2 * math.pi * k / 12)) for k in range(12)]
        pip = sweep("pro_ribete_%d" % sgn, pts, ups, pprof, c)
        setm(pip, M["gloss"]); parts.append(pip)
    st = stitches("pro_costura", pts, ups, ne, len(pts) - ne, 15.6 * S, c)
    setm(st, M["thread"]); parts.append(st)
    # red mesh cushion under the band
    n = 121
    ang = math.radians(math.degrees(TE) - 29)
    cp, cu = [], []
    for k in range(n):
        th = -ang + 2 * ang * k / (n - 1)
        cp.append(Vector((RXN * math.sin(th), 0, RZN * math.cos(th))))
        cu.append(Vector((math.sin(th) / RXN, 0, math.cos(th) / RZN)).normalized())
    shape = superell(6.5 * S, 15.5 * S, 2.6, 48)
    profs = []
    for k in range(n):
        sc_ = 0.3 + 0.7 * math.sin(math.pi * k / (n - 1)) ** 0.45
        uc = -BAND_T / 2 - 6.5 * S * sc_ + 0.6 * S
        profs.append([(uc + pu * sc_ - arch(pv * sc_), pv * sc_) for pu, pv in shape])
    cush = sweep_rings("pro_almohadilla_vincha", cp, cu, profs, c)
    subsurf(cush); setm(cush, M["redmesh"]); parts.append(cush)
    return parts


# ------------------------------------------------------------------ ear side
def wrinkle(th, seed):
    return 0.5 * math.sin(23 * th + 0.7 + seed) + 0.3 * math.sin(37 * th + 2.1 + 1.7 * seed) + 0.2 * math.sin(61 * th + 4.0 + 2.3 * seed)


def pad_disp_fn(seed):
    def f(rf, h, th):
        W = wrinkle(th, seed)
        wr = max(0.0, min(1.0, (rf - (R1 - 0.17)) / 0.12))
        a = 0.013 * math.exp(-((h + PAD_T - 3.5 * S) / (4.5 * S)) ** 2) + 0.008 * math.exp(-((h + 2.0 * S) / (3.0 * S)) ** 2)
        rf2 = rf * (1 + a * W * wr)
        W2 = 0.6 * math.sin(5 * th + seed) + 0.4 * math.sin(9 * th + 1.3 + seed)
        wf = math.exp(-((h + PAD_T) / (2.5 * S)) ** 2) * max(0.0, min(1.0, (rf - R0) / 0.1)) * max(0.0, min(1.0, (R1 - rf) / 0.12))
        return rf2, h + 0.4 * S * W2 * wf
    return f


def knurled_wheel(name, r, depth, ribs, rib_h, c):
    bm = bmesh.new()
    seg = ribs * 4
    rings = []
    zs = (-depth / 2, -depth / 2 + 0.35 * S, depth / 2 - 0.35 * S, depth / 2)
    for zi, z in enumerate(zs):
        ring = []
        for k in range(seg):
            a = 2 * math.pi * k / seg
            rr = r - (0.35 * S if zi in (0, 3) else 0.0) + (rib_h if (k % 4 in (1, 2) and zi in (1, 2)) else 0.0)
            ring.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), z)))
        rings.append(ring)
    for i in range(3):
        for k in range(seg):
            bm.faces.new((rings[i][k], rings[i][(k + 1) % seg], rings[i + 1][(k + 1) % seg], rings[i + 1][k]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[3])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj_from_bm(name, bm, c, smooth=False)


def cup_surface_z(y, rf=1.0):
    t = min(0.999, abs(y) / (CRY * rf))
    return CRZ * rf * (1 - t ** 3.2) ** (1 / 3.2)


def build_side2(c, M, sx):
    side, cup = [], []
    CX = sx * CXL
    YX = sx * YXL
    # slider block on the band end
    blk = rounded_box("pro_bloque_%d" % sx, (15 * S, 42 * S, 18 * S), 3.0 * S, 2.4 * S, c, segv=8, segh=6, loc=(0, 0, -7 * S))
    setm(blk, M["block"]); side.append(blk)
    for k in (-1, 1):
        sc_ = cylinder("pro_tornillo_%d_%d" % (sx, k), 1.7 * S, 1.0 * S, c, seg=32, bevel=0.3 * S)
        sc_.matrix_world = Matrix.Translation((sx * 7.9 * S, k * 12 * S, -7 * S)) @ Matrix.Rotation(math.radians(90 * sx), 4, 'Y')
        setm(sc_, M["screw"]); side.append(sc_)
        hx = cylinder("pro_hex_%d_%d" % (sx, k), 0.75 * S, 0.6 * S, c, seg=6)
        hx.matrix_world = Matrix.Translation((sx * 8.45 * S, k * 12 * S, -7 * S)) @ Matrix.Rotation(math.radians(90 * sx), 4, 'Y')
        setm(hx, M["hole"]); side.append(hx)
    bar = rounded_box("pro_regulador_%d" % sx, (1.6 * S, 13 * S, 16 * S), 0.6 * S, 0.3 * S, c, segv=3, segh=2, loc=(sx * -2 * S, 0, -18 * S))
    setm(bar, M["nickel"]); side.append(bar)
    for j, z in enumerate((-17.2 * S, -18.8 * S)):
        tk = rounded_box("pro_marca_%d_%d" % (sx, j), (0.25 * S, 7 * S, 0.35 * S), 0.1 * S, 0.0, c, segv=1, segh=1, loc=(sx * -1.15 * S, 0, z))
        setm(tk, M["hole"]); side.append(tk)
    stem = rounded_box("pro_vastago_%d" % sx, (5.5 * S, 9 * S, 7 * S), 2.0 * S, 1.0 * S, c, segv=6, segh=3, loc=(YX, 0, YT + 0.5 * S))
    setm(stem, M["yoke"]); side.append(stem)
    ry, rz = CRY + 7.5 * S, YT - CZL
    for arm in (-1, 1):
        pts, ups = [], []
        for k in range(56):
            a = math.radians(90 + arm * (100 * k / 55))
            pts.append((YX, ry * math.cos(a), CZL + rz * math.sin(a)))
            ups.append((0, math.cos(a), math.sin(a)))
        ym = sweep("pro_horquilla_%d_%d" % (sx, arm), pts, ups, rrect(7.0 * S, 10.0 * S, 2.8 * S, 6), c)
        subsurf(ym); setm(ym, M["yoke"]); side.append(ym)
        piv = cylinder("pro_pivote_%d_%d" % (sx, arm), 3.4 * S, 6 * S, c, seg=32, bevel=0.5 * S)
        piv.matrix_world = Matrix.Translation((YX, arm * (CRY + 3.8 * S), CZL)) @ Matrix.Rotation(math.radians(90), 4, 'X')
        setm(piv, M["block"]); side.append(piv)
        cap = cylinder("pro_pivote_tapa_%d_%d" % (sx, arm), 2.1 * S, 0.7 * S, c, seg=32, bevel=0.2 * S)
        cap.matrix_world = Matrix.Translation((YX, arm * (ry + 3.6 * S), CZL)) @ Matrix.Rotation(math.radians(90), 4, 'X')
        setm(cap, M["screw"]); side.append(cap)
        hx = cylinder("pro_pivote_hex_%d_%d" % (sx, arm), 0.9 * S, 0.5 * S, c, seg=6)
        hx.matrix_world = Matrix.Translation((YX, arm * (ry + 3.85 * S), CZL)) @ Matrix.Rotation(math.radians(90), 4, 'X')
        setm(hx, M["hole"]); side.append(hx)
    # cup shell
    R_ = Matrix(((0, 0, sx, 0), (sx, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    prof = [(0.0, 0.0), (0.6, 0.0), (0.94, 0.0)]
    for k in range(1, 7):
        a = math.pi / 2 * k / 6
        prof.append((0.94 + 0.06 * math.sin(a), 3.5 * S * (1 - math.cos(a))))
    prof.append((1.0, 14.5 * S))
    for k in range(1, 13):
        a = math.pi / 2 * k / 12
        prof.append((1.0 - 0.16 * (1 - math.cos(a)), 14.5 * S + 8.5 * S * math.sin(a)))
    for k in range(1, 9):
        f = k / 8
        prof.append((0.84 * (1 - f), 23 * S + 2.6 * S * (1 - (1 - f) ** 2)))
    cp = loft_open("pro_copa_%d" % sx, 3.2, CRY, CRZ, prof, c, steps=160)
    cp.data.transform(Matrix.Translation((CX, 0, CZL)) @ R_)
    setm(cp, M["shell"]); cup.append(cp)
    pprof = [(0.0, 0.0), (0.98, 0.0), (1.0, 0.6 * S), (0.995, 1.6 * S), (0.95, 2.4 * S), (0.82, 2.85 * S), (0.4, 3.0 * S), (0.0, 3.05 * S)]
    plate = loft_open("pro_placa_%d" % sx, 3.0, CRY * 0.70, CRZ * 0.70, pprof, c, steps=160)
    plate.data.transform(Matrix.Translation((sx * (CXL + 23.4 * S), 0, CZL)) @ R_)
    cup.append(plate)
    e = make_empty("logo_placa_%d" % sx, c, Matrix.Translation((sx * (CXL + 26.45 * S), 0, CZL)) @ Matrix.Rotation(math.radians(90 if sx > 0 else -90), 4, 'Z'))
    setm(plate, led_logo(M["plate"], "pro_placa_led_%d" % sx, e, 0.044, srgb("#FFE6D2"), srgb("#FF2414"), strength=30.0, halo=0.05))
    lr = loft_closed("pro_aro_led_%d" % sx, 3.0, CRY * 0.70, CRZ * 0.70, [(1.0, -0.2 * S), (1.05, -0.2 * S), (1.05, 0.7 * S), (1.0, 0.7 * S)], c)
    lr.data.transform(Matrix.Translation((sx * (CXL + 23.4 * S), 0, CZL)) @ R_)
    setm(lr, M["ledring"]); cup.append(lr)
    cup.append(e)
    ring = loft_closed("pro_aro_%d" % sx, 3.2, CRY, CRZ, [(0.95, -1.2 * S), (1.005, -1.2 * S), (1.005, 0.4 * S), (0.95, 0.4 * S)], c)
    ring.data.transform(Matrix.Translation((CX, 0, CZL)) @ R_)
    setm(ring, M["gloss"]); cup.append(ring)
    # leatherette pad with wrinkles + seam piping
    corner, hc = 0.11, 8 * S

    def arc(cx, ch, ar, ah, a0, a1, n=8):
        return [(cx + ar * math.cos(math.radians(a0 + (a1 - a0) * k / n)), ch + ah * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
    padp = []
    padp += arc(R1 - corner, -hc, corner, hc, 90, 0)
    padp += arc(R1 - corner, -PAD_T + hc, corner, hc, 0, -90)
    padp += arc(R0 + corner, -PAD_T + hc, corner, hc, -90, -180)
    padp += arc(R0 + corner, -hc, corner, hc, 180, 90)
    dfn = pad_disp_fn(1.3 if sx > 0 else 4.1)
    pad = loft_disp("pro_almohadilla_%d" % sx, 3.0, CRY, CRZ, padp, c, 360, dfn)
    pad.data.transform(Matrix.Translation((sx * (CXL - 1.0 * S), 0, CZL)) @ R_)
    subsurf(pad); setm(pad, M["padleather"]); cup.append(pad)
    a = math.radians(-50)
    rfs, hs = R1 - corner + corner * math.cos(a), -PAD_T + hc + hc * math.sin(a)

    def seam_disp(rf, h, th):
        rc, hc_ = dfn(rfs, hs, th)
        return rc + (rf - rfs), hc_ + (h - hs)
    sprof = [(rfs + 0.014 * math.cos(2 * math.pi * k / 10), hs + 0.55 * S * math.sin(2 * math.pi * k / 10)) for k in range(10)]
    seam = loft_disp("pro_costura_almohadilla_%d" % sx, 3.0, CRY, CRZ, sprof, c, 360, seam_disp)
    seam.data.transform(Matrix.Translation((sx * (CXL - 1.0 * S), 0, CZL)) @ R_)
    setm(seam, M["padleather"]); cup.append(seam)
    cloth = loft_open("pro_tela_%d" % sx, 3.0, CRY * 0.6, CRZ * 0.6, [(0.0, -3 * S), (1.0, -3 * S), (1.0, -1.5 * S), (0.0, -1.5 * S)], c)
    cloth.data.transform(Matrix.Translation((CX, 0, CZL)) @ R_)
    ei = make_empty("logo_tela_%d" % sx, c, Matrix.Translation((sx * (CXL - 1.5 * S), 0, CZL + 6 * S)) @ Matrix.Rotation(math.radians(-90 if sx > 0 else 90), 4, 'Z'))
    setm(cloth, led_logo(M["padin"], "pro_tela_logo_%d" % sx, ei, 0.016, srgb("#D8D2C8"), srgb("#B3322A"), kind='print'))
    cup += [cloth, ei]
    if sx > 0:
        wh = knurled_wheel("pro_rueda", 4.4 * S, 3.2 * S, 30, 0.28 * S, c)
        wh.matrix_world = Matrix.Translation((sx * (CXL + 14 * S), CRY - 0.8 * S, CZL - 12 * S)) @ Matrix.Rotation(math.radians(90), 4, 'Y')
        setm(wh, M["rubber"]); cup.append(wh)
        bt = rounded_box("pro_boton", (6 * S, 2.0 * S, 8 * S), 2.5 * S, 0.5 * S, c, segv=6, segh=3, loc=(sx * (CXL + 14 * S), CRY + 0.3 * S, CZL + 6 * S))
        setm(bt, M["gloss"]); cup.append(bt)
    else:
        zs = cup_surface_z(9 * S)
        ox = sx * (CXL + 12 * S)
        rim = rounded_box("pro_usbc_marco", (3.3 * S, 9.1 * S, 3.0 * S), 1.55 * S, 0.15 * S, c, segv=6, segh=1, loc=(ox, 9 * S, CZL - zs + 1.47 * S))
        setm(rim, M["nickel"]); cup.append(rim)
        hole = rounded_box("pro_usbc", (2.6 * S, 8.4 * S, 3.0 * S), 1.25 * S, 0.1 * S, c, segv=6, segh=1, loc=(ox, 9 * S, CZL - zs + 1.45 * S))
        setm(hole, M["hole"]); cup.append(hole)
        tg = rounded_box("pro_usbc_lengua", (0.7 * S, 6.6 * S, 3.0 * S), 0.3 * S, 0.05 * S, c, segv=2, segh=1, loc=(ox, 9 * S, CZL - zs + 1.43 * S))
        setm(tg, M["usbplastic"]); cup.append(tg)
        zj = cup_surface_z(-9 * S)
        jr = cylinder("pro_jack_aro", 2.7 * S, 3.0 * S, c, seg=48, bevel=0.3 * S)
        jr.location = (ox, -9 * S, CZL - zj + 1.47 * S)
        setm(jr, M["gloss"]); cup.append(jr)
        jh = cylinder("pro_jack", 1.75 * S, 3.0 * S, c, seg=48)
        jh.location = (ox, -9 * S, CZL - zj + 1.45 * S)
        setm(jh, M["hole"]); cup.append(jh)
        zl = cup_surface_z(0.0, 0.963)
        led = cylinder("pro_led_estado", 0.65 * S, 2.0 * S, c, seg=24)
        led.location = (sx * (CXL + 20 * S), 0, CZL - zl + 0.95 * S)
        setm(led, M["ledred"]); cup.append(led)
        cup += build_mic2(c, M, sx)
    # braided cable from cup top to block
    Mc = cup_matrix(sx)
    z18 = cup_surface_z(18 * S)
    p0 = Mc @ Vector((sx * (CXL + 12 * S), 18 * S, CZL + z18 - 0.6 * S))
    p1 = Mc @ Vector((sx * (CXL + 13 * S), 26 * S, CZL + z18 + 5 * S))
    cps = catmull([p0, p1, Vector((sx * -7 * S, 28 * S, -22 * S)), Vector((sx * -3 * S, 22 * S, -15 * S)), Vector((sx * 0.0, 14 * S, -10 * S))], 70)
    cprof = [(1.5 * S * math.cos(2 * math.pi * k / 14), 1.5 * S * math.sin(2 * math.pi * k / 14)) for k in range(14)]
    cab = sweep("pro_cable_%d" % sx, cps, [(0, 1, 0)] * len(cps), cprof, c)
    setm(cab, M["braid"]); side.append(cab)
    gr = cylinder("pro_pasacable_%d" % sx, 2.4 * S, 3.0 * S, c, seg=32, bevel=0.4 * S)
    d0 = (cps[3] - cps[0]).normalized()
    gr.matrix_world = Matrix.Translation(cps[0] + d0 * 0.6 * S) @ Vector((0, 0, 1)).rotation_difference(d0).to_matrix().to_4x4()
    setm(gr, M["rubber"]); side.append(gr)
    return side, cup


def build_mic2(c, M, sx):
    parts = []
    CX = sx * CXL

    def P(ox, y, dz):
        return Vector((sx * (CXL + ox * S), y * S, CZL + dz * S))
    base = P(12, -0.78 * CRY / S, -0.62 * CRZ / S)
    pts = catmull([base, base + Vector((-sx * 6 * S, -14 * S, -10 * S)), P(-8, -66, -60), P(-38, -86, -72), P(-62, -94, -70)], 90)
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
    bm = bmesh.new()
    for k in range(20, 70, 2):
        p = Vector(pts[k]); d = (Vector(pts[k + 1]) - Vector(pts[k - 1])).normalized()
        R = Matrix.Translation(p) @ Vector((0, 0, 1)).rotation_difference(d).to_matrix().to_4x4()
        rr = []
        for i in range(48):
            a = 2 * math.pi * i / 48
            rr.append([bm.verts.new(R @ Vector(((2.45 * S + 0.32 * S * math.cos(b)) * math.cos(a), (2.45 * S + 0.32 * S * math.cos(b)) * math.sin(a), 0.32 * S * math.sin(b))))
                       for b in [2 * math.pi * j / 10 for j in range(10)]])
        for i in range(48):
            A, B = rr[i], rr[(i + 1) % 48]
            for j in range(10):
                bm.faces.new((A[j], B[j], B[(j + 1) % 10], A[(j + 1) % 10]))
    ribs = obj_from_bm("pro_mic_costillas", bm, c)
    setm(ribs, M["rubber"]); parts.append(ribs)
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


# ------------------------------------------------------------------ dongle
def rect_tube(name, w, d, wall, z0, z1, r, c):
    bm = bmesh.new()
    o = rrect(w, d, r, 3); i = rrect(w - 2 * wall, d - 2 * wall, max(0.05 * S, r - wall), 3)
    O0 = [bm.verts.new((x, y, z0)) for x, y in o]; O1 = [bm.verts.new((x, y, z1)) for x, y in o]
    I0 = [bm.verts.new((x, y, z0)) for x, y in i]; I1 = [bm.verts.new((x, y, z1)) for x, y in i]
    n = len(o)
    for k in range(n):
        k2 = (k + 1) % n
        bm.faces.new((O0[k], O0[k2], O1[k2], O1[k]))
        bm.faces.new((I0[k2], I0[k], I1[k], I1[k2]))
        bm.faces.new((O1[k], O1[k2], I1[k2], I1[k]))
        bm.faces.new((O0[k2], O0[k], I0[k], I0[k2]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj_from_bm(name, bm, c, smooth=False)


def build_dongle2(c, M):
    parts = []
    body = rounded_box("pro_dongle", (19 * S, 8.5 * S, 44 * S), 3.8 * S, 1.6 * S, c, segv=8, segh=5, loc=(0, 0, 22 * S))
    parts.append(body)
    e = make_empty("logo_dongle", c, Matrix.Translation((0, -4.25 * S, 21 * S)))
    setm(body, led_logo(M["shell"], "pro_dongle_led", e, 0.0125, srgb("#FFE6D2"), srgb("#FF2414"), strength=26.0, halo=0.05, slab=0.0012))
    parts.append(e)
    band = rounded_box("pro_dongle_franja", (19.3 * S, 8.8 * S, 2.0 * S), 3.9 * S, 0.3 * S, c, segv=8, segh=2, loc=(0, 0, 39.5 * S))
    setm(band, M["gloss"]); parts.append(band)
    led = cylinder("pro_dongle_led_estado", 0.5 * S, 1.0 * S, c, seg=24)
    led.matrix_world = Matrix.Translation((6 * S, -4.05 * S, 34 * S)) @ Matrix.Rotation(math.radians(90), 4, 'X')
    setm(led, M["ledred"]); parts.append(led)
    shell = rect_tube("pro_usb_carcasa", 12 * S, 4.5 * S, 0.28 * S, 42 * S, 56 * S, 0.45 * S, c)
    setm(shell, M["nickel"]); parts.append(shell)
    back = rounded_box("pro_usb_fondo", (11.5 * S, 4.0 * S, 1.0 * S), 0.2 * S, 0.0, c, segv=1, segh=1, loc=(0, 0, 45 * S))
    setm(back, M["hole"]); parts.append(back)
    tg = rounded_box("pro_usb_lengua", (11.0 * S, 1.8 * S, 9.5 * S), 0.2 * S, 0.15 * S, c, segv=2, segh=1, loc=(0, 0.9 * S, 50.5 * S))
    setm(tg, M["usbplastic"]); parts.append(tg)
    for k in range(4):
        x = (-3.5 + k * 2.333) * S
        ct = rounded_box("pro_usb_contacto_%d" % k, (1.0 * S, 0.12 * S, 2.2 * S), 0.05 * S, 0.0, c, segv=1, segh=1, loc=(x, 0.0 * S - 0.02 * S, 53.5 * S))
        setm(ct, M["gold"]); parts.append(ct)
    for k in (-1, 1):
        for sy in (-1, 1):
            win = rounded_box("pro_usb_ventana_%d_%d" % (k, sy), (2.6 * S, 0.3 * S, 2.6 * S), 0.3 * S, 0.05 * S, c, segv=2, segh=1, loc=(k * 3 * S, sy * 2.2 * S, 52.5 * S))
            setm(win, M["hole"]); parts.append(win)
    return parts


# ------------------------------------------------------------------ assembly
def build_all():
    sc = bpy.data.scenes["pro"]
    for cname in ("onda_pro", "onda_pro_dongle"):
        cc = bpy.data.collections.get(cname)
        if cc is None:
            cc = bpy.data.collections.new(cname); sc.collection.children.link(cc)
        for o in list(cc.all_objects):
            bpy.data.objects.remove(o, do_unlink=True)
    top = bpy.data.collections["onda_pro"]; dc = bpy.data.collections["onda_pro_dongle"]
    M = pro_materials2()
    parts = build_headband2(top, M)
    for sx in (-1, 1):
        side, cup = build_side2(top, M, sx)
        Ms, Mc = side_matrix(sx), cup_matrix(sx)
        for o in cup:
            o.matrix_world = Ms @ Mc @ o.matrix_world
        for o in side:
            o.matrix_world = Ms @ o.matrix_world
        parts += side + cup
    root = bpy.data.objects.new("onda_pro", None); top.objects.link(root)
    for p in parts:
        mw = p.matrix_world.copy(); p.parent = root; p.matrix_world = mw
    dparts = build_dongle2(dc, M)
    droot = bpy.data.objects.new("onda_pro_dongle", None); dc.objects.link(droot)
    for p in dparts:
        mw = p.matrix_world.copy(); p.parent = droot; p.matrix_world = mw
    droot.location = (0.175, 0.02, -0.16); droot.rotation_euler = (0, 0, math.radians(-20))
    return root, droot, M
