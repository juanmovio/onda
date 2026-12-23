import bpy, math
from mathutils import Vector

sc = bpy.data.scenes["pro"]
bpy.context.window.scene = sc
sc.render.fps = 30
SHOTS = {"encendido": (1, 66), "costura": (101, 134), "tornillos": (151, 184), "cuero": (201, 234), "aro": (251, 284),
         "mic": (301, 334), "led": (351, 384), "usb": (401, 434), "grabado": (451, 484), "giro": (501, 596), "final": (601, 720)}
cam = bpy.data.objects.get("pro_cam_anim")
if cam is None:
    cam = bpy.data.objects.new("pro_cam_anim", bpy.data.cameras.new("pro_cam_anim")); sc.collection.objects.link(cam)
cam.data.clip_start = 0.004; cam.data.dof.use_dof = True; cam.data.sensor_fit = 'AUTO'
sc.camera = cam
ROOT, DROOT = bpy.data.objects["onda_pro"], bpy.data.objects["onda_pro_dongle"]
HEAD = [o for o in bpy.data.collections["onda_pro"].all_objects if o.type == 'MESH']
DONG = [o for o in bpy.data.collections["onda_pro_dongle"].all_objects if o.type == 'MESH']
LN = ("pro_clave", "pro_tira_der", "pro_tira_izq", "pro_cenital", "pro_rojo", "pro_relleno")
LIGHTS = {n: bpy.data.objects[n] for n in LN}
BASE = {"pro_clave": 40, "pro_tira_der": 30, "pro_tira_izq": 22, "pro_cenital": 16, "pro_rojo": 12, "pro_relleno": 6}
HOME = {"pro_clave": Vector((-0.75, -0.85, 0.65)), "pro_tira_der": Vector((0.75, 0.45, 0.1)), "pro_tira_izq": Vector((-0.8, 0.55, 0.15)),
        "pro_cenital": Vector((0.0, 0.1, 1.1)), "pro_rojo": Vector((0.2, 0.7, -0.5)), "pro_relleno": Vector((0.9, -0.9, -0.1))}
SW = bpy.data.objects.get("pro_barrido")
if SW is None:
    ld = bpy.data.lights.new("pro_barrido", 'AREA'); ld.shape = 'RECTANGLE'; ld.size = 0.012; ld.size_y = 0.45
    SW = bpy.data.objects.new("pro_barrido", ld); bpy.data.collections["pro_luces"].objects.link(SW)
DHOME = Vector((0.175, 0.02, -0.16))


def bbc(n):
    o = bpy.data.objects[n]
    if o.type != 'MESH':
        return o.matrix_world.translation.copy()
    return sum((o.matrix_world @ Vector(b) for b in o.bound_box), Vector()) / 8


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
CUPS = ("pro_placa_led_1", "pro_placa_led_-1")
ALL = CUPS + ("pro_dongle_led",)
RING = next(n for n in bpy.data.materials["pro_aro_led"].node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs["Emission Strength"]
WBG = next(x for x in sc.world.node_tree.nodes if x.type == 'BACKGROUND').inputs["Strength"]


def key_led(names, f, bar=None, gan=None):
    for nm in names:
        b, g = RIGS[nm]
        if bar is not None:
            b.outputs[0].default_value = bar; b.outputs[0].keyframe_insert("default_value", frame=f)
        if gan is not None:
            g.outputs[0].default_value = gan; g.outputs[0].keyframe_insert("default_value", frame=f)


def key_ring(f, v):
    RING.default_value = v; RING.keyframe_insert("default_value", frame=f)


def key_world(f, v):
    WBG.default_value = v; WBG.keyframe_insert("default_value", frame=f)


def clear():
    for o in [cam, ROOT, DROOT, SW] + HEAD + DONG + list(LIGHTS.values()):
        o.animation_data_clear()
        if getattr(o, "data", None) is not None and hasattr(o.data, "animation_data_clear"):
            o.data.animation_data_clear()
    for nm in list(RIGS) + ["pro_aro_led"]:
        bpy.data.materials[nm].node_tree.animation_data_clear()
    sc.world.node_tree.animation_data_clear()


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


def sm(u):
    u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)


def move(f0, f1, p0, t0, p1, t1, lens=50, fstop=11, foc0=None, foc1=None, step=2):
    f = f0
    while True:
        e = sm((f - f0) / (f1 - f0))
        fo = None if foc0 is None else foc0 + ((foc1 if foc1 else foc0) - foc0) * e
        key_cam(f, Vector(p0).lerp(Vector(p1), e), Vector(t0).lerp(Vector(t1), e), lens, fstop, focus=fo)
        if f >= f1:
            break
        f = min(f1, f + step)


