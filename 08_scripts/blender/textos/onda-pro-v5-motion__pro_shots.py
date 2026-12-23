import bpy, math
from mathutils import Vector, Euler

sc = bpy.data.scenes["pro"]
bpy.context.window.scene = sc
FPS = 30
sc.render.fps = FPS
SHOTS = {"encendido": (1, 66), "revelado": (101, 226), "vincha": (301, 334), "mic": (351, 384),
         "led": (401, 434), "usb": (451, 484), "giro": (501, 596), "final": (601, 720)}
cam = bpy.data.objects.get("pro_cam_anim")
if cam is None:
    cam = bpy.data.objects.new("pro_cam_anim", bpy.data.cameras.new("pro_cam_anim")); sc.collection.objects.link(cam)
cam.data.clip_start = 0.005; cam.data.dof.use_dof = True; cam.data.sensor_fit = 'AUTO'
sc.camera = cam
ROOT, DROOT = bpy.data.objects["onda_pro"], bpy.data.objects["onda_pro_dongle"]
HEAD = [o for o in bpy.data.collections["onda_pro"].all_objects if o.type == 'MESH']
DONG = [o for o in bpy.data.collections["onda_pro_dongle"].all_objects if o.type == 'MESH']
LN = ("pro_clave", "pro_tira_der", "pro_tira_izq", "pro_cenital", "pro_rojo", "pro_relleno")
LIGHTS = {n: bpy.data.objects[n] for n in LN}
BASE = {"pro_clave": 40, "pro_tira_der": 30, "pro_tira_izq": 22, "pro_cenital": 16, "pro_rojo": 12, "pro_relleno": 6}
HOME = {n: LIGHTS[n].location.copy() for n in LN}
DHOME = DROOT.location.copy()


# ---------------- LED: sweep (barrido) + gain on the emission of each LED material
def led_rig(mname):
    m = bpy.data.materials[mname]; nt = m.node_tree; N = nt.nodes; L = nt.links
    if "barrido" in N:
        return N["barrido"], N["ganancia"]
    img = next(n for n in N if n.type == 'TEX_IMAGE')
    cmb = img.inputs[0].links[0].from_node
    u = cmb.inputs[0].links[0].from_socket
    bar = N.new("ShaderNodeValue"); bar.name = "barrido"; bar.outputs[0].default_value = 1.0
    gan = N.new("ShaderNodeValue"); gan.name = "ganancia"; gan.outputs[0].default_value = 1.0
    sub = N.new("ShaderNodeMath"); sub.operation = 'SUBTRACT'; L.new(bar.outputs[0], sub.inputs[0]); L.new(u, sub.inputs[1])
    msk = N.new("ShaderNodeMath"); msk.operation = 'MULTIPLY'; msk.use_clamp = True; L.new(sub.outputs[0], msk.inputs[0]); msk.inputs[1].default_value = 30.0
    tot = N.new("ShaderNodeMath"); tot.operation = 'MULTIPLY'; L.new(msk.outputs[0], tot.inputs[0]); L.new(gan.outputs[0], tot.inputs[1])
    for em in [n for n in N if n.type == 'EMISSION']:
        src = em.inputs["Strength"].links[0].from_socket
        mul = N.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'
        L.new(src, mul.inputs[0]); L.new(tot.outputs[0], mul.inputs[1]); L.new(mul.outputs[0], em.inputs["Strength"])
    return bar, gan


RIGS = {k: led_rig(k) for k in ("pro_placa_led_1", "pro_placa_led_-1", "pro_dongle_led")}


def key_led(names, f, bar=None, gan=None):
    for nm in names:
        b, g = RIGS[nm]
        if bar is not None:
            b.outputs[0].default_value = bar; b.outputs[0].keyframe_insert("default_value", frame=f)
        if gan is not None:
            g.outputs[0].default_value = gan; g.outputs[0].keyframe_insert("default_value", frame=f)


CUPS = ("pro_placa_led_1", "pro_placa_led_-1")
ALL = CUPS + ("pro_dongle_led",)


# ---------------- helpers
def clear():
    for o in [cam, ROOT, DROOT] + HEAD + DONG + list(LIGHTS.values()):
        o.animation_data_clear()
        if getattr(o, "data", None) is not None and hasattr(o.data, "animation_data_clear"):
            o.data.animation_data_clear()
    for nm in RIGS:
        bpy.data.materials[nm].node_tree.animation_data_clear()


