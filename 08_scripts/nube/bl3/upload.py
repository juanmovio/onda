LIB = r'''import bpy, bmesh, math
from mathutils import Vector, Matrix, Euler

MM = 0.001


def srgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c)


def coll(name, parent=None):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(c)
    return c


def obj_from_bm(name, bm, c, smooth=True):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    c.objects.link(o)
    return o


def weighted(o):
    m = o.modifiers.new("wn", "WEIGHTED_NORMAL")
    m.keep_sharp = True
    m.weight = 50
    return o


def rounded_box(name, size, rv, rh, c, segv=12, segh=10, loc=(0, 0, 0)):
    """Box with vertical edges rounded by rv and the top/bottom rims by rh (all in metres)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    vert_edges = [e for e in bm.edges if abs((e.verts[0].co - e.verts[1].co).normalized().z) > 0.99]
    if rv > 0:
        bmesh.ops.bevel(bm, geom=vert_edges, offset=rv, segments=segv, profile=0.5, affect='EDGES', clamp_overlap=True)
    bm.normal_update()
    rim = [e for e in bm.edges if len(e.link_faces) == 2 and e.link_faces[0].normal.angle(e.link_faces[1].normal) > math.radians(40)]
    if rh > 0 and rim:
        bmesh.ops.bevel(bm, geom=rim, offset=rh, segments=segh, profile=0.5, affect='EDGES', clamp_overlap=True)
    bmesh.ops.translate(bm, verts=bm.verts, vec=Vector(loc))
    o = obj_from_bm(name, bm, c)
    return weighted(o)


def lathe(name, prof, c, steps=96, loc=(0, 0, 0)):
    """Revolve a list of (r, z) points (open profile, both ends on the axis or closed) around Z."""
    bm = bmesh.new()
    vs = [bm.verts.new((r, 0, z)) for r, z in prof]
    for a, b in zip(vs[:-1], vs[1:]):
        bm.edges.new((a, b))
    bmesh.ops.spin(bm, geom=bm.verts[:] + bm.edges[:], cent=(0, 0, 0), axis=(0, 0, 1), angle=2 * math.pi, steps=steps, use_duplicate=False)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.translate(bm, verts=bm.verts, vec=Vector(loc))
    return obj_from_bm(name, bm, c)


def uvsphere(name, radii, c, loc=(0, 0, 0), seg=96, rings=64):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * radii[0], v.co.y * radii[1], v.co.z * radii[2])) + Vector(loc)
    return obj_from_bm(name, bm, c)


def cylinder(name, r, depth, c, loc=(0, 0, 0), seg=64, bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=depth)
    if bevel:
        rim = [e for e in bm.edges if len(e.link_faces) == 2 and e.link_faces[0].normal.angle(e.link_faces[1].normal) > math.radians(40)]
        bmesh.ops.bevel(bm, geom=rim, offset=bevel, segments=3, profile=0.5, affect='EDGES', clamp_overlap=True)
    bmesh.ops.translate(bm, verts=bm.verts, vec=Vector(loc))
    return weighted(obj_from_bm(name, bm, c))


def half_ring_pts(cx, cy, r, t, top, n=48):
    """Outline of a half annulus (top or bottom half), centre (cx, cy)."""
    pts = []
    a0, a1 = (0, math.pi) if top else (math.pi, 2 * math.pi)
    for k in range(n + 1):
        a = a0 + (a1 - a0) * k / n
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    for k in range(n + 1):
        a = a1 - (a1 - a0) * k / n
        pts.append((cx + (r - t) * math.cos(a), cy + (r - t) * math.sin(a)))
    return pts


def isotype_mesh(name, width, c, sub=1):
    """onda isotype: crest (top half ring) + trough (bottom half ring), flat in XZ, facing -Y.
    Built from the brand geometry: r = 50, t = 8 units, step = 2r - t. Returns (crest, trough)."""
    r, t = 50.0, 8.0
    total = 4 * r - t
    s = width / total
    out = []
    for nm, cx, top in ((name + "_cresta", r, True), (name + "_valle", r + 2 * r - t, False)):
        pts = half_ring_pts(cx - total / 2, 0, r, t, top)
        bm = bmesh.new()
        vs = [bm.verts.new((x * s, 0, y * s)) for x, y in pts]
        f = bm.faces.new(vs)
        bmesh.ops.triangulate(bm, faces=[f])
        bm.normal_update()
        for fc in bm.faces:
            if fc.normal.y > 0:
                fc.normal_flip()
        out.append(obj_from_bm(nm, bm, c, smooth=False))
    return out


def shrink_onto(o, target, offset):
    m = o.modifiers.new("sw", "SHRINKWRAP")
    m.target = target
    m.wrap_method = 'PROJECT'
    m.use_project_y = True
    m.use_negative_direction = True
    m.use_positive_direction = True
    m.offset = offset
    return m


def remesh_flat(o, cuts=40):
    """Grid-subdivide a flat decal so it can follow a curved surface."""
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=6, use_grid_fill=True)
    bm.to_mesh(o.data); bm.free()


# ---------------------------------------------------------------- materials
def node_mat(name):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (600, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (300, 0)
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    return m, nt, bsdf


def set_in(bsdf, key, val):
    if key in bsdf.inputs:
        bsdf.inputs[key].default_value = val


def micro(nt, bsdf, scale, strength, rough_lo=None, rough_hi=None, rough_scale=None):
    """Object-space micro texture: fine bump + low-frequency roughness variation (smudges)."""
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 8
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = strength; bump.inputs["Distance"].default_value = 0.00003
    nt.links.new(nz.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    if rough_lo is not None:
        n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = rough_scale; n2.inputs["Detail"].default_value = 3
        nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = 0.35; mr.inputs["From Max"].default_value = 0.65
        mr.inputs["To Min"].default_value = rough_lo; mr.inputs["To Max"].default_value = rough_hi
        nt.links.new(n2.outputs["Fac"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])


def materials(cw="carbon"):
    M = {}
    base = {"carbon": "#151515", "hueso": "#E9E5DD"}[cw]
    gl = {"carbon": "#0C0C0D", "hueso": "#F1EEE8"}[cw]
    m, nt, b = node_mat("rv_mate_" + cw)
    set_in(b, "Base Color", (*srgb(base), 1)); set_in(b, "Roughness", 0.5); set_in(b, "Specular IOR Level", 0.45)
    micro(nt, b, 9000, 0.05, 0.42, 0.56, 260)
    M["matte"] = m
    m, nt, b = node_mat("rv_brillo_" + cw)
    set_in(b, "Base Color", (*srgb(gl), 1)); set_in(b, "Roughness", 0.07)
    set_in(b, "Coat Weight", 1.0); set_in(b, "Coat Roughness", 0.02)
    micro(nt, b, 5000, 0.006, 0.04, 0.13, 180)
    M["gloss"] = m
    m, nt, b = node_mat("rv_silicona_" + cw)
    set_in(b, "Base Color", (*srgb("#1E1E1F" if cw == "carbon" else "#D8D3CA"), 1)); set_in(b, "Roughness", 0.62)
    set_in(b, "Subsurface Weight", 0.15); set_in(b, "Subsurface Scale", 0.0006); set_in(b, "Sheen Weight", 0.25)
    micro(nt, b, 7000, 0.08)
    M["silicone"] = m
    m, nt, b = node_mat("rv_malla")
    set_in(b, "Base Color", (*srgb("#3A3A3C"), 1)); set_in(b, "Metallic", 1.0); set_in(b, "Roughness", 0.38)
    tc = nt.nodes.new("ShaderNodeTexCoord"); vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 3200; vor.feature = 'F1'
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].position = 0.25; ramp.color_ramp.elements[1].position = 0.32
    nt.links.new(vor.outputs["Distance"], ramp.inputs["Fac"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = 'RGBA'
    mix.inputs["A"].default_value = (0.002, 0.002, 0.002, 1); mix.inputs["B"].default_value = (*srgb("#4A4A4C"), 1)
    nt.links.new(ramp.outputs["Color"], mix.inputs["Factor"]); nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Distance"].default_value = 0.0001
    nt.links.new(ramp.outputs["Color"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    M["mesh"] = m
    m, nt, b = node_mat("rv_oro")
    set_in(b, "Base Color", (1.0, 0.72, 0.38, 1)); set_in(b, "Metallic", 1.0); set_in(b, "Roughness", 0.22)
    M["gold"] = m
    m, nt, b = node_mat("rv_metal")
    set_in(b, "Base Color", (0.62, 0.62, 0.63, 1)); set_in(b, "Metallic", 1.0); set_in(b, "Roughness", 0.18)
    M["metal"] = m
    m, nt, b = node_mat("rv_hueco")
    set_in(b, "Base Color", (0.002, 0.002, 0.002, 1)); set_in(b, "Roughness", 0.7)
    M["hole"] = m
    m, nt, b = node_mat("rv_sensor")
    set_in(b, "Base Color", (0.004, 0.004, 0.005, 1)); set_in(b, "Roughness", 0.04); set_in(b, "Coat Weight", 1.0)
    M["sensor"] = m
    m, nt, b = node_mat("rv_print_" + cw)
    set_in(b, "Base Color", (*srgb("#0A0A0A" if cw == "carbon" else "#1C1B19"), 1)); set_in(b, "Roughness", 0.1); set_in(b, "Coat Weight", 1.0); set_in(b, "Coat Roughness", 0.04)
    M["print"] = m
    m, nt, b = node_mat("rv_print_rojo")
    set_in(b, "Base Color", (*srgb("#B3322A"), 1)); set_in(b, "Roughness", 0.16); set_in(b, "Coat Weight", 0.8); set_in(b, "Coat Roughness", 0.05)
    M["red"] = m
    m, nt, b = node_mat("rv_led")
    set_in(b, "Base Color", (0.9, 0.92, 0.95, 1)); set_in(b, "Roughness", 0.25)
    set_in(b, "Emission Color", (0.86, 0.92, 1.0, 1)); set_in(b, "Emission Strength", 0.0)
    M["led"] = m
    return M


def setm(o, m):
    o.data.materials.clear(); o.data.materials.append(m)
'''
MOD = r'''import bpy, bmesh, math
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
'''
import bpy
for nm, src in (("rv_lib", LIB), ("rv_model", MOD)):
    t = bpy.data.texts.get(nm) or bpy.data.texts.new(nm)
    t.clear(); t.write(src)
result = {"ok": [len(bpy.data.texts["rv_lib"].as_string()), len(bpy.data.texts["rv_model"].as_string())]}
