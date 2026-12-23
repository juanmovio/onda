import bpy, math
from mathutils import Vector, Matrix

D = bpy.data
sc = D.scenes["linea"]
FPS = 30
SHOTS = {"sombra": (1, 90), "uno": (91, 210), "pro": (211, 330), "ola": (331, 450), "final": (499, 600)}
T0 = {"sombra": 0.0, "uno": 3.0, "pro": 7.0, "ola": 11.0, "final": 16.6}
P_OLA, P_PRO, P_UNO = D.objects["L_ola"], D.objects["L_pro"], D.objects["L_uno"]
P_OLA.location = (-0.25, -0.05, 0.041); P_OLA.rotation_euler = (0, 0, math.radians(-10))
P_PRO.location = (0.0, 0.12, 0.215); P_PRO.rotation_euler = (0, 0, math.radians(0))
P_UNO.location = (0.235, -0.12, 0.0); P_UNO.rotation_euler = (0, 0, math.radians(22))
bpy.context.view_layer.update()


def W(inst, local):
    return inst.matrix_world @ Vector(local)


cam = D.objects["L_cam"]
LN = ("L_clave", "L_tira_d", "L_tira_i", "L_cenital", "L_rojo")
LIGHTS = {n: D.objects[n] for n in LN}
BASE = {"L_clave": 140, "L_tira_d": 90, "L_tira_i": 90, "L_cenital": 40, "L_rojo": 60}
HOME = {"L_clave": Vector((-0.9, -1.1, 1.0)), "L_tira_d": Vector((1.1, 0.8, 0.35)), "L_tira_i": Vector((-1.2, 0.9, 0.4)),
        "L_cenital": Vector((0, 0.2, 1.6)), "L_rojo": Vector((0.0, 1.2, 0.05))}
SW = D.objects["L_barrido"]
CEN = Vector((0.0, 0.03, 0.09))
WBG = next(x for x in sc.world.node_tree.nodes if x.type == 'BACKGROUND').inputs["Strength"]
PUMP = {1: [D.objects[n] for n in ("ola_diafragma_d", "ola_iso_cresta_d", "ola_iso_valle_d")],
        -1: [D.objects[n] for n in ("ola_diafragma_i", "ola_iso_cresta_i", "ola_iso_valle_i")]}
