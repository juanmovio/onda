import bpy, math
from mathutils import Vector

sc = bpy.data.scenes["pro"]
bpy.context.window.scene = sc
sc.render.fps = 30
SHOTS = {"sombra": (1, 78), "copa": (101, 160), "vincha": (181, 240), "encendido": (261, 332), "final": (401, 502)}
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
    PL = bbc("logo_placa_1"); CP = bbc("pro_copa_1"); AR = bbc("pro_aro_led_1")
    nrm = (PL - CP).normalized()
    TG = Vector((0.0, -0.03, -0.034))
    SW.data.energy = 0; SW.data.keyframe_insert("energy", frame=1)
    SW.data.size = 0.012; SW.data.size_y = 0.6

    def dark(f, w=0.0):
        for n in LN:
            key_light(n, f, 0.0)
        key_world(f, w)
    ROOT.rotation_euler = (0, 0, 0); ROOT.keyframe_insert("rotation_euler", frame=1)
    # ---- 1 sombra: the whole headset in the dark, only a back light draws its outline
    f0, f1 = SHOTS["sombra"]
    vis(HEAD, f0, True); vis(DONG, f0, False); dark(f0)
    key_led(CUPS, f0, 0.0, 1.0); key_ring(f0, 0.0)
    C0 = TG + Vector((0, 0, -0.01))
    orbit(f0, f1, C0, -30, -18, 4, 8, 0.90, 0.76, 55, 8)
    sweep(f0 + 4, f1, C0 + Vector((-0.55, 0.60, 0.45)), C0 + Vector((0.55, 0.60, 0.45)), C0, 7.0, fade=16)
    key_light("pro_rojo", f0, 0.0, Vector((0.0, 0.7, -0.45))); key_light("pro_rojo", f1, 4.0, Vector((0.0, 0.7, -0.45)))
    # ---- 2 copa: one cup, medium shot, a strip light rolls over it top to bottom
    f0, f1 = SHOTS["copa"]
    vis(HEAD, f0, True); vis(DONG, f0, False); dark(f0)
    key_led(CUPS, f0, 0.0, 1.0); key_ring(f0, 0.0)
    move(f0, f1, CP + Vector((0.38, -0.20, 0.04)), CP + Vector((0.015, -0.01, 0.01)), CP + Vector((0.34, -0.12, -0.01)), CP + Vector((0.015, 0.0, 0.0)), 52, 6.0)
    sweep(f0, f1, CP + Vector((0.30, -0.15, 0.35)), CP + Vector((0.30, -0.10, -0.35)), CP, 6.0, fade=8)
    key_light("pro_tira_der", f0, 0.0, Vector((0.6, 0.6, 0.2))); key_light("pro_tira_der", f1, 10.0, Vector((0.6, 0.6, 0.2)))
    # ---- 3 vincha: low angle on the band, the light travels along its curve
    f0, f1 = SHOTS["vincha"]
    vis(HEAD, f0, True); vis(DONG, f0, False); dark(f0)
    key_led(CUPS, f0, 0.0, 1.0); key_ring(f0, 0.0)
    B0 = Vector((0.0, 0.0, 0.055))
    move(f0, f1, B0 + Vector((-0.24, -0.40, -0.13)), B0 + Vector((-0.03, 0, 0)), B0 + Vector((-0.12, -0.42, -0.10)), B0 + Vector((0.0, 0, 0.005)), 50, 6.0)
    sweep(f0, f1, B0 + Vector((-0.35, -0.25, 0.10)), B0 + Vector((0.35, -0.25, 0.22)), B0, 10.0, fade=8)
    key_light("pro_rojo", f0, 9.0, Vector((0.0, 0.6, 0.35)))
    key_light("pro_tira_izq", f0 + 20, 0.0, Vector((-0.8, 0.55, 0.15))); key_light("pro_tira_izq", f1, 9.0, Vector((-0.8, 0.55, 0.15)))
    # ---- 4 encendido: front of the right cup, the LED wave fills and the ring flashes on
    f0, f1 = SHOTS["encendido"]
    vis(HEAD, f0, True); vis(DONG, f0, False); dark(f0)
    move(f0, f1, PL + nrm * 0.30 + Vector((0, -0.17, 0.05)), PL + Vector((0, -0.01, 0)), PL + nrm * 0.24 + Vector((0, -0.12, 0.03)), PL, 65, 5.0)
    key_led(CUPS, f0, 0.0, 1.0); key_led(CUPS, f0 + 10, 0.04); key_led(CUPS, f0 + 40, 0.98)
    key_led(CUPS, f0 + 41, gan=1.0); key_led(CUPS, f0 + 44, gan=1.8); key_led(CUPS, f0 + 56, gan=1.0)
    key_ring(f0, 0.0); key_ring(f0 + 40, 0.0); key_ring(f0 + 44, 16.0); key_ring(f0 + 54, 9.0)
    sweep(f0 + 30, f1, PL + Vector((0.25, -0.30, 0.25)), PL + Vector((0.25, 0.30, 0.25)), PL, 3.0, fade=10)
    key_light("pro_rojo", f0 + 40, 0.0); key_light("pro_rojo", f0 + 50, 8.0)
    # ---- 5 final: rims first, then the LEDs, then the key: the whole headset
    f0, f1 = SHOTS["final"]
    vis(HEAD, f0, True); vis(DONG, f0, True)
    DROOT.location = (0.098, -0.11, -0.238); DROOT.rotation_euler = (0, 0, math.radians(-14))
    DROOT.keyframe_insert("location", frame=f0); DROOT.keyframe_insert("rotation_euler", frame=f0)
    orbit(f0, f1, TG + Vector((0, 0, -0.03)), 22, 8, 13, 9, 1.0, 0.93, 70, 11)
    dark(f0)
    key_light("pro_tira_der", f0 + 2, 0.0, Vector((0.75, -0.2, 0.1))); key_light("pro_tira_der", f0 + 14, 30, Vector((0.75, 0.45, 0.1)))
    key_light("pro_tira_izq", f0 + 6, 0.0, Vector((-0.8, -0.2, 0.15))); key_light("pro_tira_izq", f0 + 18, 22, Vector((-0.8, 0.55, 0.15)))
    key_light("pro_rojo", f0 + 4, 0.0); key_light("pro_rojo", f0 + 16, 12)
    key_led(ALL, f0, 0.0, 1.0); key_led(ALL, f0 + 12, 0.04); key_led(ALL, f0 + 32, 0.98)
    key_led(ALL, f0 + 33, gan=1.0); key_led(ALL, f0 + 36, gan=1.7); key_led(ALL, f0 + 46, gan=1.0)
    key_ring(f0, 0.0); key_ring(f0 + 32, 0.0); key_ring(f0 + 37, 16.0); key_ring(f0 + 48, 9.0)
    key_light("pro_clave", f0 + 34, 0.0); key_light("pro_clave", f0 + 58, 40)
    key_light("pro_cenital", f0 + 40, 0.0); key_light("pro_cenital", f0 + 62, 16)
    key_light("pro_relleno", f0 + 46, 0.0); key_light("pro_relleno", f0 + 66, 6)
    key_world(f0 + 34, 0.0); key_world(f0 + 70, 0.05)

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
    sc.frame_start, sc.frame_end = 1, 502
    return n