def orbit(f0, f1, tgt, phi0, phi1, el0, el1, r0, r1, lens=50, fstop=11, step=2):
    f = f0
    while True:
        e = sm((f - f0) / (f1 - f0))
        phi, el, r = math.radians(phi0 + (phi1 - phi0) * e), math.radians(el0 + (el1 - el0) * e), r0 + (r1 - r0) * e
        pos = Vector(tgt) + Vector((math.sin(phi) * math.cos(el), -math.cos(phi) * math.cos(el), math.sin(el))) * r
        key_cam(f, pos, tgt, lens, fstop)
        if f >= f1:
            break
        f = min(f1, f + step)


def key_light(n, f, e, loc=None):
    o = LIGHTS[n]
    o.data.energy = e; o.data.keyframe_insert("energy", frame=f)
    o.location = loc if loc is not None else HOME[n]; o.keyframe_insert("location", frame=f)
    o.rotation_euler = (Vector((0, 0, -0.03)) - o.location).to_track_quat('-Z', 'Y').to_euler(); o.keyframe_insert("rotation_euler", frame=f)


def lights(f, k=1.0):
    for n in LN:
        key_light(n, f, BASE[n] * k)


def sweep(f0, f1, a, b, tgt, energy, fade=4):
    """a thin strip light travels from a to b, always facing tgt; fades in and out."""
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


