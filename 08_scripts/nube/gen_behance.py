"""Behance case: one tall 1400 px artboard, built from modules, ready to export as images."""
import json, os, sys
sys.path.insert(0, "/home/claude/onda")
from logo import *
from board import FONTS
import gen_pack  # reuse the packaging faces (writes Packaging.dc.html again, unchanged)

ROOT = "/mnt/user-data/outputs/artifacts/e773f83f-5e3a-4084-b882-1ca36bd22b44/project/"
A = json.load(open("/home/claude/onda/assets.json"))
ws, ww = wordmark()
cs, cw = cycle()
mono = "font-family: 'IBM Plex Mono', monospace; font-size: 13px; letter-spacing: 0.08em; text-transform: uppercase"


def img(name, alt, style):
    if name in A:
        return '<img src="%s" alt="%s" style="display: block; %s">' % (A[name], alt, style)
    return '<div data-picture-slot style="%s; background: #E2DED6">%s</div>' % (style, alt)


def wm(width, ink=C):
    return svg_inline(render(ws, ink), WM_VB, width, "onda")


def iso(width, ink=C, accent=R):
    return svg_inline(render(cs, ink, accent, ("trough",)), (-4, -4, cw + 8, 108), width, "Isotipo onda")


def module(h, bg, inner, extra=""):
    return '<section style="position: relative; height: %dpx; background: %s; overflow: hidden; %s">%s</section>' % (h, bg, extra, inner)


M = []
# 1 cover
M.append(module(980, "#EEEBE4", '''%s
  <div style="position: absolute; left: 80px; top: 72px">%s</div>
  <div style="position: absolute; left: 80px; bottom: 72px; display: flex; flex-direction: column; gap: 10px">
    <span style="%s; color: #6B665E">identidad visual · producto · motion</span>
    <span style="font-size: 44px; font-weight: 300">onda uno · sonido que se expande.</span>
  </div>''' % (img("carbon-hero", "onda uno", "position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover"), wm(240), mono)))

# 2 concept
o_svg = svg_inline(render([(ring_d(50, 50, 51.2, T), "o")], B), (-4, -4, 108, 108), 200, "La letra o")
M.append(module(760, "#1C1B19", '''<div style="position: absolute; inset: 0; display: flex; flex-direction: column; justify-content: center; align-items: center; gap: 64px; color: #EEEBE4">
  <div style="display: flex; align-items: center; gap: 56px">%s<span style="font-size: 56px; font-weight: 200; color: #6B665E">→</span>%s</div>
  <p style="margin: 0; font-size: 46px; font-weight: 300; text-align: center; line-height: 1.2">subilo.<br><span style="color: #9A948A">graves que se sienten, silencio cuando lo pedís.</span></p>
</div>''' % (o_svg, iso(400, B, R))))

# 3 logo
guides = []
for y in (-OSC, 100 - OSC, OSC, 100 + OSC):
    guides.append(path(rect_d(-30, y - 0.35, WM_W + 60, 0.7), R))
x = 0
for i in range(4):
    guides.append(path(ring_d(x + 50, 50 + DYS[i], 50.35, 0.7), R))
    x += 100 + GAP
constr = svg_inline(render(ws, "#9A948A") + "".join(guides), (-40, -ASC - OSC - 20, WM_W + 80, 100 + ASC + 2 * OSC + 40), 900, "Construcción")
M.append(module(1000, "#EEEBE4", '''<div style="position: absolute; inset: 0; display: flex; flex-direction: column; justify-content: center; align-items: center; gap: 72px">
  %s
  %s
  <span style="%s; color: #6B665E">un círculo de 100 · un trazo de 8 · una onda de ±11</span>
</div>''' % (wm(820), constr, mono)))

# 4 versions + icon + animation
icon_s, icon_w = cycle(t=14, r=36)
icon_inner = path(rect_d(0, 0, 200, 200), C) + '<g transform="translate(%s 64)">%s</g>' % (f((200 - icon_w) / 2), render(icon_s, B, R, ("trough",)))
M.append(module(760, "#F7F5F0", '''<div style="position: absolute; inset: 80px; display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 24px">
  <div style="display: grid; grid-template-rows: repeat(2, minmax(0, 1fr)); gap: 24px">
    <div style="background: #1C1B19; border-radius: 16px; display: flex; align-items: center; justify-content: center">%s</div>
    <div style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 24px">
      <div style="background: #B3322A; border-radius: 16px; display: flex; align-items: center; justify-content: center">%s</div>
      <div style="background: #D6D1C7; border-radius: 16px; display: flex; align-items: center; justify-content: center"><div style="width: 120px; height: 120px; border-radius: 28px; overflow: hidden">%s</div></div>
    </div>
  </div>
  <div style="background: #EEEBE4; border-radius: 16px; display: flex; align-items: center; justify-content: center">%s</div>
</div>''' % (wm(360, B), iso(200, B, C), svg_inline(icon_inner, (0, 0, 200, 200), 120, "Ícono de app"),
             img("logo-anim", "Animación del logo", "width: 520px; height: 520px"))))

# 5 colour + type
sw = "".join('<div style="flex: %s; background: %s; display: flex; flex-direction: column; justify-content: flex-end; padding: 28px; color: %s; %s"><span style="font-size: 26px; font-weight: 400">%s</span><span style="%s; font-size: 12px">%s</span></div>' % (
    fl, hx, tc, "box-shadow: inset 0 0 0 1px #D6D1C7" if hx == B else "", nm, mono, hx)
    for fl, hx, tc, nm in ((6, B, C, "hueso"), (2.5, C, B, "carbón"), (1, P, C, "nácar"), (0.6, R, B, "rojo")))
