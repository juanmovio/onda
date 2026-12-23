import sys
sys.path.insert(0, "/home/claude/onda")
from logo import *
from board import *
from gen_system import pattern_svg

ROOT = "/mnt/user-data/outputs/artifacts/e773f83f-5e3a-4084-b882-1ca36bd22b44/project/"
ws, ww = wordmark()
cs, cw = cycle()


def wm(width, ink):
    return svg_inline(render(ws, ink), WM_VB, width, "onda")


def picto(width, ink, accent=R, t=3.2):
    """The headphones drawn with the logo's own geometry: the arch of the n and two o's."""
    parts = []
    # arch (half ring) + straight stems
    parts.append(path(half_d(100, 70, 70, t, True), ink))
    parts.append(path(rect_d(30, 70, t, 60), ink))
    parts.append(path(rect_d(170 - t, 70, t, 60), ink))
    # canopy (inner arch)
    parts.append(path(half_d(100, 82, 58, t * 0.8, True), ink))
    # cups (the o) seen from the front, as two tall rounded shapes -> use rings
    parts.append(path(ring_d(30 + t / 2, 160, 30, t), ink))
    parts.append(path(ring_d(170 - t / 2, 160, 30, t), ink))
    parts.append(path(ring_d(30 + t / 2, 160, 22, t * 0.7), accent))
    parts.append(path(ring_d(170 - t / 2, 160, 22, t * 0.7), accent))
    return svg_inline("".join(parts), (-6, -6, 212, 204), width, "Pictograma de onda uno")


def face_front(w, h):
    pat = pattern_svg(w, 110, "#D6D1C7", "#EEEBE4", R, t=3, r=12, accent_at=(1, 3))
    return '''<div style="position: relative; width: %dpx; height: %dpx; background: #EEEBE4; overflow: hidden; display: flex; flex-direction: column; justify-content: space-between; box-sizing: border-box">
  %s
  <div style="display: flex; justify-content: center">%s</div>
  <div style="padding: 28px; display: flex; justify-content: space-between; align-items: flex-end">
    %s
    <div style="text-align: right; font-family: 'IBM Plex Mono', monospace; font-size: 10px; letter-spacing: 0.08em; color: #4A4743; line-height: 1.6">ONDA UNO<br>AURICULARES<br>INALÁMBRICOS</div>
  </div>
</div>''' % (w, h, svg_inline("".join(pat), (0, 0, w, 110), w), picto(int(w * 0.42), C), wm(int(w * 0.36), C))


def face_side(w, h):
    return '''<div style="width: %dpx; height: %dpx; background: #1C1B19; display: flex; flex-direction: column; align-items: center; justify-content: space-between; padding: 26px 0; box-sizing: border-box">
  %s
  <div style="writing-mode: vertical-rl; transform: rotate(180deg); font-family: 'IBM Plex Mono', monospace; font-size: 10px; letter-spacing: 0.14em; color: #D6D1C7">SONIDO QUE SE EXPANDE</div>
  %s
</div>''' % (w, h, svg_inline(render(cs, B, R, ("trough",)), (-4, -4, cw + 8, 108), int(w * 0.5)),
             svg_inline(render(ws, B), WM_VB, int(w * 0.62)))


def face_top(w, h):
    pat = pattern_svg(w, h, "#3A3835", C, R, t=3, r=12, accent_at=(2, 4))
    return '<div style="width: %dpx; height: %dpx; overflow: hidden">%s</div>' % (w, h, svg_inline("".join(pat), (0, 0, w, h), w))


