import bpy, math
from mathutils import Euler
D = 0.001

def rebuild(colorway="carbon"):
    global COLORWAY
    COLORWAY = colorway
    for o in list(bpy.data.objects):
        if not o.name.startswith(("clave", "contra", "relleno", "cenital", "raya", "ciclorama", "cam_")):
            bpy.data.objects.remove(o, do_unlink=True)
    for cn in ("auricular_R", "auricular_L", "estuche"):
        c = bpy.data.collections.get(cn)
        if c:
            bpy.data.collections.remove(c)
    g = {"COLORWAY": colorway}
    exec(bpy.data.texts['onda_bud'].as_string(), g)
    exec(bpy.data.texts['onda_case'].as_string(), g)
    if colorway == "carbon":
        bpy.data.materials['bud_carcasa_carbon'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = g["srgb"]('#2B2927')
    br = g["build_bud"]('auricular_R', 1)
    bl = g["build_bud"]('auricular_L', -1)
    case_root, lid = g["build_case"]()
    g["place_buds_in_case"](br, bl, case_root)
    for n in ("estuche_base", "estuche_tapa"):
        o = bpy.data.objects[n]
        for p in o.data.polygons:
            p.use_smooth = abs(p.normal.z) < 0.995
    return br, bl, case_root, lid

def pose(shot):
    br = bpy.data.objects['auricular_R']; bl = bpy.data.objects['auricular_L']
    case = bpy.data.objects['estuche']; lid = bpy.data.objects['estuche_pivote_tapa']
    if shot in ("hero",):
        lid.rotation_euler = (math.radians(-105), 0, 0)
        case.rotation_euler = (0, 0, math.radians(-12))
        br.parent = None
        br.location = (0.040, -0.040, 0.0093)
        br.rotation_euler = Euler((0, math.radians(90), math.radians(28)), 'XYZ')
    if shot in ("cerrado", "macro"):
        lid.rotation_euler = (0, 0, 0)
        case.rotation_euler = (0, 0, math.radians(-8))
        for b, loc, rot in ((br, (0.040, -0.040, 0.0093), (0, 90, 28)), (bl, (0.058, -0.002, 0.0093), (0, -90, -35))):
            b.parent = None
            b.location = loc
            b.rotation_euler = Euler([math.radians(v) for v in rot], 'XYZ')