def build():
    clear()
    sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
    PL = bbc("logo_placa_1"); AR = bbc("pro_aro_led_1"); BL = bbc("pro_bloque_1"); PD = bbc("pro_almohadilla_-1")
    FO, CO = bbc("pro_mic_espuma"), bbc("pro_mic_conector"); LV = bbc("logo_vincha")
    nrm = (PL - bbc("pro_copa_1")).normalized()
    TG = Vector((0.0, -0.03, -0.034))
    SW.data.energy = 0; SW.data.keyframe_insert("energy", frame=1)

    def dark(f, w=0.0):
        for n in LN:
            key_light(n, f, 0.0)
        key_world(f, w)
    # ---- 1 encendido: macro on the plate in the dark, the LED fills along the wave, then the ring lights up
    f0, f1 = SHOTS["encendido"]
    vis(HEAD, f0, True); vis(DONG, f0, False)
    ROOT.rotation_euler = (0, 0, 0); ROOT.keyframe_insert("rotation_euler", frame=f0)
    move(f0, f1, PL + nrm * 0.21 + Vector((0, -0.07, 0.03)), PL, PL + nrm * 0.15 + Vector((0, -0.045, 0.015)), PL, 85, 4.5)
    dark(f0)
    key_led(CUPS, f0, 0.0, 1.0); key_led(CUPS, f0 + 6, 0.04); key_led(CUPS, f0 + 40, 0.98)
    key_led(CUPS, f0 + 41, gan=1.0); key_led(CUPS, f0 + 44, gan=1.6); key_led(CUPS, f0 + 54, gan=1.0)
    key_ring(f0, 0.0); key_ring(f0 + 40, 0.0); key_ring(f0 + 44, 14.0); key_ring(f0 + 52, 9.0)
    sweep(f0 + 18, f1, PL + Vector((0.20, -0.25, 0.20)), PL + Vector((0.20, 0.25, 0.20)), PL, 2.5, fade=10)
    # ---- 2 costura: along the band, a strip light runs over the red stitching
    f0, f1 = SHOTS["costura"]
    vis(HEAD, f0, True); vis(DONG, f0, False); dark(f0)
    key_led(CUPS, f0, 1.0, 1.0); key_ring(f0, 9.0)
    th = math.asin(0.045 / 0.106)
    T2 = Vector((0.045, -0.0156, 0.098 * math.cos(th) + 0.0045))
    move(f0, f1, T2 + Vector((-0.075, -0.10, 0.035)), T2 + Vector((0.004, 0, 0)), T2 + Vector((-0.045, -0.10, 0.045)), T2 + Vector((0.012, 0, 0.0)), 100, 2.8)
    sweep(f0, f1, T2 + Vector((-0.20, -0.15, 0.18)), T2 + Vector((0.22, -0.15, 0.12)), T2, 4.0, fade=6)
    key_light("pro_rojo", f0, 5.0)
    # ---- 3 tornillos: the slider block, a glint crosses the screws
    f0, f1 = SHOTS["tornillos"]
    vis(HEAD, f0, True); vis(DONG, f0, False); dark(f0)
    move(f0, f1, BL + Vector((0.12, -0.10, 0.03)), BL + Vector((0.006, 0, -0.004)), BL + Vector((0.10, -0.065, 0.0)), BL + Vector((0.006, 0, -0.008)), 100, 3.2)
    sweep(f0, f1, BL + Vector((0.18, 0.15, 0.22)), BL + Vector((0.20, -0.20, -0.16)), BL, 3.5, fade=6)
    key_light("pro_rojo", f0, 6.0)
    # ---- 4 cuero: the inner face of the left pad, grazing light over the wrinkles
    f0, f1 = SHOTS["cuero"]
    vis(HEAD, f0, True); vis(DONG, f0, False); dark(f0)
    edge = PD + Vector((0.012, -0.03, 0.03))
    move(f0, f1, edge + Vector((0.11, -0.07, 0.03)), edge, edge + Vector((0.095, -0.05, 0.005)), edge + Vector((0, 0.008, -0.012)), 100, 2.8)
    sweep(f0, f1, edge + Vector((0.05, -0.22, 0.20)), edge + Vector((0.05, 0.22, 0.20)), edge, 3.0, fade=6)
    key_light("pro_rojo", f0, 8.0, Vector((-0.3, 0.6, -0.3)))
    # ---- 5 aro: the LED ring at grazing angle, it pulses
    f0, f1 = SHOTS["aro"]
    vis(HEAD, f0, True); vis(DONG, f0, False); dark(f0)
    key_led(CUPS, f0, 1.0, 0.7)
    low = AR + Vector((0.0, -0.012, -0.03))
    move(f0, f1, AR + nrm * 0.07 + Vector((0, -0.10, -0.05)), low, AR + nrm * 0.08 + Vector((0, -0.07, -0.07)), low + Vector((0, 0.01, 0)), 100, 2.8)
    key_ring(f0, 4.0); key_ring(f0 + 4, 16.0); key_ring(f0 + 12, 8.0); key_ring(f0 + 18, 16.0); key_ring(f0 + 26, 9.0)
    sweep(f0, f1, AR + Vector((0.15, 0.2, 0.2)), AR + Vector((0.15, -0.2, 0.2)), AR, 1.5, fade=6)
    # ---- 6 mic: along the boom to the foam, focus racks
    f0, f1 = SHOTS["mic"]
    vis(HEAD, f0, True); vis(DONG, f0, False); dark(f0)
    key_led(CUPS, f0, 1.0, 1.0); key_ring(f0, 9.0)
    BM = FO.lerp(CO, 0.45)
    move(f0, f1, FO + Vector((0.125, -0.16, -0.01)), BM, FO + Vector((0.095, -0.14, 0.006)), FO, 85, 3.2)
    sweep(f0, f1, FO + Vector((-0.2, -0.2, 0.2)), FO + Vector((0.25, -0.15, 0.15)), FO, 5.0, fade=6)
    key_light("pro_rojo", f0, 10.0); key_light("pro_clave", f0, 6.0)
    # ---- 7 led: slide across the plate, the LED breathes
    f0, f1 = SHOTS["led"]
    vis(HEAD, f0, True); vis(DONG, f0, False); dark(f0)
    move(f0, f1, PL + nrm * 0.17 + Vector((0, -0.09, 0.03)), PL, PL + nrm * 0.18 + Vector((0, 0.03, 0.0)), PL, 65, 6.0)
    key_led(CUPS, f0, 1.0, 1.0); key_led(CUPS, f0 + 3, gan=1.8); key_led(CUPS, f0 + 12, gan=1.0)
    key_led(CUPS, f0 + 15, gan=1.8); key_led(CUPS, f0 + 24, gan=1.0)
    key_ring(f0, 9.0); key_ring(f0 + 3, 15.0); key_ring(f0 + 12, 9.0); key_ring(f0 + 15, 15.0); key_ring(f0 + 24, 9.0)
    sweep(f0, f1, PL + Vector((0.2, -0.25, 0.25)), PL + Vector((0.2, 0.25, 0.25)), PL, 2.0, fade=6)
    # ---- 8 usb: the dongle alone, its LED fills along the wave
    f0, f1 = SHOTS["usb"]
    vis(HEAD, f0, False); vis(DONG, f0, True); dark(f0)
    DROOT.location = DHOME; DROOT.rotation_euler = (0, 0, math.radians(-20))
    DROOT.keyframe_insert("location", frame=f0); DROOT.keyframe_insert("rotation_euler", frame=f0)
    DROOT.rotation_euler = (0, 0, math.radians(-6)); DROOT.keyframe_insert("rotation_euler", frame=f1)
    DC = DHOME + Vector((0, 0, 0.03))
    move(f0, f1, DC + Vector((-0.06, -0.19, 0.03)), DC + Vector((0, 0, 0.004)), DC + Vector((-0.02, -0.17, 0.012)), DC, 100, 7)
    key_led(("pro_dongle_led",), f0, 0.0, 1.0); key_led(("pro_dongle_led",), f0 + 4, 0.04); key_led(("pro_dongle_led",), f0 + 20, 0.98)
    sweep(f0, f1, DC + Vector((-0.25, -0.15, 0.2)), DC + Vector((0.25, -0.15, 0.2)), DC, 3.0, fade=6)
    key_light("pro_rojo", f0, 8.0); key_light("pro_clave", f0, 5.0)
    # ---- 9 grabado: the debossed isotype on the band, lateral dolly, a light crosses it
    f0, f1 = SHOTS["grabado"]
    vis(HEAD, f0, True); vis(DONG, f0, False); dark(f0)
    move(f0, f1, LV + Vector((-0.075, -0.13, 0.08)), LV + Vector((-0.022, 0, 0)), LV + Vector((0.045, -0.13, 0.085)), LV + Vector((0.018, 0, 0)), 85, 4.0)
    sweep(f0, f1, LV + Vector((-0.25, -0.1, 0.2)), LV + Vector((0.25, -0.1, 0.2)), LV, 4.0, fade=6)
    key_light("pro_rojo", f0, 6.0)
    # ---- 10 giro: very close to the cup while the headset spins: parts stream past
    f0, f1 = SHOTS["giro"]
    vis(HEAD, f0, True); vis(DONG, f0, False); lights(f0, 0.8); key_world(f0, 0.03)
    key_led(CUPS, f0, 1.0, 1.0); key_ring(f0, 9.0)
    ROOT.rotation_euler = (0, 0, 0); ROOT.keyframe_insert("rotation_euler", frame=f0)
    ROOT.rotation_euler = (0, 0, math.radians(360)); ROOT.keyframe_insert("rotation_euler", frame=f1)
    move(f0, f1, Vector((0.26, -0.22, 0.0)), Vector((0.07, 0.0, -0.04)), Vector((0.24, -0.20, -0.02)), Vector((0.07, 0.0, -0.05)), 70, 5.6, step=4)
    SW.data.energy = 0; SW.data.keyframe_insert("energy", frame=f0)
    # ---- 11 final: the whole headset for the first time, from black
    f0, f1 = SHOTS["final"]
    vis(HEAD, f0, True); vis(DONG, f0, True)
    ROOT.rotation_euler = (0, 0, 0); ROOT.keyframe_insert("rotation_euler", frame=f0)
    DROOT.location = (0.085, -0.125, -0.285); DROOT.rotation_euler = (0, 0, math.radians(-14))
    DROOT.keyframe_insert("location", frame=f0); DROOT.keyframe_insert("rotation_euler", frame=f0)
    orbit(f0, f1, TG + Vector((0, 0, -0.085)), 24, 8, 14, 9, 1.0, 0.94, 50, 11)
    dark(f0)
    key_light("pro_tira_der", f0 + 4, 0.0, Vector((0.75, -0.2, 0.1))); key_light("pro_tira_der", f0 + 18, 30, Vector((0.75, 0.45, 0.1)))
    key_light("pro_tira_izq", f0 + 10, 0.0, Vector((-0.8, -0.2, 0.15))); key_light("pro_tira_izq", f0 + 24, 22, Vector((-0.8, 0.55, 0.15)))
    key_light("pro_rojo", f0 + 6, 0.0); key_light("pro_rojo", f0 + 22, 12)
    key_light("pro_clave", f0 + 30, 0.0); key_light("pro_clave", f0 + 60, 40)
    key_light("pro_cenital", f0 + 40, 0.0); key_light("pro_cenital", f0 + 66, 16)
    key_light("pro_relleno", f0 + 50, 0.0); key_light("pro_relleno", f0 + 72, 6)
    key_world(f0 + 30, 0.0); key_world(f0 + 80, 0.06)
    key_led(ALL, f0, 0.0, 1.0); key_led(ALL, f0 + 18, 0.04); key_led(ALL, f0 + 44, 0.98)
    key_led(ALL, f0 + 45, gan=1.0); key_led(ALL, f0 + 48, gan=1.7); key_led(ALL, f0 + 58, gan=1.0)
    key_ring(f0, 0.0); key_ring(f0 + 44, 0.0); key_ring(f0 + 49, 16.0); key_ring(f0 + 60, 9.0)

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
    ids = [cam, cam.data, ROOT, DROOT, SW, SW.data] + HEAD + DONG + list(LIGHTS.values()) + [o.data for o in LIGHTS.values()] \
        + [bpy.data.materials[n].node_tree for n in list(RIGS) + ["pro_aro_led"]] + [sc.world.node_tree]
    n = 0
    for idb in ids:
        for fc in curves(idb):
            for kp in fc.keyframe_points:
                n += 1
                if fc.data_path == "hide_render":
                    kp.interpolation = 'CONSTANT'
                elif idb in (cam, cam.data, SW, SW.data) or (idb is ROOT and fc.data_path == "rotation_euler"):
                    kp.interpolation = 'LINEAR'
    sc.frame_start, sc.frame_end = 1, 720
    return n
