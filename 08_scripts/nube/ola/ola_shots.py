import bpy, math
from mathutils import Vector

sc = bpy.data.scenes["ola"]
bpy.context.window.scene = sc
sc.render.fps = 30
SHOTS = {"sombra": (1, 78), "malla": (101, 160), "punta": (181, 240), "final": (401, 502)}
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
sc.render.film_transparent = True
sc.cycles.samples = 48; sc.cycles.use_denoising = True
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
fl = bpy.data.objects["ola_fondo"]; fl.is_shadow_catcher = True

cam = bpy.data.objects.get("ola_cam_anim")
if cam is None:
    cam = bpy.data.objects.new("ola_cam_anim", bpy.data.cameras.new("ola_cam_anim")); sc.collection.objects.link(cam)
cam.data.clip_start = 0.004; cam.data.dof.use_dof = True; cam.data.sensor_fit = 'AUTO'
sc.camera = cam
LN = ("ola_clave", "ola_tira_d", "ola_tira_i", "ola_cenital", "ola_rojo")
LIGHTS = {n: bpy.data.objects[n] for n in LN}
BASE = {"ola_clave": 22, "ola_tira_d": 22, "ola_tira_i": 24, "ola_cenital": 8, "ola_rojo": 6}
HOME = {n: LIGHTS[n].location.copy() for n in LN}
SW = bpy.data.objects.get("ola_barrido")
if SW is None:
    ld = bpy.data.lights.new("ola_barrido", 'AREA'); ld.shape = 'RECTANGLE'; ld.size = 0.012; ld.size_y = 0.6
    SW = bpy.data.objects.new("ola_barrido", ld); bpy.data.collections["ola_luces"].objects.link(SW)
WBG = next(x for x in sc.world.node_tree.nodes if x.type == 'BACKGROUND').inputs["Strength"]
LED = next(n for n in bpy.data.materials["ola_led_blanco"].node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs["Emission Strength"]
PUMP = {1: [bpy.data.objects[n] for n in ("ola_diafragma_d", "ola_iso_cresta_d", "ola_iso_valle_d")],
        -1: [bpy.data.objects[n] for n in ("ola_diafragma_i", "ola_iso_cresta_i", "ola_iso_valle_i")]}


def sm(u):
    u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)


def key_cam(f, pos, tgt, lens, fstop):
    pos, tgt = Vector(pos), Vector(tgt)
    cam.location = pos; cam.rotation_euler = (tgt - pos).to_track_quat('-Z', 'Y').to_euler()
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
    cam.data.lens = lens; cam.data.keyframe_insert("lens", frame=f)
    cam.data.dof.focus_distance = (tgt - pos).length; cam.data.dof.keyframe_insert("focus_distance", frame=f)
    cam.data.dof.aperture_fstop = fstop; cam.data.dof.keyframe_insert("aperture_fstop", frame=f)


def move(f0, f1, p0, t0, p1, t1, lens, fstop):
    f = f0
    while True:
        e = sm((f - f0) / (f1 - f0))
        key_cam(f, Vector(p0).lerp(Vector(p1), e), Vector(t0).lerp(Vector(t1), e), lens, fstop)
        if f >= f1:
            break
        f = min(f1, f + 2)


def orbit(f0, f1, tgt, phi0, phi1, el0, el1, r0, r1, lens, fstop):
    f = f0
    while True:
        e = sm((f - f0) / (f1 - f0))
        phi, el, r = math.radians(phi0 + (phi1 - phi0) * e), math.radians(el0 + (el1 - el0) * e), r0 + (r1 - r0) * e
        pos = Vector(tgt) + Vector((math.sin(phi) * math.cos(el), -math.cos(phi) * math.cos(el), math.sin(el))) * r
        key_cam(f, pos, tgt, lens, fstop)
        if f >= f1:
            break
        f = min(f1, f + 2)


def key_light(n, f, e, loc=None):
    o = LIGHTS[n]
    o.data.energy = e; o.data.keyframe_insert("energy", frame=f)
    o.location = loc if loc is not None else HOME[n]; o.keyframe_insert("location", frame=f)
    o.rotation_euler = (Vector((0, 0, 0.0)) - o.location).to_track_quat('-Z', 'Y').to_euler(); o.keyframe_insert("rotation_euler", frame=f)


def key_world(f, v):
    WBG.default_value = v; WBG.keyframe_insert("default_value", frame=f)


def key_led(f, v):
    LED.default_value = v; LED.keyframe_insert("default_value", frame=f)


def dark(f):
    for n in LN:
        key_light(n, f, 0.0)
    key_world(f, 0.0)


def sweep(f0, f1, a, b, tgt, energy, fade=8):
    f = f0
    while True:
        u = (f - f0) / (f1 - f0)
        p = Vector(a).lerp(Vector(b), sm(u))
        SW.location = p; SW.rotation_euler = (Vector(tgt) - p).to_track_quat('-Z', 'Y').to_euler()
        SW.keyframe_insert("location", frame=f); SW.keyframe_insert("rotation_euler", frame=f)
        k = min(1.0, (f - f0) / fade, (f1 - f) / fade) if fade else 1.0
        SW.data.energy = energy * max(0.0, k); SW.data.keyframe_insert("energy", frame=f)
        if f >= f1:
            break
        f = min(f1, f + 2)