def vis(objs, f, on):
    for o in objs:
        o.hide_render = not on; o.keyframe_insert("hide_render", frame=f)


def key_cam(f, pos, tgt, lens=50, fstop=11, focus=None):
    pos, tgt = Vector(pos), Vector(tgt)
    cam.location = pos; cam.rotation_euler = (tgt - pos).to_track_quat('-Z', 'Y').to_euler()
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
    cam.data.lens = lens; cam.data.keyframe_insert("lens", frame=f)
    cam.data.dof.focus_distance = focus if focus else (tgt - pos).length; cam.data.dof.keyframe_insert("focus_distance", frame=f)
    cam.data.dof.aperture_fstop = fstop; cam.data.dof.keyframe_insert("aperture_fstop", frame=f)


def move(f0, f1, p0, t0, p1, t1, lens=50, fstop=11, foc0=None, foc1=None, step=2):
    f = f0
    while True:
        u = (f - f0) / (f1 - f0)
        e = u * u * (3 - 2 * u)
        fo = None if foc0 is None else foc0 + ((foc1 if foc1 else foc0) - foc0) * e
        key_cam(f, Vector(p0).lerp(Vector(p1), e), Vector(t0).lerp(Vector(t1), e), lens, fstop, focus=fo)
        if f >= f1:
            break
        f = min(f1, f + step)


def orbit(f0, f1, tgt0, tgt1, phi0, phi1, el0, el1, r0, r1, lens=50, fstop=11, step=5):
    f = f0
    while True:
        u = (f - f0) / (f1 - f0)
        e = u * u * (3 - 2 * u)
        phi, el, r = math.radians(phi0 + (phi1 - phi0) * e), math.radians(el0 + (el1 - el0) * e), r0 + (r1 - r0) * e
        tg = Vector(tgt0).lerp(Vector(tgt1), e)
        pos = tg + Vector((math.sin(phi) * math.cos(el), -math.cos(phi) * math.cos(el), math.sin(el))) * r
        key_cam(f, pos, tg, lens, fstop)
        if f >= f1:
            break
        f = min(f1, f + step)


def key_light(n, f, e, loc=None):
    o = LIGHTS[n]
    o.data.energy = e; o.data.keyframe_insert("energy", frame=f)
    o.location = loc if loc is not None else HOME[n]; o.keyframe_insert("location", frame=f)


def lights(f, k=1.0):
    for n in LN:
        key_light(n, f, BASE[n] * k)


def dark(f):
    for n in LN:
        key_light(n, f, 0.0)


def bbc(n):
    o = bpy.data.objects[n]
    return sum((o.matrix_world @ Vector(b) for b in o.bound_box), Vector()) / 8


