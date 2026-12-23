import bpy, bmesh, math
exec(bpy.data.texts["onda_lib"].as_string())
from mathutils import Vector

D = MM
BG = globals().get("BG", "#E6E2DA")
GAIN = globals().get("GAIN", 1.0)


def studio(name="estudio"):
    c = coll(name)
    for o in list(c.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    me = bpy.data.meshes.new("ciclorama")
    bm = bmesh.new()
    prof = [(-0.6 + i * 0.04, 0.0) for i in range(15)]
    for i in range(25):
        a = math.pi / 2 * i / 24
        prof.append((0.25 * math.sin(a), 0.25 - 0.25 * math.cos(a)))
    prof += [(0.25, 0.25 + i * 0.1) for i in range(1, 8)]
    rows = [[bm.verts.new((xx, py, pz)) for py, pz in prof] for xx in (-1.2, 1.2)]
    for i in range(len(prof) - 1):
        bm.faces.new((rows[0][i], rows[0][i + 1], rows[1][i + 1], rows[1][i]))
    bm.to_mesh(me); bm.free()
    cyc = bpy.data.objects.new("ciclorama", me); c.objects.link(cyc)
    for p in me.polygons:
        p.use_smooth = True
    cyc.location = (0, 0.12, 0)
    setm(cyc, mat("fondo_estudio", BG, rough=0.85))

    def area(n, loc, size, power, target=(0, 0, 0.012), color=(1, 0.985, 0.96), spread=None):
        ld = bpy.data.lights.new(n, "AREA"); ld.shape = "RECTANGLE"
        ld.size, ld.size_y = size; ld.energy = power; ld.color = color
        if spread:
            ld.spread = spread
        o = bpy.data.objects.new(n, ld); c.objects.link(o)
        o.location = loc
        o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        return o

    area("clave", (-0.28, -0.22, 0.30), (0.35, 0.22), 3.2 * GAIN)
    area("contra", (0.25, 0.28, 0.22), (0.16, 0.16), 1.8 * GAIN, color=(1.0, 0.95, 0.9))
    area("relleno", (0.30, -0.30, 0.06), (0.4, 0.3), 0.7 * GAIN)
    area("cenital", (0.0, 0.02, 0.45), (0.3, 0.3), 1.1 * GAIN)
    area("raya", (-0.10, 0.26, 0.10), (0.4, 0.015), 0.9 * GAIN)

    w = bpy.data.worlds.get("mundo") or bpy.data.worlds.new("mundo")
    bpy.context.scene.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = srgb("#C8C3BA")
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.12 * GAIN
    return c


def camera(name, loc, target, lens=100, fstop=None, focus=None):
    cd = bpy.data.cameras.get(name) or bpy.data.cameras.new(name)
    o = bpy.data.objects.get(name)
    if o is None:
        o = bpy.data.objects.new(name, cd); coll("camaras").objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cd.lens = lens
    cd.clip_start = 0.001
    if fstop:
        cd.dof.use_dof = True
        cd.dof.aperture_fstop = fstop
        cd.dof.focus_distance = focus or (Vector(target) - Vector(loc)).length
    else:
        cd.dof.use_dof = False
    bpy.context.scene.camera = o
    return o


def render_settings(samples=256, res=(2000, 1500)):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "GPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 10
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = "PNG"
