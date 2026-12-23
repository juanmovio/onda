import json, os, sys
sys.path.insert(0, "/home/claude/onda")
from logo import *
from board import *

ROOT = "/mnt/user-data/outputs/artifacts/e773f83f-5e3a-4084-b882-1ca36bd22b44/project/"
A = json.load(open("/home/claude/onda/assets.json")) if os.path.exists("/home/claude/onda/assets.json") else {}


def img(name, alt, style):
    if name in A:
        return '<img src="%s" alt="%s" style="display: block; %s">' % (A[name], alt, style)
    return '<div data-picture-slot style="%s; background: #E2DED6">%s</div>' % (style, alt)


def boxed(inner, cap):
    return '<div style="display: flex; flex-direction: column; gap: 10px; min-width: 0">%s%s</div>' % (inner, label(cap))


R12 = "border-radius: 12px"
hero = boxed(img("carbon-hero", "onda uno en carbón", "width: 100%; height: 740px; object-fit: cover; " + R12), "onda uno · carbón")

# letter -> product diagram: the n with its arch in red, the o
n_shapes, _ = n(0)
o_shapes, _ = o(130)
letters = svg_inline(render(n_shapes, C, R, ("arch",)) + render(o_shapes, C), (-10, -10, 260, 120), 420, "La n y la o")
diagram = '''<div style="height: 560px; background: #EEEBE4; %s; display: flex; flex-direction: column; justify-content: center; gap: 36px; padding: 48px; box-sizing: border-box">
  %s
  <p style="margin: 0; font-size: 30px; font-weight: 300; line-height: 1.25">la vincha es el arco de la n.<br>las copas son la o.</p>
  <p style="margin: 0; font-size: 15px; line-height: 1.55; color: #4A4743; max-width: 460px">El producto se dibuja con la misma geometría del logo: un arco de aluminio de 19 mm que baja recto hasta dos copas de 92 mm. Bajo el arco cuelga un dosel de tela que apoya en la cabeza.</p>
</div>''' % (R12, letters)
ortho = img("ortho-front", "Vista frontal técnica", "width: 100%; height: 560px; object-fit: cover; " + R12)
row2 = row([boxed(diagram, "Del logo al objeto"), boxed(ortho, "Vista frontal · 238 × 277 mm")])

parts = [("Almohadilla", "espuma viscoelástica"), ("Tela acústica", "malla técnica"), ("Anillo rojo", "el único acento de color"),
         ("Copa", "polímero mate, Ø 92 mm"), ("Tapa", "aluminio con el logo impreso")]
plist = "".join('<div style="display: flex; gap: 14px; align-items: baseline; padding: 12px 0; border-top: 1px solid #CFC9BE"><span style="%s">0%d</span><span style="font-size: 18px">%s</span><span style="font-size: 15px; color: #6B665E">%s</span></div>' % (MONO, i + 1, a, b) for i, (a, b) in enumerate(parts))
exploded = img("carbon-exploded", "Despiece de una copa", "width: 100%; height: 600px; object-fit: cover; " + R12)
row3 = '<div style="display: grid; grid-template-columns: minmax(0, 1.7fr) minmax(0, 1fr); gap: 24px; align-items: center">%s<div style="display: flex; flex-direction: column; gap: 16px"><p style="margin: 0; font-size: 34px; font-weight: 300; line-height: 1.1">cinco piezas.<br>ni una de más.</p>%s</div></div>' % (boxed(exploded, "Despiece de una copa"), plist)

row4 = row([boxed(img("carbon-side", "onda uno carbón de perfil", "width: 100%; height: 480px; object-fit: cover; " + R12), "Carbón · perfil con el logo en la tapa"),
            boxed(img("hueso-hero", "onda uno en hueso", "width: 100%; height: 480px; object-fit: cover; " + R12), "Hueso · cerámica clara y aluminio nácar")])

specs = [("Batería", "40 h"), ("Carga rápida", "10 min = 5 h"), ("Conexión", "Bluetooth 5.4"), ("Cancelación", "ANC adaptativo"), ("Peso", "248 g"), ("Copas", "Ø 92 mm")]
sp = "".join('<div style="display: flex; justify-content: space-between; padding: 14px 0; border-top: 1px solid #CFC9BE"><span style="%s">%s</span><span style="font-size: 18px">%s</span></div>' % (MONO, k, v) for k, v in specs)
turn = img("turntable", "onda uno girando", "width: 100%; height: 420px; object-fit: cover; " + R12)
row5 = '<div style="display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr) minmax(0, 1fr); gap: 24px; align-items: start">%s%s%s</div>' % (
    '<div style="display: flex; flex-direction: column; gap: 6px">%s%s</div>' % (label("Datos (producto conceptual)"), sp),
    boxed(turn, "Giro 360°"),
    boxed(img("detail", "Detalle de la copa y el anillo rojo", "width: 100%; height: 420px; object-fit: cover; " + R12), "Detalle · anillo rojo y pivote"))

html = page("onda uno", "Producto · auriculares inalámbricos",
            "El primer producto de la marca: auriculares over-ear con cancelación de ruido, diseñados con la misma geometría del logo.",
            "\n".join([hero, row2, row3, row4, row5]), 1440, 3420)
open(ROOT + "Producto.dc.html", "w").write(html)
print("ok", sorted(A))
