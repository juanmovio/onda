import bpy, math, os
from mathutils import Vector, Matrix
NEW = r"C:\Users\pc\Documents\onda\onda-pro-v1.blend"
if bpy.data.filepath != NEW:
    bpy.ops.wm.save_as_mainfile(filepath=NEW)
sc = bpy.data.scenes.get("pro") or bpy.data.scenes.new("pro")
bpy.context.window.scene = sc
g = {"__name__": "pro"}
exec(bpy.data.texts["pro_model"].as_string(), g)
# clean previous build
top = bpy.data.collections.get("onda_pro")
if top:
    for o in list(top.all_objects): bpy.data.objects.remove(o, do_unlink=True)
    for ch in list(top.children_recursive): bpy.data.collections.remove(ch)
    bpy.data.collections.remove(top)
top = bpy.data.collections.new("onda_pro"); sc.collection.children.link(top)
M = g["pro_materials"]()
parts = g["build_headband"](top, M)
yx = {}
for side in (-1, 1):
    p, yx[side] = g["build_side"](top, M, side); parts += p
parts += g["build_mic"](top, M)
root = bpy.data.objects.new("onda_pro", None); top.objects.link(root)
for p in parts:
    p.parent = root
# dongle beside it
dc = bpy.data.collections.new("onda_pro_dongle"); sc.collection.children.link(dc)
dparts = g["build_dongle"](dc, M)
droot = bpy.data.objects.new("onda_pro_dongle", None); dc.objects.link(droot)
for p in dparts:
    p.parent = droot
droot.location = (0.175, 0.02, -0.16); droot.rotation_euler = (0, 0, math.radians(-20))
# glowing isotype on both plates and small ones inside the pads
S = 0.001
def emp(name, loc, rotz_deg, rotx_deg=0):
    e = bpy.data.objects.new(name, None); e.empty_display_size = 0.01; top.objects.link(e); e.parent = root
    e.matrix_world = Matrix.Translation(loc) @ Matrix.Rotation(math.radians(rotz_deg), 4, 'Z') @ Matrix.Rotation(math.radians(rotx_deg), 4, 'X')
    return e
def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c)
for side in (-1, 1):
    X = side * (g["CUP_X"] + 27.4 * S + 3.05 * S)
    e = emp("logo_placa_%d" % side, (X, 0, g["CUP_Z"]), 90 if side > 0 else -90)
    m = g["glowing_logo"](M["plate"], "pro_placa_logo_%d" % side, e, 0.036, srgb("#FFE9DA"), srgb("#E0261C"), 9.0)
    bpy.data.objects["pro_placa_%d" % side].data.materials[0] = m
    Xi = side * (g["CUP_X"] - 1.5 * S)
    ei = emp("logo_tela_%d" % side, (Xi, 0, g["CUP_Z"] + 6 * S), -90 if side > 0 else 90)
    mi = g["glowing_logo"](M["padin"], "pro_tela_logo_%d" % side, ei, 0.016, srgb("#FFE9DA"), srgb("#E0261C"), 6.0)
    bpy.data.objects["pro_tela_%d" % side].data.materials[0] = mi
# ---------- render settings, world, lights, camera
src = bpy.data.scenes["realista"]
sc.render.engine = 'CYCLES'; sc.cycles.device = 'GPU'
sc.cycles.samples = 128; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPTIX'; sc.cycles.adaptive_threshold = 0.015
sc.render.film_transparent = True
sc.render.resolution_x = sc.render.resolution_y = 1600; sc.render.resolution_percentage = 50
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception: pass
sc.view_settings.exposure = -0.1
sc.world = src.world
lc = bpy.data.collections.new("pro_luces"); sc.collection.children.link(lc)
def area(name, size, loc, target, power, color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, 'AREA'); o = bpy.data.objects.new(name, ld); lc.objects.link(o)
    ld.shape = 'RECTANGLE'; ld.size = size[0]; ld.size_y = size[1]; ld.energy = power; ld.color = color
    o.location = loc; o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o
T = (0, 0, -0.03)
area("pro_clave", (0.9, 1.2), (-0.75, -0.85, 0.65), T, 260, (1.0, 0.97, 0.93))
area("pro_tira_der", (0.10, 1.4), (0.75, 0.45, 0.1), T, 160)
area("pro_tira_izq", (0.10, 1.4), (-0.8, 0.55, 0.15), T, 120)
area("pro_cenital", (1.0, 1.0), (0.0, 0.1, 1.1), T, 90)
area("pro_rojo", (0.4, 0.4), (0.2, 0.7, -0.5), T, 120, (0.70, 0.07, 0.04))
area("pro_relleno", (1.0, 1.0), (0.9, -0.9, -0.1), T, 40)
cd = bpy.data.cameras.new("pro_cam"); cam = bpy.data.objects.new("pro_cam", cd); sc.collection.objects.link(cam)
cd.lens = 85; cd.clip_start = 0.01
cam.location = (0.42, -0.86, 0.16)
tgt = Vector((0.0, 0.0, -0.035))
cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
cd.dof.use_dof = True; cd.dof.focus_distance = (tgt - cam.location).length; cd.dof.aperture_fstop = 16
sc.camera = cam
bpy.ops.wm.save_mainfile()
sc.render.filepath = r"C:\Users\pc\Documents\onda\renders_pro\look_01.png"
os.makedirs(r"C:\Users\pc\Documents\onda\renders_pro", exist_ok=True)
import time; t0 = time.time()
bpy.ops.render.render(write_still=True, scene=sc.name)
result = {"secs": round(time.time() - t0, 1), "parts": len(parts), "file": bpy.data.filepath}
