"""Landing page for onda uno (a fluid PAGE artboard) + social posts.
Image URLs come from /home/claude/onda/assets.json ({name: "/_blob/..."})."""
import json, os, sys
sys.path.insert(0, "/home/claude/onda")
from logo import *
from board import FONTS, MONO

ROOT = "/mnt/user-data/outputs/artifacts/e773f83f-5e3a-4084-b882-1ca36bd22b44/project/"
A = json.load(open("/home/claude/onda/assets.json")) if os.path.exists("/home/claude/onda/assets.json") else {}
ws, ww = wordmark()
cs, cw = cycle()


def img(name, alt, style):
    if name in A:
        return '<img src="%s" alt="%s" style="display: block; %s">' % (A[name], alt, style)
    return '<div data-picture-slot style="%s; background: #E2DED6">%s</div>' % (style, alt)


def wm(width, ink=C, label="onda"):
    return svg_inline(render(ws, ink), WM_VB, width, label)


def iso(width, ink=C, accent=R):
    return svg_inline(render(cs, ink, accent, ("trough",)), (-4, -4, cw + 8, 108), width, "Isotipo onda")


HEAD = '''<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>%s</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?%s&display=swap" rel="stylesheet">
<style>
body{margin:0}
a{color:#1C1B19}a:hover{color:#B3322A}
</style>
</helmet>
'''
TAIL = '''</x-dc>
<script type="text/x-dc" data-dc-script data-props='{"$preview":{"width":%d,"height":%d}}'>
class Component extends DCLogic {
  renderVals() {
    return {};
  }
}
</script>
</body>
</html>
'''

mono = "font-family: 'IBM Plex Mono', monospace; font-size: 12px; letter-spacing: 0.08em; text-transform: uppercase"

specs = [("Batería", "40 horas"), ("Carga rápida", "10 min = 5 h"), ("Conexión", "Bluetooth 5.4, multipunto"),
         ("Cancelación de ruido", "Adaptativa"), ("Peso", "248 g"), ("Copas", "Ø 92 mm")]
spec_html = "".join('<div style="border-top: 1px solid #CFC9BE; padding: 18px 0; display: flex; justify-content: space-between; gap: 16px"><span style="%s; color: #6B665E">%s</span><span style="font-size: 18px">%s</span></div>' % (mono, k, v) for k, v in specs)

parts = [("almohadilla", "Almohadillas de espuma viscoelástica"), ("tela", "Tela acústica"), ("anillo", "Anillo rojo, la única nota de color"),
         ("copa", "Copa de polímero mate"), ("tapa", "Tapa de aluminio con el logo")]
parts_html = "".join('<li style="display: flex; gap: 14px; align-items: baseline; padding: 10px 0; border-top: 1px solid #CFC9BE"><span style="%s; color: #6B665E">0%d</span><span style="font-size: 17px">%s</span></li>' % (mono, i + 1, t) for i, (_, t) in enumerate(parts))

