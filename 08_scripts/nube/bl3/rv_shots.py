import bpy, math
from mathutils import Vector, Euler, Matrix

sc = bpy.data.scenes["realista"]
FPS = 30
sc.render.fps = FPS
cam = bpy.data.objects["rv_cam"]
sc.camera = cam
R, L, C = bpy.data.objects["bud_R"], bpy.data.objects["bud_L"], bpy.data.objects["estuche"]
LED = bpy.data.materials["rv_led"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
LIGHTS = {n: bpy.data.objects[n] for n in ("rv_clave", "rv_tira_der", "rv_tira_izq", "rv_cenital", "rv_rojo")}
BASE_E = {"rv_clave": 6.0, "rv_tira_der": 3.0, "rv_tira_izq": 2.5, "rv_cenital": 2.5, "rv_rojo": 4.0}

# shots: name -> (first frame, last frame)
SHOTS = {"intro": (1, 61), "giro": (101, 141), "macro": (201, 241), "estuche": (301, 341), "par": (401, 441), "final": (501, 591)}


def clear_anim():
    for o in [cam, R, L, C, bpy.data.objects["estuche_tapa"]] + list(LIGHTS.values()):
        o.animation_data_clear()
        if getattr(o, "data", None) is not None and hasattr(o.data, "animation_data_clear"):
            o.data.animation_data_clear()
    mt = bpy.data.materials["rv_led"].node_tree
    mt.animation_data_clear()


def parts(root):
    return [root] + list(root.children)


def vis(root, frame, on):
    for o in parts(root):
        o.hide_render = not on
        o.keyframe_insert("hide_render", frame=frame)


def key_obj(o, frame, loc=None, rot=None):
    if loc is not None:
        o.location = loc; o.keyframe_insert("location", frame=frame)
    if rot is not None:
        o.rotation_euler = Euler([math.radians(a) for a in rot]); o.keyframe_insert("rotation_euler", frame=frame)


def key_cam(frame, pos, tgt, lens=85, focus=None, fstop=9):
    cam.location = pos
    cam.rotation_euler = (Vector(tgt) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    cam.keyframe_insert("location", frame=frame); cam.keyframe_insert("rotation_euler", frame=frame)
    cam.data.lens = lens; cam.data.keyframe_insert("lens", frame=frame)
    cam.data.dof.focus_distance = focus if focus else (Vector(tgt) - Vector(pos)).length
    cam.data.dof.keyframe_insert("focus_distance", frame=frame)
    cam.data.dof.aperture_fstop = fstop; cam.data.dof.keyframe_insert("aperture_fstop", frame=frame)


def key_light(name, frame, energy, loc=None):
    o = LIGHTS[name]
    o.data.energy = energy; o.data.keyframe_insert("energy", frame=frame)
    if loc is not None:
        o.location = loc; o.keyframe_insert("location", frame=frame)


def all_lights(frame, scale=1.0):
    for n, e in BASE_E.items():
        key_light(n, frame, e * scale)


def key_led(frame, v):
    LED.default_value = v; LED.keyframe_insert("default_value", frame=frame)


def build():
    clear_anim()
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.5
    sc.cycles.motion_blur_position = 'START'
    BR = Vector((0, 0, 0))
    # ---------------- intro: black -> a light strip sweeps the bud -> key comes up
    f0, f1 = SHOTS["intro"]
    vis(R, f0, True); vis(L, f0, False); vis(C, f0, False)
    key_obj(R, f0, (0, 0, 0), (8, -4, -32)); key_obj(R, f1, (0, 0, 0.0005), (8, -4, -14))
    key_cam(f0, (0.010, -0.150, 0.030), (0, 0, -0.004), 85, fstop=8)
    key_cam(f1, (0.004, -0.112, 0.018), (0, 0, -0.003), 85, fstop=8)
    for n in BASE_E:
        key_light(n, f0, 0.0)
    key_light("rv_tira_der", f0, 0.0, (-0.25, 0.10, 0.08)); key_light("rv_tira_der", f0 + 8, 4.0, (-0.18, 0.10, 0.08))
    key_light("rv_tira_der", f0 + 34, 4.0, (0.22, 0.10, 0.08))
    key_light("rv_rojo", f0 + 14, 0.0); key_light("rv_rojo", f0 + 30, 5.0)
    key_light("rv_clave", f0 + 34, 0.0); key_light("rv_clave", f1, 6.0)
    key_light("rv_tira_izq", f0 + 40, 0.0); key_light("rv_tira_izq", f1, 2.5)
    key_light("rv_cenital", f0 + 44, 0.0); key_light("rv_cenital", f1, 1.5)
    # ---------------- giro: a fast full turn, mid shot
    f0, f1 = SHOTS["giro"]
    vis(R, f0, True); vis(L, f0, False); vis(C, f0, False)
    all_lights(f0)
    key_light("rv_tira_der", f0, 3.0, (0.17, 0.10, 0.08))
    key_obj(R, f0, (0, 0, 0), (6, 0, -40)); key_obj(R, f1, (0, 0, 0), (6, 0, 320))
    key_cam(f0, (0.0, -0.17, 0.035), (0, 0, -0.005), 85, fstop=10)
    key_cam(f1, (0.0, -0.15, 0.030), (0, 0, -0.005), 85, fstop=10)
    # ---------------- macro: slide along the stem, a light glint travels down it
    f0, f1 = SHOTS["macro"]
    vis(R, f0, True); vis(L, f0, False); vis(C, f0, False)
    all_lights(f0, 0.8)
    key_obj(R, f0, (0, 0, 0), (4, -6, -18)); key_obj(R, f1, (0, 0, 0), (4, -6, -10))
    key_cam(f0, (0.006, -0.060, 0.010), (0.0, 0, 0.002), 100, fstop=5.6)
    key_cam(f1, (-0.004, -0.058, -0.012), (0.002, 0, -0.016), 100, fstop=5.6)
    key_light("rv_tira_izq", f0, 5.0, (-0.10, -0.12, 0.20)); key_light("rv_tira_izq", f1, 5.0, (-0.10, -0.12, -0.16))
    # ---------------- estuche: low orbit around the case, the LED switches on
    f0, f1 = SHOTS["estuche"]
    vis(R, f0, False); vis(L, f0, False); vis(C, f0, True)
    all_lights(f0, 0.9)
    key_obj(C, f0, (0, 0, -0.012), (0, 0, -28)); key_obj(C, f1, (0, 0, -0.012), (0, 0, -6))
    key_cam(f0, (0.05, -0.20, 0.035), (0, 0, 0.0), 85, fstop=8)
    key_cam(f1, (-0.02, -0.17, 0.05), (0, 0, 0.0), 85, fstop=8)
    key_led(f0, 0.0); key_led(f0 + 4, 0.0); key_led(f0 + 7, 6.0)
    # ---------------- par: both buds turning around each other
    f0, f1 = SHOTS["par"]
    vis(R, f0, True); vis(L, f0, True); vis(C, f0, False)
    all_lights(f0)
    for k, fr in enumerate((f0, (f0 + f1) // 2, f1)):
        a = math.radians(-30 + 60 * k)
        key_obj(R, fr, (0.020 * math.cos(a), 0.020 * math.sin(a), 0.004), (10, -6, -30 + 40 * k))
        key_obj(L, fr, (-0.020 * math.cos(a), -0.020 * math.sin(a), -0.004), (12, 4, 28 + 40 * k))
    key_cam(f0, (0.0, -0.22, 0.05), (0, 0, -0.004), 85, fstop=11)
    key_cam(f1, (0.0, -0.19, 0.04), (0, 0, -0.004), 85, fstop=11)
    # ---------------- final: case + both buds, from black, slow arc
    f0, f1 = SHOTS["final"]
    vis(R, f0, True); vis(L, f0, True); vis(C, f0, True)
    key_obj(C, f0, (0, 0, 0), (0, 0, -16)); key_obj(C, f1, (0, 0, 0), (0, 0, -6))
    key_obj(R, f0, (0.019, 0.008, 0.070), (10, -6, -34)); key_obj(R, f1, (0.019, 0.008, 0.074), (10, -6, -26))
    key_obj(L, f0, (-0.025, -0.004, 0.071), (12, 4, 24)); key_obj(L, f1, (-0.025, -0.004, 0.066), (12, 4, 31))
    key_cam(f0, (0.03, -0.33, 0.20), (0, 0, 0.042), 70, fstop=11)
    key_cam(f1, (-0.01, -0.30, 0.19), (0, 0, 0.042), 70, fstop=11)
    for n in BASE_E:
        key_light(n, f0, 0.0)
    key_light("rv_tira_der", f0 + 4, 0.0, (0.17, 0.10, 0.08)); key_light("rv_tira_der", f0 + 16, BASE_E["rv_tira_der"])
    key_light("rv_tira_izq", f0 + 10, 0.0, (-0.18, 0.12, 0.10)); key_light("rv_tira_izq", f0 + 22, BASE_E["rv_tira_izq"])
    key_light("rv_rojo", f0 + 6, 0.0); key_light("rv_rojo", f0 + 20, BASE_E["rv_rojo"])
    key_light("rv_clave", f0 + 18, 0.0); key_light("rv_clave", f0 + 46, BASE_E["rv_clave"])
    key_light("rv_cenital", f0 + 24, 0.0); key_light("rv_cenital", f0 + 50, BASE_E["rv_cenital"])
    key_led(f0, 0.0); key_led(f0 + 30, 0.0); key_led(f0 + 34, 6.0)
    # smooth eases everywhere except visibility
    for o in [cam, R, L, C] + list(LIGHTS.values()):
        for ad in (o.animation_data, getattr(o.data, "animation_data", None)):
            if ad and ad.action:
                for fc in ad.action.fcurves if hasattr(ad.action, "fcurves") else []:
                    for kp in fc.keyframe_points:
                        kp.interpolation = 'CONSTANT' if fc.data_path == "hide_render" else 'BEZIER'
    sc.frame_start, sc.frame_end = 1, 591
