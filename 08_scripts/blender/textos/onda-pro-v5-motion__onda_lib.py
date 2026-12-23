
import bpy, bmesh, math
from mathutils import Vector, Matrix, Euler

MM = 0.001


def srgb(h, a=1.0):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in c) + (a,)


def coll(name, parent=None):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(c)
    return c


def link_to(o, c):
    for uc in list(o.users_collection):
        uc.objects.unlink(o)
    c.objects.link(o)
    return o


def mat(name, base, rough=0.4, metal=0.0, coat=0.0, sss=0.0, sheen=0.0, transm=0.0, bump=None, ior=1.45):
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = srgb(base)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    p.inputs["IOR"].default_value = ior
    if coat:
        p.inputs["Coat Weight"].default_value = coat
        p.inputs["Coat Roughness"].default_value = 0.08
    if sss:
        p.inputs["Subsurface Weight"].default_value = sss
        p.inputs["Subsurface Radius"].default_value = (1.0, 0.8, 0.6)
        p.inputs["Subsurface Scale"].default_value = 0.002
    if sheen:
        p.inputs["Sheen Weight"].default_value = sheen
    if transm:
        p.inputs["Transmission Weight"].default_value = transm
    if bump:
        kind, scale, strength = bump
        for n in [n for n in nt.nodes if n.name.startswith("ondaBump")]:
            nt.nodes.remove(n)
        tc = nt.nodes.new("ShaderNodeTexCoord"); tc.name = "ondaBumpTC"
        if kind == "perforado":
            tx = nt.nodes.new("ShaderNodeTexVoronoi"); tx.name = "ondaBumpTex"
            tx.feature = "DISTANCE_TO_EDGE"
            tx.inputs["Scale"].default_value = scale
            nt.links.new(tc.outputs["Object"], tx.inputs["Vector"])
            out = tx.outputs["Distance"]
        elif kind == "cepillado":
            tx = nt.nodes.new("ShaderNodeTexNoise"); tx.name = "ondaBumpTex"
            tx.inputs["Scale"].default_value = scale
            tx.inputs["Detail"].default_value = 8
            mp = nt.nodes.new("ShaderNodeMapping"); mp.name = "ondaBumpMap"
            mp.inputs["Scale"].default_value = (1, 1, 60)
            nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
            nt.links.new(mp.outputs["Vector"], tx.inputs["Vector"])
            out = tx.outputs["Fac"]
        else:
            tx = nt.nodes.new("ShaderNodeTexNoise"); tx.name = "ondaBumpTex"
            tx.inputs["Scale"].default_value = scale
            tx.inputs["Detail"].default_value = 12
            nt.links.new(tc.outputs["Object"], tx.inputs["Vector"])
            out = tx.outputs["Fac"]
        bp = nt.nodes.new("ShaderNodeBump"); bp.name = "ondaBumpNode"
        bp.inputs["Strength"].default_value = strength
        bp.inputs["Distance"].default_value = 0.0002
        nt.links.new(out, bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    return m


def setm(o, m):
    o.data.materials.clear()
    o.data.materials.append(m)
    return o


def shade(o, angle=40):
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def bevel(o, w, segs=6, angle=35, profile=0.5):
    b = o.modifiers.new("bevel", "BEVEL")
    b.width = w
    b.segments = segs
    b.limit_method = "ANGLE"
    b.angle_limit = math.radians(angle)
    b.profile = profile
    return o


def subsurf(o, lv=2):
    s = o.modifiers.new("sub", "SUBSURF")
    s.levels = lv
    s.render_levels = lv
    return o


def cyl(name, r, depth, loc=(0, 0, 0), rot=(0, 0, 0), verts=64, c=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name
    if c: link_to(o, c)
    return o


def box(name, size, loc=(0, 0, 0), rot=(0, 0, 0), c=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if c: link_to(o, c)
    return o


def sphere(name, r, loc=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0), c=None, seg=64, ring=32):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=ring, radius=r, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name
    o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if c: link_to(o, c)
    return o


def torus(name, R, r, loc=(0, 0, 0), rot=(0, 0, 0), c=None, maj=128, mino=16):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=maj, minor_segments=mino, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name
    if c: link_to(o, c)
    return o


def lathe(name, profile, axis_steps=96, c=None):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    rings = []
    for k in range(axis_steps):
        a = 2 * math.pi * k / axis_steps
        rings.append([bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for r, z in profile])
    for k in range(axis_steps):
        A, Bn = rings[k], rings[(k + 1) % axis_steps]
        for i in range(len(profile) - 1):
            bm.faces.new((A[i], A[i + 1], Bn[i + 1], Bn[i]))
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    (c or bpy.context.scene.collection).objects.link(o)
    return shade(o, 60)


def boolean(target, cutter, op="DIFFERENCE", apply=True):
    m = target.modifiers.new("bool_" + cutter.name, "BOOLEAN")
    m.operation = op
    m.object = cutter
    m.solver = "EXACT"
    if apply:
        bpy.context.view_layer.objects.active = target
        bpy.ops.object.modifier_apply(modifier=m.name)
        cutter.hide_render = True
        cutter.hide_viewport = True
    return target