page = HEAD % ("onda uno · web de lanzamiento", FONTS) + '''<div style="min-height: 100vh; background: #EEEBE4; color: #1C1B19; font-family: 'Urbanist', system-ui, sans-serif">
  <nav style="max-width: 1280px; margin: 0 auto; padding: 24px 32px; display: flex; flex-wrap: wrap; gap: 16px 32px; align-items: center; justify-content: space-between">
    <a href="#inicio" aria-label="onda, inicio" style="display: flex">%(wm_nav)s</a>
    <div style="display: flex; flex-wrap: wrap; gap: 8px 28px; align-items: center; font-size: 16px">
      <a href="#diseno" style="text-decoration: none">diseño</a>
      <a href="#despiece" style="text-decoration: none">por dentro</a>
      <a href="#datos" style="text-decoration: none">datos</a>
      <a href="#reservar" style="text-decoration: none; background: #1C1B19; color: #EEEBE4; padding: 12px 22px; border-radius: 999px">reservar</a>
    </div>
  </nav>

  <header id="inicio" style="max-width: 1280px; margin: 0 auto; padding: 24px 32px 0; display: flex; flex-wrap: wrap; gap: 32px; align-items: center">
    <div style="flex: 1 1 420px; min-width: 0; display: flex; flex-direction: column; gap: 24px">
      <p style="margin: 0; %(mono)s; color: #6B665E">onda uno · auriculares inalámbricos</p>
      <h1 style="margin: 0; font-size: clamp(56px, 8vw, 112px); font-weight: 300; line-height: 0.95; letter-spacing: -0.03em">sonido que se expande.</h1>
      <p style="margin: 0; font-size: 20px; line-height: 1.5; color: #4A4743; max-width: 460px">Una vincha de aluminio, dos círculos perfectos y cuarenta horas de música. Diseñados en Buenos Aires.</p>
      <div style="display: flex; flex-wrap: wrap; gap: 12px">
        <a id="reservar" href="#reservar" style="text-decoration: none; background: #1C1B19; color: #EEEBE4; padding: 16px 28px; border-radius: 999px; font-size: 17px">reservar onda uno</a>
        <a href="#diseno" style="text-decoration: none; border: 1px solid #1C1B19; padding: 16px 28px; border-radius: 999px; font-size: 17px">ver el diseño</a>
      </div>
    </div>
    <div style="flex: 1 1 520px; min-width: 0">%(hero)s</div>
  </header>

  <section style="background: #1C1B19; color: #EEEBE4; margin-top: 72px">
    <div style="max-width: 1280px; margin: 0 auto; padding: 96px 32px; display: flex; flex-wrap: wrap; gap: 48px; align-items: center">
      <div style="flex: 1 1 380px; display: flex; gap: 28px; align-items: center">%(o_big)s<span style="font-size: 40px; color: #6B665E">→</span>%(iso_big)s</div>
      <div style="flex: 1 1 420px; display: flex; flex-direction: column; gap: 18px">
        <h2 style="margin: 0; font-size: clamp(36px, 5vw, 56px); font-weight: 300; line-height: 1.05">subilo.</h2>
        <p style="margin: 0; font-size: 19px; line-height: 1.55; color: #CFC9BE; max-width: 520px">Graves que se sienten, agudos limpios y silencio cuando lo pedís. onda uno está hecho para escuchar más fuerte, sin cables y todo el día.</p>
      </div>
    </div>
  </section>

  <section id="diseno" style="max-width: 1280px; margin: 0 auto; padding: 96px 32px; display: flex; flex-wrap: wrap; gap: 48px; align-items: center">
    <div style="flex: 1 1 420px; display: flex; flex-direction: column; gap: 18px">
      <p style="margin: 0; %(mono)s; color: #6B665E">diseño</p>
      <h2 style="margin: 0; font-size: clamp(36px, 5vw, 56px); font-weight: 300; line-height: 1.05">la vincha es el arco de la n. las copas son la o.</h2>
      <p style="margin: 0; font-size: 19px; line-height: 1.55; color: #4A4743; max-width: 520px">onda uno se dibuja con la misma línea que el logo. Un arco de aluminio de 19 mm, un dosel de tela que apoya suave sobre la cabeza y dos copas perfectamente circulares.</p>
    </div>
    <div style="flex: 1 1 520px; min-width: 0">%(ortho)s</div>
  </section>

  <section id="despiece" style="background: #E2DED6">
    <div style="max-width: 1280px; margin: 0 auto; padding: 96px 32px; display: flex; flex-wrap: wrap; gap: 48px; align-items: center">
      <div style="flex: 1 1 560px; min-width: 0">%(exploded)s</div>
      <div style="flex: 1 1 360px; display: flex; flex-direction: column; gap: 18px">
        <p style="margin: 0; %(mono)s; color: #6B665E">por dentro</p>
        <h2 style="margin: 0; font-size: clamp(36px, 5vw, 52px); font-weight: 300; line-height: 1.05">cinco piezas. ni una de más.</h2>
        <ol style="list-style: none; margin: 0; padding: 0">%(parts)s</ol>
      </div>
    </div>
  </section>

  <section style="max-width: 1280px; margin: 0 auto; padding: 96px 32px; display: flex; flex-direction: column; gap: 32px">
    <h2 style="margin: 0; font-size: clamp(36px, 5vw, 52px); font-weight: 300">dos terminaciones.</h2>
    <div style="display: flex; flex-wrap: wrap; gap: 24px">
      <figure style="flex: 1 1 400px; margin: 0; display: flex; flex-direction: column; gap: 12px">%(c_carbon)s<figcaption style="font-size: 18px">carbón <span style="color: #6B665E">· polímero mate y aluminio oscuro</span></figcaption></figure>
      <figure style="flex: 1 1 400px; margin: 0; display: flex; flex-direction: column; gap: 12px">%(c_hueso)s<figcaption style="font-size: 18px">hueso <span style="color: #6B665E">· cerámica clara y aluminio nácar</span></figcaption></figure>
    </div>
  </section>

  <section id="datos" style="max-width: 1280px; margin: 0 auto; padding: 0 32px 96px; display: flex; flex-wrap: wrap; gap: 48px">
    <h2 style="flex: 1 1 300px; margin: 0; font-size: clamp(36px, 5vw, 52px); font-weight: 300">los datos.</h2>
    <div style="flex: 2 1 560px">%(specs)s</div>
  </section>

  <footer style="background: #1C1B19; color: #EEEBE4">
    <div style="max-width: 1280px; margin: 0 auto; padding: 72px 32px; display: flex; flex-wrap: wrap; gap: 32px; justify-content: space-between; align-items: flex-end">
      %(wm_foot)s
      <p style="margin: 0; %(mono)s; color: #9A948A">diseñado en buenos aires · 2027</p>
    </div>
  </footer>
</div>
''' % dict(
    wm_nav=wm(96), mono=mono,
    hero=img("carbon-hero", "onda uno en carbón", "width: 100%; height: auto; aspect-ratio: 4 / 3; object-fit: cover; border-radius: 12px"),
    o_big=svg_inline(render([(ring_d(50, 50, 51.2, T), "o")]), (-4, -4, 108, 108), 110, "La letra o"),
    iso_big=iso(210, B, R),
    ortho=img("ortho-front", "Dibujo técnico de onda uno", "width: 100%; height: auto; aspect-ratio: 1 / 1; object-fit: cover; border-radius: 12px"),
    exploded=img("carbon-exploded", "Despiece de una copa de onda uno", "width: 100%; height: auto; aspect-ratio: 4 / 3; object-fit: cover; border-radius: 12px"),
    parts=parts_html,
    c_carbon=img("carbon-side", "onda uno en carbón, de perfil", "width: 100%; height: auto; aspect-ratio: 4 / 3; object-fit: cover; border-radius: 12px"),
    c_hueso=img("hueso-hero", "onda uno en hueso", "width: 100%; height: auto; aspect-ratio: 4 / 3; object-fit: cover; border-radius: 12px"),
    specs=spec_html, wm_foot=wm(280, B)) + TAIL % (1440, 3900)