M.append(module(900, "#F7F5F0", '''<div style="position: absolute; inset: 80px; display: flex; flex-direction: column; gap: 48px">
  <div style="display: flex; height: 300px; border-radius: 16px; overflow: hidden">%s</div>
  <div style="display: flex; justify-content: space-between; align-items: flex-end; gap: 48px">
    <p style="margin: 0; font-size: 120px; font-weight: 300; line-height: 0.95; letter-spacing: -0.03em">sonido que<br>se expande.</p>
    <div style="display: flex; flex-direction: column; gap: 10px; text-align: right"><span style="font-size: 22px">Urbanist · light y regular</span><span style="%s; color: #4A4743">IBM Plex Mono · datos técnicos</span></div>
  </div>
</div>''' % (sw, mono)))

# 6 product, light colourway on dark
M.append(module(1050, "#1C1B19", img("hueso-hero", "onda uno en hueso", "width: 100%; height: 100%; object-fit: cover")))

# 7 letter -> product
n_shapes, _ = n(0)
o_shapes, _ = o(130)
letters = svg_inline(render(n_shapes, C, R, ("arch",)) + render(o_shapes, C), (-10, -10, 260, 120), 440, "La n y la o")
M.append(module(860, "#EEEBE4", '''<div style="position: absolute; inset: 0; display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); align-items: center">
  <div style="padding: 80px; display: flex; flex-direction: column; gap: 40px">%s<p style="margin: 0; font-size: 44px; font-weight: 300; line-height: 1.15">la vincha es el arco de la n.<br>las copas son la o.</p></div>
  %s
</div>''' % (letters, img("ortho-front", "Vista frontal técnica", "width: 100%; height: 860px; object-fit: cover"))))

# 8 exploded
parts = ["almohadilla", "tela acústica", "anillo rojo", "copa", "tapa con logo"]
pl = "".join('<span style="%s; color: #4A4743">0%d · %s</span>' % (mono, i + 1, p) for i, p in enumerate(parts))
M.append(module(1050, "#EEEBE4", '''%s
  <p style="position: absolute; left: 80px; top: 72px; margin: 0; font-size: 56px; font-weight: 300; line-height: 1.05">cinco piezas.<br>ni una de más.</p>
  <div style="position: absolute; left: 80px; bottom: 72px; display: flex; gap: 36px">%s</div>''' % (
    img("carbon-exploded", "Despiece", "position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover"), pl)))

# 9 turntable + detail
M.append(module(760, "#F7F5F0", '''<div style="position: absolute; inset: 80px; display: grid; grid-template-columns: minmax(0, 1.3fr) minmax(0, 1fr); gap: 24px">
  <div style="border-radius: 16px; overflow: hidden">%s</div>
  <div style="border-radius: 16px; overflow: hidden">%s</div>
</div>''' % (img("turntable", "Giro 360", "width: 100%; height: 100%; object-fit: cover"), img("detail", "Detalle", "width: 100%; height: 100%; object-fit: cover"))))

# 10 packaging
M.append(module(860, "#D6D1C7", gen_pack.box3d.replace("perspective: 1700px", "perspective: 1700px; transform: scale(1.5)")))

# 11 social
posts = "".join('<div style="width: 378px; height: 472px; overflow: hidden; border-radius: 12px; flex: none"><div style="width: 1080px; height: 1350px; transform: scale(0.35); transform-origin: 0 0"><dc-import name="%s" hint-size="1080px,1350px"></dc-import></div></div>' % p for p in ("Post1", "Post2", "Post3"))
M.append(module(700, "#F7F5F0", '<div style="position: absolute; inset: 0; display: flex; gap: 24px; align-items: center; justify-content: center">%s</div>' % posts))

# 12 credits
M.append(module(520, "#1C1B19", '''<div style="position: absolute; inset: 80px; display: flex; flex-direction: column; justify-content: space-between; color: #EEEBE4">
  %s
  <div style="display: flex; justify-content: space-between; align-items: flex-end; gap: 48px">
    <div style="display: flex; flex-direction: column; gap: 8px"><span style="font-size: 34px; font-weight: 300">Juan Manuel Movio</span><span style="%s; color: #9A948A">diseño multimedial</span></div>
    <span style="%s; color: #9A948A; text-align: right">identidad · modelado y render 3d · motion · web<br>proyecto conceptual · 2026</span>
  </div>
</div>''' % (wm(260, B), mono, mono)))

total = sum(int(m.split("height: ")[1].split("px")[0]) for m in M)
html = '''<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>onda · caso para Behance</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?%s&display=swap" rel="stylesheet">
<style>
body{margin:0}
</style>
</helmet>
<div style="width: 1400px; height: %dpx; font-family: 'Urbanist', system-ui, sans-serif; color: #1C1B19; background: #F7F5F0">
%s
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{"$preview":{"width":1400,"height":%d}}'>
class Component extends DCLogic {
  renderVals() {
    return {};
  }
}
</script>
</body>
</html>
''' % (FONTS, total, "\n".join(M), total)
open(ROOT + "Behance.dc.html", "w").write(html)
print("ok", total)