RING = next(n for n in D.materials["pro_aro_led"].node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs["Emission Strength"]
OLED = next(n for n in D.materials["ola_led_blanco"].node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs["Emission Strength"]


def sm(u):
    u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)


def key_cam(f, pos, tgt, lens, fstop):
    pos, tgt = Vector(pos), Vector(tgt)
    cam.location = pos; cam.rotation_euler = (tgt - pos).to_track_quat('-Z', 'Y').to_euler()
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
    cam.data.lens = lens; cam.data.keyframe_insert("lens", frame=f)
    cam.data.dof.focus_distance = (tgt - pos).length; cam.data.dof.keyframe_insert("focus_distance", frame=f)
    cam.data.dof.aperture_fstop = fstop; cam.data.dof.keyframe_insert("aperture_fstop", frame=f)


def move(f0, f1, p0, t0, p1, t1, lens0, lens1, fstop):
    f = f0
    while True:
        e = sm((f - f0) / (f1 - f0))
        key_cam(f, Vector(p0).lerp(Vector(p1), e), Vector(t0).lerp(Vector(t1), e), lens0 + (lens1 - lens0) * e, fstop)
        if f >= f1:
            break
        f = min(f1, f + 2)


def orbit(f0, f1, tgt, phi0, phi1, el0, el1, r0, r1, lens, fstop, tgt1=None):
    f = f0
    while True:
        e = sm((f - f0) / (f1 - f0))
        tg = Vector(tgt) if tgt1 is None else Vector(tgt).lerp(Vector(tgt1), e)
        phi, el, r = math.radians(phi0 + (phi1 - phi0) * e), math.radians(el0 + (el1 - el0) * e), r0 + (r1 - r0) * e
        pos = tg + Vector((math.sin(phi) * math.cos(el), -math.cos(phi) * math.cos(el), math.sin(el))) * r
        key_cam(f, pos, tg, lens, fstop)
        if f >= f1:
            break
        f = min(f1, f + 2)


def key_light(n, f, e, loc=None, tgt=None):
    o = LIGHTS[n]
    o.data.energy = e; o.data.keyframe_insert("energy", frame=f)
    o.location = loc if loc is not None else HOME[n]; o.keyframe_insert("location", frame=f)
    t = Vector(tgt) if tgt is not None else CEN
    o.rotation_euler = (t - o.location).to_track_quat('-Z', 'Y').to_euler(); o.keyframe_insert("rotation_euler", frame=f)


def key_val(sock, f, v):
    sock.default_value = v; sock.keyframe_insert("default_value", frame=f)


def dark(f):
    for n in LN:
        key_light(n, f, 0.0)
    key_val(WBG, f, 0.0)


def sweep(f0, f1, a, b, tgt, energy, size_y=1.0, fade=8):
    SW.data.size = 0.015; SW.data.size_y = size_y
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
    for f in range(f0, f1 + 1):
        t = t0 + (f - f0) / FPS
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
    for m in ("pro_aro_led", "ola_led_blanco"):
        D.materials[m].node_tree.animation_data_clear()


BEATS = [(13.282, 0.5), (13.682, 0.77), (14.147, 0.54), (14.541, 0.56), (14.925, 0.58), (16.6, 1.2), (17.003, 0.55), (17.432, 0.58), (17.845, 0.53), (18.268, 0.58), (18.889, 0.69), (19.708, 0.69)]


def build(beats=None):
    clear()
    beats = beats if beats is not None else BEATS
    SW.data.energy = 0; SW.data.keyframe_insert("energy", frame=1)
    key_val(RING, 1, 0.0); key_val(OLED, 1, 0.0)
    UNO = W(P_UNO, (0, 0, 0.055))
    PRO = W(P_PRO, (0, 0, -0.03))
    OLA = W(P_OLA, (0, 0, 0))
    # 1 sombra (0-3 s)
    f0, f1 = SHOTS["sombra"]
    dark(f0)
    move(f0, f1, CEN + Vector((0.02, -1.55, 0.22)), CEN + Vector((0, 0, -0.01)),
         CEN + Vector((0.0, -1.38, 0.26)), CEN + Vector((0, 0, 0.0)), 50, 50, 8)
    sweep(f0 + 4, f1, CEN + Vector((-1.0, 0.9, 0.55)), CEN + Vector((1.0, 0.9, 0.55)), CEN, 70.0, 1.6, fade=16)
    key_light("L_rojo", f0, 0.0); key_light("L_rojo", f1, 22.0)
    pump(f0, f1, 0.0, [])
    # 2 uno (3-7 s)
    f0, f1 = SHOTS["uno"]
    dark(f0)
    orbit(f0, f1, UNO + Vector((0, 0, 0.004)), 34, 12, 12, 8, 0.33, 0.29, 70, 4.5, tgt1=UNO + Vector((0, 0, 0.0)))
    sweep(f0, f1, UNO + Vector((-0.35, 0.30, 0.35)), UNO + Vector((0.35, 0.30, 0.35)), UNO, 14.0, 0.5, fade=10)
    key_light("L_tira_d", f0, 18.0, UNO + Vector((0.5, 0.35, 0.10)), UNO)
    key_light("L_tira_i", f0, 12.0, UNO + Vector((-0.5, 0.40, 0.12)), UNO)
    key_light("L_rojo", f0, 10.0, UNO + Vector((0.0, 0.5, -0.03)), UNO)
    key_light("L_clave", f0, 0.0, UNO + Vector((-0.4, -0.5, 0.4)), UNO)
    key_light("L_clave", f1, 6.0, UNO + Vector((-0.4, -0.5, 0.4)), UNO)
    pump(f0, f1, 0.0, [])
    # 3 pro (7-11 s)
    f0, f1 = SHOTS["pro"]
    dark(f0)
    CUP = W(P_PRO, (0.095, 0, -0.10)); BAND = W(P_PRO, (0.05, 0, 0.07))
    move(f0, f1, CUP + Vector((0.30, -0.33, 0.02)), CUP, BAND + Vector((0.20, -0.40, 0.06)), BAND + Vector((-0.02, 0, 0)), 65, 60, 5.0)
    sweep(f0, f1, PRO + Vector((-0.5, -0.4, 0.6)), PRO + Vector((0.6, -0.3, -0.1)), PRO, 3.0, 0.8, fade=8)
    key_light("L_tira_d", f0, 11.0, PRO + Vector((0.8, 0.5, 0.10)), PRO)
    key_light("L_tira_i", f0, 7.0, PRO + Vector((-0.8, 0.6, 0.15)), PRO)
    key_light("L_rojo", f0, 14.0, PRO + Vector((0.2, 0.7, -0.25)), PRO)
    key_val(RING, f0, 0.0); key_val(RING, f0 + 40, 0.0); key_val(RING, f0 + 52, 9.0); key_val(RING, f1, 9.0); key_val(RING, f1 + 1, 0.0)
    pump(f0, f1, 0.0, [])
    # 4 ola (11-15 s)
    f0, f1 = SHOTS["ola"]
    dark(f0)
    E = W(P_OLA, (0.106, 0, 0.004)); M = W(P_OLA, (0.0, -0.046, 0.006))
    move(f0, f1, M + Vector((-0.10, -0.22, 0.05)), M, E + Vector((0.20, -0.22, 0.05)), E, 55, 50, 5.6)
    sweep(f0, f1, OLA + Vector((-0.4, -0.2, 0.5)), OLA + Vector((0.5, -0.1, -0.1)), OLA, 3.5, 0.7, fade=8)
    key_light("L_tira_d", f0, 16.0, OLA + Vector((0.7, 0.4, 0.2)), OLA)
    key_light("L_rojo", f0, 14.0, OLA + Vector((0.35, 0.5, -0.02)), OLA)
    pump(f0, f1, T0["ola"], [b for b in beats if T0["ola"] - 0.5 <= b[0] <= T0["ola"] + 4.2], amp=2.2)
    # 5 final (16.6-20 s)
    f0, f1 = SHOTS["final"]
    move(f0, f1, CEN + Vector((0.08, -1.52, 0.30)), CEN + Vector((0.02, 0, -0.07)),
         CEN + Vector((0.01, -1.40, 0.27)), CEN + Vector((0.0, 0, -0.065)), 50, 50, 9)
    dark(f0)
    key_light("L_tira_d", f0 + 2, 0.0); key_light("L_tira_d", f0 + 14, BASE["L_tira_d"])
    key_light("L_tira_i", f0 + 6, 0.0); key_light("L_tira_i", f0 + 18, BASE["L_tira_i"])
    key_light("L_rojo", f0 + 4, 0.0); key_light("L_rojo", f0 + 16, BASE["L_rojo"])
    key_light("L_clave", f0 + 30, 0.0); key_light("L_clave", f0 + 56, BASE["L_clave"])
    key_light("L_cenital", f0 + 36, 0.0); key_light("L_cenital", f0 + 60, BASE["L_cenital"])
    key_val(WBG, f0 + 30, 0.0); key_val(WBG, f0 + 70, 0.03)
    key_val(RING, f0, 0.0); key_val(RING, f0 + 36, 0.0); key_val(RING, f0 + 42, 14.0); key_val(RING, f0 + 56, 7.0)
    key_val(OLED, f0 + 36, 0.0); key_val(OLED, f0 + 42, 14.0); key_val(OLED, f0 + 56, 6.0)
    pump(f0, f1, T0["final"], [b for b in beats if b[0] >= T0["final"] - 0.3], amp=2.0)
    for idb in [cam, cam.data, SW, SW.data] + PUMP[1] + PUMP[-1]:
        ad = idb.animation_data
        if not ad or not ad.action:
            continue
        act = ad.action
        fcs = list(act.fcurves) if hasattr(act, "fcurves") and len(act.fcurves) else \
            [fc for l in act.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
        for fc in fcs:
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'
    sc.frame_start, sc.frame_end = 1, 600
    return True