def face_back(w, h):
    rows = [("Batería", "40 h"), ("Conexión", "Bluetooth 5.4 · multipunto"), ("Cancelación", "ANC adaptativo"),
            ("Peso", "248 g"), ("Carga", "USB-C · 10 min = 5 h"), ("Terminación", "carbón")]
    trs = "".join('<div style="display: flex; justify-content: space-between; border-top: 1px solid #D6D1C7; padding: 8px 0"><span>%s</span><span>%s</span></div>' % r for r in rows)
    return '''<div style="width: %dpx; height: %dpx; background: #EEEBE4; padding: 30px; box-sizing: border-box; display: flex; flex-direction: column; justify-content: space-between">
  <p style="margin: 0; font-size: 26px; font-weight: 300; line-height: 1.15; color: #1C1B19">sonido que<br>se expande.</p>
  <div style="font-family: 'IBM Plex Mono', monospace; font-size: 10px; letter-spacing: 0.04em; color: #4A4743">%s</div>
  <div style="display: flex; justify-content: space-between; align-items: center">%s<span style="font-family: 'IBM Plex Mono', monospace; font-size: 9px; color: #6B665E">DISEÑADO EN BUENOS AIRES</span></div>
</div>''' % (w, h, trs, svg_inline(render(cs, C, R, ("trough",)), (-4, -4, cw + 8, 108), 46))


# 3D box mockup with CSS transforms
S, D = 300, 110   # face size, depth
box3d = '''<div style="width: 100%%; height: 100%%; display: flex; align-items: center; justify-content: center; perspective: 1700px">
  <div style="position: relative; width: %(S)dpx; height: %(S)dpx; transform-style: preserve-3d; transform: rotateX(-14deg) rotateY(-32deg)">
    <div style="position: absolute; left: 0; top: 0; transform: translateZ(%(hd)dpx)">%(front)s</div>
    <div style="position: absolute; left: %(sx)dpx; top: 0; transform: rotateY(90deg) translateZ(%(hs)dpx)">%(side)s</div>
    <div style="position: absolute; left: 0; top: %(sx)dpx; transform: rotateX(90deg) translateZ(%(hs)dpx)">%(top)s</div>
  </div>
</div>''' % dict(S=S, hd=D // 2, sx=(S - D) // 2, hs=S // 2, front=face_front(S, S), side=face_side(D, S), top=face_top(S, D))

stage = ('<div style="height: 520px; border-radius: 12px; background: #D6D1C7; overflow: hidden">%s</div>' % box3d)

flat = '''<div style="display: flex; gap: 0; align-items: flex-start; justify-content: center; padding: 36px; background: #F0EDE7; border-radius: 12px; overflow: hidden">
  <div style="display: flex; flex-direction: column; align-items: flex-start">
    <div style="margin-left: 110px">%s</div>
    <div style="display: flex">%s%s%s%s</div>
  </div>
</div>''' % (face_top(300, 110), face_side(110, 300), face_front(300, 300), face_side(110, 300), face_back(300, 300))

notes = '''<div style="display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 24px; font-size: 15px; line-height: 1.5; color: #4A4743">
  <p style="margin: 0"><b style="font-weight: 600; color: #1C1B19">El producto dibujado con el logo.</b> En el frente, los auriculares son el arco de la n y dos o: una sola línea fina, sin foto.</p>
  <p style="margin: 0"><b style="font-weight: 600; color: #1C1B19">El patrón como cierre.</b> La tapa lleva el ciclo repetido; un solo ciclo en rojo marca dónde se abre.</p>
  <p style="margin: 0"><b style="font-weight: 600; color: #1C1B19">Cartón hueso y laterales carbón.</b> Impresión en dos tintas más un rojo directo; sin plástico.</p>
</div>'''

body = "\n".join([
    '<div style="display: flex; flex-direction: column; gap: 10px">%s%s</div>' % (stage, label("Caja · vista en perspectiva")),
    '<div style="display: flex; flex-direction: column; gap: 10px">%s%s</div>' % (flat, label("Caras · tapa, lateral, frente, lateral y dorso")),
    notes,
])
html = page("onda uno · packaging", "Piezas · packaging",
            "Una caja de cartón hueso con laterales carbón. Sin foto de producto: los auriculares se dibujan con la misma línea del logo.",
            body, 1440, 1400)
open(ROOT + "Packaging.dc.html", "w").write(html)
print("ok")
