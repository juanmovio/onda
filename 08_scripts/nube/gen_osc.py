import sys
sys.path.insert(0, "/home/claude/onda")
from logo import *
from board import *
ROOT = "/mnt/user-data/outputs/artifacts/e773f83f-5e3a-4084-b882-1ca36bd22b44/project/"

def osc(amp):
    shapes, x = [], 0
    for k, fn in enumerate((o, n, d, a)):
        s, w = fn(x)
        dy = -amp if k % 2 == 0 else amp   # o y d suben, n y a bajan: la palabra vibra
        shapes += [(dd, role, dy) for dd, role in s]
        x += w + GAP
    return "".join('<g transform="translate(0 %s)">%s</g>' % (f(dy), path(dd, C)) for dd, role, dy in shapes)

vb = (-6, -ASC - 18, WM_W + 12, 100 + ASC + 36)
items = []
for amp, name in ((0, "Alineada · la versión actual"), (4, "Oscila suave · ±4"), (7, "Oscila media · ±7"), (11, "Oscila marcada · ±11")):
    items.append(figure(svg_inline(osc(amp), vb, 520, "onda " + name), name, h=300))
body = row(items[:2]) + "\n" + row(items[2:])
html = page("onda que oscila", "Identidad · variante del logo",
            "El mismo wordmark liviano, con las letras desalineadas como una onda: la o y la d suben, la n y la a bajan. Elegí la intensidad.",
            body, 1440, 1040)
open(ROOT + "LogoOscila.dc.html", "w").write(html)
print("ok")