def build():
    clear()
    sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
    sc.render.motion_blur_position = 'START' if hasattr(sc.render, 'motion_blur_position') else None
    PL = Vector(bpy.data.objects["logo_placa_1"].matrix_world.translation)
    TG = Vector((0.0, -0.03, -0.04))
    # ---- encendido: macro on the right plate in the dark, the LED fills along the wave
    f0, f1 = SHOTS["encendido"]
    vis(HEAD, f0, True); vis(DONG, f0, False)
    ROOT.rotation_euler = (0, 0, 0); ROOT.keyframe_insert("rotation_euler", frame=f0)
    move(f0, f1, PL + Vector((0.20, -0.11, 0.035)), PL + Vector((0, 0, 0.002)), PL + Vector((0.15, -0.075, 0.02)), PL + Vector((0, 0, 0.002)), 85, 5.6)
    dark(f0)
    key_light("pro_tira_der", f0 + 20, 0.0, Vector((0.75, -0.30, 0.1)))
    key_light("pro_tira_der", f0 + 44, 5.0, Vector((0.75, 0.45, 0.1)))
    key_light("pro_clave", f0 + 34, 0.0); key_light("pro_clave", f1, 2.0)
    key_led(CUPS, f0, 0.0, 1.0); key_led(CUPS, f0 + 6, 0.04)
    key_led(CUPS, f0 + 40, 0.98)
    key_led(CUPS, f0 + 41, gan=1.0); key_led(CUPS, f0 + 44, gan=1.7); key_led(CUPS, f0 + 54, gan=1.0)
    # ---- revelado: orbit from the left-front to the right, light comes up strip by strip
    f0, f1 = SHOTS["revelado"]
    vis(HEAD, f0, True); vis(DONG, f0, False)
    key_led(CUPS, f0, 1.0, 1.0)
    orbit(f0, f1, TG + Vector((0, 0, 0.01)), TG, -38, 34, 6, 16, 0.82, 0.70, 50, 11, step=2)
    dark(f0)
    key_light("pro_tira_izq", f0 + 2, 0.0, Vector((-0.8, -0.2, 0.15))); key_light("pro_tira_izq", f0 + 18, 22, Vector((-0.8, 0.55, 0.15)))
    key_light("pro_tira_der", f0 + 16, 0.0, Vector((0.75, -0.2, 0.1))); key_light("pro_tira_der", f0 + 36, 30, Vector((0.75, 0.45, 0.1)))
    key_light("pro_rojo", f0 + 22, 0.0); key_light("pro_rojo", f0 + 46, 12)
    key_light("pro_clave", f0 + 50, 0.0); key_light("pro_clave", f0 + 84, 40)
    key_light("pro_cenital", f0 + 58, 0.0); key_light("pro_cenital", f0 + 90, 16)
    key_light("pro_relleno", f0 + 70, 0.0); key_light("pro_relleno", f0 + 100, 6)
    key_led(CUPS, f0 + 60, gan=1.0); key_led(CUPS, f0 + 63, gan=1.6); key_led(CUPS, f0 + 72, gan=1.0)
    # ---- vincha: lateral dolly over the debossed isotype and the red stitching
    f0, f1 = SHOTS["vincha"]
    vis(HEAD, f0, True); vis(DONG, f0, False); lights(f0)
    move(f0, f1, (-0.075, -0.13, 0.165), (-0.022, 0.0, 0.082), (0.045, -0.13, 0.170), (0.018, 0.0, 0.083), 85, 4.5)
    # ---- mic: along the boom towards the foam, focus racks onto the foam
    f0, f1 = SHOTS["mic"]
    vis(HEAD, f0, True); vis(DONG, f0, False); lights(f0)
    FO = bbc("pro_mic_espuma")
    CO = bbc("pro_mic_conector")
    BM = FO.lerp(CO, 0.45)
    move(f0, f1, FO + Vector((0.125, -0.16, -0.01)), BM, FO + Vector((0.095, -0.14, 0.006)), FO, 85, 3.5)
    # ---- led: slide across the right plate, the LED breathes on the beat
    f0, f1 = SHOTS["led"]
    vis(HEAD, f0, True); vis(DONG, f0, False); lights(f0, 0.75)
    move(f0, f1, PL + Vector((0.17, -0.09, 0.03)), PL + Vector((0, -0.004, 0.0)), PL + Vector((0.18, 0.03, 0.0)), PL + Vector((0, 0.004, 0.0)), 65, 6.3)
    key_led(CUPS, f0, 1.0, 1.0); key_led(CUPS, f0 + 3, gan=1.8); key_led(CUPS, f0 + 12, gan=1.0)
    key_led(CUPS, f0 + 15, gan=1.8); key_led(CUPS, f0 + 24, gan=1.0)
    # ---- usb: the dongle alone, its LED fills along the wave
    f0, f1 = SHOTS["usb"]
    vis(HEAD, f0, False); vis(DONG, f0, True); lights(f0)
    DROOT.location = DHOME; DROOT.rotation_euler = (0, 0, math.radians(-20))
    DROOT.keyframe_insert("location", frame=f0); DROOT.keyframe_insert("rotation_euler", frame=f0)
    DROOT.rotation_euler = (0, 0, math.radians(-6)); DROOT.keyframe_insert("rotation_euler", frame=f1)
    DC = DHOME + Vector((0, 0, 0.03))
    move(f0, f1, DC + Vector((-0.06, -0.19, 0.03)), DC + Vector((0, 0, 0.004)), DC + Vector((-0.02, -0.17, 0.012)), DC, 100, 7)
    key_led(("pro_dongle_led",), f0, 0.0, 1.0); key_led(("pro_dongle_led",), f0 + 4, 0.04); key_led(("pro_dongle_led",), f0 + 20, 0.98)
    # ---- giro: fast turntable for the drop
    f0, f1 = SHOTS["giro"]
    vis(HEAD, f0, True); vis(DONG, f0, False); lights(f0)
    key_led(CUPS, f0, 1.0, 1.0); key_led(("pro_dongle_led",), f0, 1.0, 1.0)
    ROOT.rotation_euler = (0, 0, 0); ROOT.keyframe_insert("rotation_euler", frame=f0)
    ROOT.rotation_euler = (0, 0, math.radians(540)); ROOT.keyframe_insert("rotation_euler", frame=f1)
    move(f0, f1, TG + Vector((0.30, -0.66, 0.16)), TG, TG + Vector((0.28, -0.62, 0.15)), TG, 50, 11, step=4)
    # ---- final: from black, slow arc, the LED fills, lights come up; dongle in front
    f0, f1 = SHOTS["final"]
    vis(HEAD, f0, True); vis(DONG, f0, True)
    ROOT.rotation_euler = (0, 0, 0); ROOT.keyframe_insert("rotation_euler", frame=f0)
    DROOT.location = (0.095, -0.115, -0.265); DROOT.rotation_euler = (0, 0, math.radians(-14))
    DROOT.keyframe_insert("location", frame=f0); DROOT.keyframe_insert("rotation_euler", frame=f0)
    orbit(f0, f1, TG + Vector((0, 0, -0.085)), TG + Vector((0, 0, -0.085)), 22, 8, 13, 9, 0.96, 0.90, 50, 11, step=2)
    dark(f0)
    key_light("pro_tira_der", f0 + 4, 0.0, Vector((0.75, -0.2, 0.1))); key_light("pro_tira_der", f0 + 18, 30, Vector((0.75, 0.45, 0.1)))
    key_light("pro_tira_izq", f0 + 10, 0.0, Vector((-0.8, -0.2, 0.15))); key_light("pro_tira_izq", f0 + 24, 22, Vector((-0.8, 0.55, 0.15)))
    key_light("pro_rojo", f0 + 6, 0.0); key_light("pro_rojo", f0 + 22, 12)
    key_light("pro_clave", f0 + 30, 0.0); key_light("pro_clave", f0 + 60, 40)
    key_light("pro_cenital", f0 + 40, 0.0); key_light("pro_cenital", f0 + 66, 16)
    key_light("pro_relleno", f0 + 50, 0.0); key_light("pro_relleno", f0 + 72, 6)
    key_led(ALL, f0, 0.0, 1.0); key_led(ALL, f0 + 18, 0.04); key_led(ALL, f0 + 44, 0.98)
    key_led(ALL, f0 + 45, gan=1.0); key_led(ALL, f0 + 48, gan=1.7); key_led(ALL, f0 + 58, gan=1.0)
    # interpolation: constant for visibility, linear for the turntable, smooth elsewhere
    def curves(idb):
        ad = getattr(idb, "animation_data", None)
        if not ad or not ad.action:
            return []
        act = ad.action
        if hasattr(act, "fcurves"):
            return list(act.fcurves)
        out = []
        for layer in getattr(act, "layers", []):
            for strip in layer.strips:
                for cb in strip.channelbags:
                    out += list(cb.fcurves)
        return out
    ids = [cam, cam.data, ROOT, DROOT] + HEAD + DONG + list(LIGHTS.values()) + [o.data for o in LIGHTS.values()] + [bpy.data.materials[n].node_tree for n in RIGS]
    n = 0
    for idb in ids:
        for fc in curves(idb):
            for kp in fc.keyframe_points:
                n += 1
                if fc.data_path == "hide_render":
                    kp.interpolation = 'CONSTANT'
                elif idb is ROOT and fc.data_path == "rotation_euler":
                    kp.interpolation = 'LINEAR'
                elif idb is cam or idb is cam.data:
                    kp.interpolation = 'LINEAR'
    wn = next(x for x in sc.world.node_tree.nodes if x.type == 'BACKGROUND')
    sc.world.node_tree.animation_data_clear()
    WS = 0.06
    for f, v in ((1, 0.0), (50, 0.0), (66, 0.03), (101, 0.0), (140, 0.0), (190, WS), (300, WS), (600, WS), (601, 0.0), (630, 0.0), (680, WS)):
        wn.inputs["Strength"].default_value = v; wn.inputs["Strength"].keyframe_insert("default_value", frame=f)
    for fc in curves(sc.world.node_tree):
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
    sc.frame_start, sc.frame_end = 1, 720
    return n