open(ROOT + "Web.dc.html", "w").write(page)

# ---------- social posts 1080 x 1350 ----------
posts = {}
posts["Post1"] = '''<div style="width: 1080px; height: 1350px; background: #EEEBE4; position: relative; overflow: hidden; font-family: 'Urbanist', sans-serif; color: #1C1B19">
  %s
  <div style="position: absolute; left: 72px; right: 72px; top: 72px; display: flex; justify-content: space-between; align-items: center">%s<span style="%s; color: #6B665E">onda uno</span></div>
  <p style="position: absolute; left: 72px; bottom: 72px; margin: 0; font-size: 96px; font-weight: 300; line-height: 0.98; letter-spacing: -0.03em">sonido que<br>se expande.</p>
</div>''' % (img("carbon-hero-sq", "onda uno", "position: absolute; left: 0; top: 150px; width: 1080px; height: 810px; object-fit: cover"),
             wm(150), mono)
posts["Post2"] = '''<div style="width: 1080px; height: 1350px; background: #1C1B19; display: flex; flex-direction: column; justify-content: space-between; padding: 72px; box-sizing: border-box; font-family: 'Urbanist', sans-serif; color: #EEEBE4">
  <span style="%s; color: #9A948A">sonido</span>
  <div style="display: flex; justify-content: center">%s</div>
  <div style="display: flex; justify-content: space-between; align-items: flex-end">
    <p style="margin: 0; font-size: 80px; font-weight: 300; line-height: 1">más<br>fuerte.</p>%s
  </div>
</div>''' % (mono, iso(720, B, R), wm(150, B))
posts["Post3"] = '''<div style="width: 1080px; height: 1350px; background: #E2DED6; position: relative; overflow: hidden; font-family: 'Urbanist', sans-serif; color: #1C1B19">
  %s
  <p style="position: absolute; left: 72px; top: 72px; margin: 0; font-size: 80px; font-weight: 300; line-height: 1">cinco piezas.<br>ni una de más.</p>
  <div style="position: absolute; left: 72px; right: 72px; bottom: 72px; display: flex; justify-content: space-between; align-items: center">%s<span style="%s; color: #4A4743">por dentro de onda uno</span></div>
</div>''' % (img("carbon-exploded-sq", "Despiece de onda uno", "position: absolute; left: 0; top: 260px; width: 1080px; height: 860px; object-fit: cover"),
             wm(150), mono)
for name, body in posts.items():
    open(ROOT + name + ".dc.html", "w").write(HEAD % ("onda · " + name.lower(), FONTS) + body + "\n" + TAIL % (1080, 1350))

afiche = '''<div style="width: 1080px; height: 1620px; background: #1C1B19; position: relative; overflow: hidden; font-family: 'Urbanist', sans-serif; color: #EEEBE4">
  %s
  <div style="position: absolute; left: 80px; right: 80px; top: 80px; display: flex; justify-content: space-between; align-items: flex-start">%s<span style="%s; color: #9A948A; text-align: right">onda uno<br>auriculares inalámbricos</span></div>
  <p style="position: absolute; left: 80px; bottom: 150px; margin: 0; font-size: 120px; font-weight: 300; line-height: 0.95; letter-spacing: -0.03em">sonido que<br>se expande.</p>
  <div style="position: absolute; left: 80px; right: 80px; bottom: 80px; display: flex; justify-content: space-between; align-items: center"><span style="%s; color: #9A948A">disponible en 2027</span>%s</div>
</div>''' % (img("hueso-hero", "onda uno en hueso", "position: absolute; left: -60px; top: 190px; width: 1200px; height: 900px; object-fit: cover"),
             wm(190, B), mono, mono, iso(110, B, R))
open(ROOT + "Afiche.dc.html", "w").write(HEAD % ("onda · afiche", FONTS) + afiche + "\n" + TAIL % (1080, 1620))
print("ok", sorted(A))
