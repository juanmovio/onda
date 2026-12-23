import sys
sys.path.insert(0, "/home/claude/onda")
from logo import *
from board import *

ROOT = "/mnt/user-data/outputs/artifacts/e773f83f-5e3a-4084-b882-1ca36bd22b44/project/"


def lum(h):
    h = h.lstrip("#")
    rgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(a, b):
    la, lb = sorted([lum(a), lum(b)], reverse=True)
    return (la + 0.05) / (lb + 0.05)


def pattern_svg(width, height, ink, bg, accent=None, t=6, r=22, rows=None, accent_at=(1, 2)):
    step = 2 * r - t
    period = 2 * step
    rows = rows or int(height / (2 * r + 18)) + 2
    parts = [path(rect_d(0, 0, width, height), bg)]
    for ri in range(rows):
        y = ri * (2 * r + 18) - r
        x0 = -period + (ri % 2) * step
        k = 0
        x = x0
        while x < width + period:
            col = accent if (accent and (ri, k) == accent_at) else ink
            parts.append(path(half_d(x + r, y + r, r, t, True), col))
            parts.append(path(half_d(x + r + step, y + r, r, t, False), col))
            x += period
            k += 1
    return parts


colors = [("Hueso", B, "Fondo principal, papel y packaging", "60%"),
          ("Carbón", C, "Texto, logo y producto principal", "25%"),
          ("Nácar", P, "Superficies secundarias, metal", "10%"),
          ("Rojo señal", R, "Un solo acento por pieza", "5%")]

sw = []
for name, hexv, role, share in colors:
    txt = C if lum(hexv) > 0.3 else B
    r_, g_, b_ = (int(hexv[i:i + 2], 16) for i in (1, 3, 5))
    sw.append('''<div style="display: flex; flex-direction: column; gap: 12px; min-width: 0">
  <div style="height: 200px; border-radius: 12px; background: %s; padding: 20px; box-sizing: border-box; display: flex; flex-direction: column; justify-content: space-between; color: %s%s">
    <span style="font-size: 24px; font-weight: 400">%s</span>
    <span style="font-family: 'IBM Plex Mono', monospace; font-size: 12px; line-height: 1.6">%s<br>RGB %d · %d · %d</span>
  </div>
  <p style="margin: 0; font-size: 14px; line-height: 1.45; color: #4A4743">%s · <b style="font-weight: 600; color: #1C1B19">%s</b></p>
</div>''' % (hexv, txt, "; box-shadow: inset 0 0 0 1px #D6D1C7" if hexv == B else "", name, hexv, r_, g_, b_, role, share))

bar = '<div style="display: flex; height: 16px; border-radius: 8px; overflow: hidden">%s</div>' % "".join(
    '<div style="flex: %s; background: %s%s"></div>' % (s.rstrip("%"), h, "; box-shadow: inset 0 0 0 1px #D6D1C7" if h == B else "")
    for _, h, _, s in colors)

checks = [("Carbón sobre hueso", C, B), ("Hueso sobre carbón", B, C), ("Rojo sobre hueso", R, B), ("Hueso sobre rojo", B, R)]
chk = '<div style="display: flex; gap: 28px; font-size: 13px; color: #4A4743">%s</div>' % "".join(
    '<span>%s · <b style="font-weight: 600; color: #1C1B19">%.1f:1</b></span>' % (n, contrast(a, b)) for n, a, b in checks)

palette = '<div style="display: flex; flex-direction: column; gap: 18px">%s%s%s%s</div>' % (
    label("Color"), row(sw, 4), bar, chk)

typo = '''<div style="display: grid; grid-template-columns: minmax(0, 1.5fr) minmax(0, 1fr); gap: 24px">
  <div style="background: #EEEBE4; border-radius: 12px; padding: 40px; display: flex; flex-direction: column; gap: 22px">
    %s
    <p style="margin: 0; font-size: 84px; font-weight: 300; line-height: 1; letter-spacing: -0.02em">sonido que se expande.</p>
    <p style="margin: 0; font-size: 28px; font-weight: 400; line-height: 1.25; max-width: 640px">auriculares inalámbricos diseñados en buenos aires.</p>
    <p style="margin: 0; font-size: 17px; line-height: 1.55; color: #4A4743; max-width: 640px">onda uno cancela el ruido de la ciudad y deja pasar solo lo que querés escuchar. Una vincha de aluminio, dos círculos perfectos y cuarenta horas de batería.</p>
    <p style="margin: 0; font-family: 'IBM Plex Mono', monospace; font-size: 13px; letter-spacing: 0.04em; color: #4A4743">40 H · BLUETOOTH 5.4 · ANC ADAPTATIVO · 248 G</p>
  </div>
  <div style="display: flex; flex-direction: column; gap: 16px">
    <div style="background: #EEEBE4; border-radius: 12px; padding: 28px; display: flex; flex-direction: column; gap: 8px">
      <span style="font-size: 56px; font-weight: 300; line-height: 1">Aa</span>
      <span style="font-size: 18px; font-weight: 500">Urbanist</span>
      <span style="font-size: 14px; line-height: 1.5; color: #4A4743">Titulares en light y textos en regular. Siempre en minúscula, como el logo: es geométrica y comparte el círculo como base.</span>
    </div>
    <div style="background: #EEEBE4; border-radius: 12px; padding: 28px; display: flex; flex-direction: column; gap: 8px">
      <span style="font-family: 'IBM Plex Mono', monospace; font-size: 44px; line-height: 1">Aa</span>
      <span style="font-size: 18px; font-weight: 500">IBM Plex Mono</span>
      <span style="font-size: 14px; line-height: 1.5; color: #4A4743">Datos técnicos, especificaciones y etiquetas. En mayúscula y con espaciado, como en un instrumento de medición.</span>
    </div>
  </div>
</div>''' % label("Tipografía")

pat = pattern_svg(640, 300, "#3A3835", C, R)
pat2 = pattern_svg(640, 300, P, B, None)
patterns = '<div style="display: flex; flex-direction: column; gap: 18px">%s%s</div>' % (label("Patrón · el ciclo repetido"), row([
    figure(svg_inline("".join(pat), (0, 0, 640, 300), 640, "Patrón oscuro"), "Sobre carbón con un ciclo en rojo", bg=C, h=300),
    figure(svg_inline("".join(pat2), (0, 0, 640, 300), 640, "Patrón claro"), "Sobre hueso, tono sobre tono", bg=B, h=300),
]))

rules = '''<div style="display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 24px; font-size: 15px; line-height: 1.5; color: #4A4743">
  <p style="margin: 0"><b style="font-weight: 600; color: #1C1B19">Todo en minúscula.</b> Titulares, logo y bajada: la marca habla bajo y claro.</p>
  <p style="margin: 0"><b style="font-weight: 600; color: #1C1B19">Un solo rojo por pieza.</b> El rojo marca el valle del ciclo o un dato clave, nunca decora.</p>
  <p style="margin: 0"><b style="font-weight: 600; color: #1C1B19">Mucho espacio en blanco.</b> Pocos elementos, alineados a una grilla estricta.</p>
</div>'''

html = page("onda · sistema", "Identidad · sistema visual",
            "Cuatro colores, dos tipografías y un patrón que sale del isotipo. Todo se construye con la misma lógica del logo: un círculo y una línea.",
            "\n".join([palette, typo, patterns, rules]), 1440, 1800)
open(ROOT + "Sistema.dc.html", "w").write(html)
for n, a, b in checks:
    print(n, round(contrast(a, b), 2))
