import os, sys
sys.path.insert(0, "/home/claude/onda")
from logo import *
from board import *

ROOT = "/mnt/user-data/outputs/artifacts/e773f83f-5e3a-4084-b882-1ca36bd22b44/project/"
EXP = "/mnt/user-data/outputs/onda/logo/"
os.makedirs(EXP, exist_ok=True)

ws, ww = wordmark()
cs, cw = cycle()


def wm(width, ink=C, label="onda"):
    return svg_inline(render(ws, ink), WM_VB, width, label)


# --- construction diagram ---
guides = []
for y, col in ((-ASC - OSC, Q), (-OSC, R), (100 - OSC, R), (OSC, Q), (100 + OSC, Q)):
    guides.append(path(rect_d(-30, y - 0.4, WM_W + 60, 0.8), col))
x = 0
for i in range(4):
    cy = 50 + DYS[i]
    guides.append(path(ring_d(x + 50, cy, 50.4, 0.8), R))
    guides.append(path(rect_d(x + 49.6, cy - 3, 0.8, 6), R))
    guides.append(path(rect_d(x + 47, cy - 0.4, 6, 0.8), R))
    x += 100 + GAP
constr = svg_inline(render(ws, "#9A948A") + "".join(guides), (-40, -ASC - OSC - 20, WM_W + 80, 100 + ASC + 2 * OSC + 40), 720, "Construcción del logo")

# --- clear space: box at half an o (50 units) around the mark ---
m = 50
box = []
bx0, by0, bx1, by1 = -m, -ASC - OSC - m, WM_W + m, 100 + OSC + m
for (x0, y0, w, h) in ((bx0, by0, bx1 - bx0, 1), (bx0, by1 - 1, bx1 - bx0, 1), (bx0, by0, 1, by1 - by0), (bx1 - 1, by0, 1, by1 - by0)):
    box.append(path(rect_d(x0, y0, w, h), R))
# half-o markers in the corners
box.append(path(half_d(-m / 2, -ASC - m / 2, 25, 1.4, True), R))
clear = svg_inline(render(ws) + "".join(box), (bx0 - 8, by0 - 8, bx1 - bx0 + 16, by1 - by0 + 16), 300, "Área de seguridad")

# --- isotype ---
iso = svg_inline(render(cs, C, R, ("trough",)), (-6, -6, cw + 12, 112), 150, "Isotipo onda")
ics, icw = cycle(t=14, r=36)
icon_inner = path(rect_d(0, 0, 200, 200), C) + '<g transform="translate(%s 64)">%s</g>' % (f((200 - icw) / 2), render(ics, B, R, ("trough",)))
icon = '<div style="width: 128px; height: 128px; border-radius: 30px; overflow: hidden">%s</div>' % svg_inline(icon_inner, (0, 0, 200, 200), 128, "Ícono de app onda")
lk, lkw = lockup()
lock = svg_inline(lk, (-4, -ASC - OSC - 4, lkw + 8, 100 + ASC + 2 * OSC + 8), 380, "onda con isotipo")

body = []
body.append(figure(wm(720), "Wordmark · versión principal", h=440))
body.append(row([
    figure(wm(300, B), "Negativo sobre carbón", bg=C, h=220),
    figure(wm(300, B), "Sobre rojo señal", bg=R, h=220),
    figure(wm(300, C), "Sobre nácar", bg=P, h=220),
]))
body.append(row([
    figure(constr, "Construcción · un círculo y una línea", h=340),
    figure(clear, "Área de seguridad · media o alrededor", h=340),
], cols=None))
body[-1] = body[-1].replace("repeat(2, minmax(0, 1fr))", "minmax(0, 1.9fr) minmax(0, 1fr)")
legend = ('<div style="display: flex; gap: 40px; font-size: 14px; line-height: 1.5; color: #4A4743">'
          '<span><b style="font-weight: 600; color: #1C1B19">Módulo</b> · la o, un círculo de 100 unidades</span>'
          '<span><b style="font-weight: 600; color: #1C1B19">Trazo</b> · 8 unidades, monolineal</span>'
          '<span><b style="font-weight: 600; color: #1C1B19">Onda</b> · o y d suben 11, n y a bajan 11</span>'
          '<span><b style="font-weight: 600; color: #1C1B19">Tamaño mínimo</b> · 72 px o 18 mm de ancho</span></div>')
body.append(legend)
body.append(row([
    figure(iso, "Isotipo · un ciclo: cresta y valle", h=220),
    figure(icon, "Ícono de app · trazo reforzado", h=220),
    figure(lock, "Firma completa", h=220),
], cols=None))
body[-1] = body[-1].replace("repeat(3, minmax(0, 1fr))", "minmax(0, 1fr) minmax(0, 1fr) minmax(0, 1.6fr)")

import json
_A = json.load(open("/home/claude/onda/assets.json"))
gif = '<img src="%s" alt="Animación del logo: el ciclo se cierra en la o y aparece onda" style="display: block; height: 360px; width: 360px">' % _A["logo-anim"]
body.append(row([figure(gif, "Animación · el ciclo se cierra en la o y llega la palabra", h=400),
                 figure('<p style="margin: 0; max-width: 440px; font-size: 20px; font-weight: 300; line-height: 1.45">El logo se anima contando su idea: primero se dibuja un ciclo, cresta y valle; el valle se desliza bajo la cresta y forma la o; después llegan n, d y a.</p>', "Guion de la animación · 5 segundos", h=400)], cols=None))
html = page("onda · logo", "Identidad · logo final",
            "Un wordmark en minúscula, liviano y monolineal, construido con un solo círculo y una sola línea. Las letras suben y bajan: la palabra misma es una onda. "
            "El isotipo es la misma o abierta en dos mitades: un ciclo completo de onda.",
            "\n".join(body), 1440, 2280)
open(ROOT + "LogoFinal.dc.html", "w").write(html)

# --- SVG exports ---
for name, ink in (("carbon", C), ("hueso", B), ("rojo", R)):
    open(EXP + "onda-wordmark-%s.svg" % name, "w").write(svg_file(render(ws, ink), WM_VB))
    open(EXP + "onda-isotipo-%s.svg" % name, "w").write(svg_file(render(cs, ink), (-4, -4, cw + 8, 108)))
open(EXP + "onda-isotipo-carbon-rojo.svg", "w").write(svg_file(render(cs, C, R, ("trough",)), (-4, -4, cw + 8, 108)))
open(EXP + "onda-firma-carbon.svg", "w").write(svg_file(lk, (-4, -ASC - OSC - 4, lkw + 8, 100 + ASC + 2 * OSC + 8)))
open(EXP + "onda-icono-app.svg", "w").write(svg_file(icon_inner, (0, 0, 200, 200), 1024))

# preview
prev = svg_file('<rect x="-20" y="-80" width="1000" height="560" fill="#F7F5F0"/>' +
                '<g transform="translate(0 0)">%s</g>' % render(ws) +
                '<g transform="translate(500 0)">%s</g>' % render(cs, C, R, ("trough",)) +
                '<g transform="translate(0 200) scale(0.9)">%s</g>' % "".join(guides) +
                '<g transform="translate(0 200) scale(0.9)">%s</g>' % render(ws, "#9A948A") +
                '<g transform="translate(560 220) scale(0.8)">%s</g>' % icon_inner,
                (-20, -80, 1000, 560), 1000)
open("/tmp/logo_prev.svg", "w").write(prev)
print("ok", ww, cw, lkw)