def pump(f0, f1, t0, hits, amp=1.6):
    """passive radiators breathe out on each hit (seconds in edit time), decaying; t0 = edit time of frame f0"""
    for f in range(f0, f1 + 1):
        t = t0 + (f - f0) / 30.0
        x = 0.0
        for th, g in hits:
            dt = t - th
            if dt >= 0:
                x += g * math.sin(dt * 2 * math.pi * 6.0) * math.exp(-dt * 7.0)
        for sx, objs in PUMP.items():
            for o in objs:
                o.location = (sx * amp * 0.001 * x, 0, 0); o.keyframe_insert("location", frame=f)


def clear():
    for o in [cam, SW] + list(LIGHTS.values()) + PUMP[1] + PUMP[-1]:
        o.animation_data_clear()
        if getattr(o, "data", None) is not None and hasattr(o.data, "animation_data_clear"):
            o.data.animation_data_clear()
    sc.world.node_tree.animation_data_clear()
    bpy.data.materials["ola_led_blanco"].node_tree.animation_data_clear()


HEART = [(t, 1.0 if k % 2 == 0 else 0.6) for k, t in enumerate([2.6, 2.8, 3.6, 3.8, 4.6, 4.8, 5.6, 5.8])]


def build():
    clear()
    SW.data.size = 0.012; SW.data.size_y = 0.6
    SW.data.energy = 0; SW.data.keyframe_insert("energy", frame=1)
    C = Vector((0.0, 0.0, 0.0))
    # ---- 1 sombra: the speaker in the dark, a back light draws its outline
    f0, f1 = SHOTS["sombra"]
    dark(f0); key_led(f0, 0.0)
    orbit(f0, f1, C + Vector((0, 0, 0.005)), -32, -20, 6, 10, 0.98, 0.84, 50, 9)
    sweep(f0 + 4, f1, C + Vector((-0.6, 0.55, 0.40)), C + Vector((0.6, 0.55, 0.40)), C, 9.0, fade=16)
    key_light("ola_rojo", f0, 0.0, Vector((0.0, 0.6, -0.02))); key_light("ola_rojo", f1, 3.0, Vector((0.0, 0.6, -0.02)))
    pump(f0, f1, 0.0, [])
    # ---- 2 malla: the fabric, a grazing strip light reveals the relief
    f0, f1 = SHOTS["malla"]
    dark(f0)
    T = Vector((0.03, -0.044, 0.004))
    move(f0, f1, T + Vector((0.07, -0.21, 0.05)), T, T + Vector((0.02, -0.19, 0.03)), T + Vector((-0.01, 0, 0)), 70, 5.6)
    sweep(f0, f1, T + Vector((-0.12, -0.06, 0.30)), T + Vector((0.20, -0.06, -0.25)), T, 7.0, fade=8)
    key_light("ola_tira_d", f0, 0.0, Vector((0.7, 0.45, 0.25))); key_light("ola_tira_d", f1, 8.0, Vector((0.7, 0.45, 0.25)))
    pump(f0, f1, 2.6, HEART)
    # ---- 3 punta: the passive radiator, it pumps with the heartbeat
    f0, f1 = SHOTS["punta"]
    dark(f0)
    E = Vector((0.106, 0.0, 0.004))
    move(f0, f1, E + Vector((0.27, -0.20, 0.07)), E, E + Vector((0.23, -0.13, 0.04)), E + Vector((0, 0.004, 0)), 60, 6.3)
    sweep(f0, f1, E + Vector((0.25, -0.35, 0.30)), E + Vector((0.25, 0.35, 0.30)), E, 6.0, fade=8)
    key_light("ola_rojo", f0, 5.0, Vector((0.35, 0.5, -0.02)))
    pump(f0, f1, 4.6, HEART, amp=2.2)
    # ---- 4 final: rims, then the key: the whole speaker; the radiators kick on the hit (9.43)
    f0, f1 = SHOTS["final"]
    orbit(f0, f1, C + Vector((0, 0, -0.045)), 24, 10, 12, 8, 1.0, 0.92, 50, 11)
    dark(f0); key_led(f0, 0.0)
    key_light("ola_tira_d", f0 + 2, 0.0); key_light("ola_tira_d", f0 + 14, BASE["ola_tira_d"])
    key_light("ola_tira_i", f0 + 6, 0.0); key_light("ola_tira_i", f0 + 18, BASE["ola_tira_i"])
    key_light("ola_rojo", f0 + 4, 0.0); key_light("ola_rojo", f0 + 16, 8.0)
    key_led(f0 + 30, 0.0); key_led(f0 + 37, 14.0); key_led(f0 + 48, 6.0)
    key_light("ola_clave", f0 + 34, 0.0); key_light("ola_clave", f0 + 58, BASE["ola_clave"])
    key_light("ola_cenital", f0 + 40, 0.0); key_light("ola_cenital", f0 + 62, BASE["ola_cenital"])
    key_world(f0 + 34, 0.0); key_world(f0 + 70, 0.05)
    pump(f0, f1, 8.2, [(8.2, 0.7), (9.43, 1.4), (10.43, 0.6), (10.63, 0.4)], amp=2.0)
    # interpolation: linear for camera, sweep, pump
    n = 0
    for idb in [cam, cam.data, SW, SW.data] + PUMP[1] + PUMP[-1]:
        ad = idb.animation_data
        if not ad or not ad.action:
            continue
        act = ad.action
        fcs = list(act.fcurves) if hasattr(act, "fcurves") else [fc for l in act.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
        for fc in fcs:
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'; n += 1
    sc.frame_start, sc.frame_end = 1, 502
    return n
