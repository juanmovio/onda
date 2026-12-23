"""Instagram feed (9 posts, 1080x1350) + 2 stories (1080x1920) for onda uno v2."""
import sys
sys.path.insert(0, "/home/claude/onda")
from logo import *
from board import FONTS

ROOT = "/mnt/user-data/outputs/artifacts/e773f83f-5e3a-4084-b882-1ca36bd22b44/project/"
A = {"cerrado": "/_blob/78bce310a1315b4f2cbb705a7c035091", "despiece": "/_blob/374366887823adef941d2f050e289402",
     "hero": "/_blob/3496150cb7704857ed0eb4d0f5a89aa5", "hueso": "/_blob/2689ff21bc57a566aa8a586175e07221",
     "macro": "/_blob/1edf12693772472171864358819bf26b"}
ws, ww = wordmark()
cs, cw = cycle()
MONO = "font-family: 'IBM Plex Mono', monospace; letter-spacing: 0.14em; text-transform: uppercase"


def wm(width, ink=C):
    return svg_inline(render(ws, ink), WM_VB, width, "onda")


def iso(width, ink=C, accent=R):
    return svg_inline(render(cs, ink, accent, ("trough",)), (-4, -4, cw + 8, 108), width, "Isotipo onda")


def photo(key, pos="50% 50%"):
    return '<img src="%s" alt="onda uno" style="position: absolute; inset: 0; width: 100%%; height: 100%%; object-fit: cover; object-position: %s"><div style="position: absolute; inset: 0; background: linear-gradient(to top, rgba(238,235,228,0.94) 0, rgba(238,235,228,0.75) 18%%, rgba(238,235,228,0) 42%%), linear-gradient(to bottom, rgba(238,235,228,0.85) 0, rgba(238,235,228,0) 16%%)"></div>' % (A[key], pos)


def page(title, w, h, body):
    return '''<!doctype html>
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
</style>
</helmet>
<div style="position: relative; width: %dpx; height: %dpx; overflow: hidden; font-family: 'Urbanist', sans-serif">
%s
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{"$preview":{"width":%d,"height":%d}}'>
class Component extends DCLogic {
  renderVals() {
    return {};
  }
}
</script>
</body>
</html>
''' % (title, FONTS, w, h, body, w, h)


def corner(ink=C, label=None, labcol="#4A4743"):
    lab = '<span style="%s; font-size: 20px; color: %s">%s</span>' % (MONO, labcol, label) if label else ""
    return '<div style="position: absolute; left: 72px; right: 72px; top: 72px; display: flex; justify-content: space-between; align-items: center">%s%s</div>' % (wm(150, ink), lab)


def copy(txt, color="#1C1B19", size=88, bottom=80):
    return '<p style="position: absolute; left: 72px; right: 72px; bottom: %dpx; margin: 0; font-size: %dpx; font-weight: 300; line-height: 1.0; letter-spacing: -0.02em; color: %s">%s</p>' % (bottom, size, color, txt)


P = {}
P["Feed01"] = ("sonido que se expande", photo("cerrado", "38% 50%") + corner(C, "onda uno") + copy("sonido que<br>se expande."))
P["Feed02"] = ("graves", '<div style="position: absolute; inset: 0; background: #1C1B19"></div>'
               + '<div style="position: absolute; left: 0; right: 0; bottom: 0; display: flex; align-items: flex-end; gap: 4px"><div style="flex: 1; height: 632px; background: #B3322A"></div><div style="flex: 1; height: 558px; background: #B3322A"></div><div style="flex: 1; height: 528px; background: #B3322A"></div><div style="flex: 1; height: 458px; background: #B3322A"></div><div style="flex: 1; height: 406px; background: #B3322A"></div><div style="flex: 1; height: 395px; background: #B3322A"></div><div style="flex: 1; height: 404px; background: #B3322A"></div><div style="flex: 1; height: 362px; background: #B3322A"></div><div style="flex: 1; height: 331px; background: #B3322A"></div><div style="flex: 1; height: 258px; background: #B3322A"></div><div style="flex: 1; height: 263px; background: #B3322A"></div><div style="flex: 1; height: 220px; background: #B3322A"></div><div style="flex: 1; height: 193px; background: #B3322A"></div><div style="flex: 1; height: 170px; background: #B3322A"></div><div style="flex: 1; height: 165px; background: #B3322A"></div><div style="flex: 1; height: 214px; background: #B3322A"></div><div style="flex: 1; height: 194px; background: #B3322A"></div><div style="flex: 1; height: 181px; background: #B3322A"></div><div style="flex: 1; height: 171px; background: #B3322A"></div><div style="flex: 1; height: 110px; background: #B3322A"></div><div style="flex: 1; height: 113px; background: #B3322A"></div><div style="flex: 1; height: 134px; background: #B3322A"></div><div style="flex: 1; height: 137px; background: #B3322A"></div><div style="flex: 1; height: 142px; background: #B3322A"></div><div style="flex: 1; height: 140px; background: #B3322A"></div><div style="flex: 1; height: 109px; background: #B3322A"></div><div style="flex: 1; height: 109px; background: #B3322A"></div><div style="flex: 1; height: 110px; background: #B3322A"></div><div style="flex: 1; height: 109px; background: #B3322A"></div><div style="flex: 1; height: 109px; background: #B3322A"></div><div style="flex: 1; height: 109px; background: #B3322A"></div><div style="flex: 1; height: 109px; background: #B3322A"></div><div style="flex: 1; height: 120px; background: #B3322A"></div><div style="flex: 1; height: 112px; background: #B3322A"></div><div style="flex: 1; height: 109px; background: #B3322A"></div><div style="flex: 1; height: 109px; background: #B3322A"></div></div>'
               + '<p style="position: absolute; left: 0; right: 0; top: 330px; margin: 0; text-align: center; font-size: 300px; font-weight: 700; line-height: 1; letter-spacing: -0.03em; color: #EEEBE4">graves.</p>'
               + corner(B, "20 hz", "#9A948A"))
P["Feed03"] = ("un círculo y una línea", photo("macro", "64% 50%") + corner(C, "el auricular") + copy("un círculo<br>y una línea."))
P["Feed04"] = ("la palabra vibra", '<div style="position: absolute; inset: 0; background: #EEEBE4"></div>'
               '<div style="position: absolute; left: 0; right: 0; top: 470px; display: flex; justify-content: center">%s</div>' % wm(860)
               + '<p style="position: absolute; left: 0; right: 0; bottom: 96px; margin: 0; text-align: center; %s; font-size: 22px; color: #6B665E">o y d suben · n y a bajan</p>' % MONO
               + copy("la palabra vibra.", "#1C1B19", 60, 170).replace("left: 72px; right: 72px;", "left: 0; right: 0; text-align: center;"))
P["Feed05"] = ("se guardan solos", photo("hero", "52% 50%") + corner(C, "el estuche") + copy("se guardan<br>solos."))
P["Feed06"] = ("los datos", '<div style="position: absolute; inset: 0; background: #1C1B19"></div>'
               '<p style="position: absolute; left: 64px; top: 250px; margin: 0; font-size: 400px; font-weight: 200; line-height: 0.9; letter-spacing: -0.05em; color: #EEEBE4">40<span style="font-size: 160px; letter-spacing: 0">h</span></p>'
               '<p style="position: absolute; left: 72px; top: 650px; margin: 0; font-size: 44px; font-weight: 300; color: #9A948A">de música con el estuche.</p>'
               '<div style="position: absolute; left: 72px; right: 72px; bottom: 80px; display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 24px; %s; font-size: 20px; color: #D6D1C7; line-height: 1.7">'
               '<span>ANC<br><b style="font-weight: 400; color: #B3322A">adaptativo</b></span><span>bluetooth<br><b style="font-weight: 400; color: #EEEBE4">5.4</b></span><span>peso<br><b style="font-weight: 400; color: #EEEBE4">4,8 g</b></span></div>' % MONO
               + corner(B, "datos", "#9A948A"))
P["Feed07"] = ("cada pieza, en su lugar", photo("despiece", "50% 42%") + corner(C, "por dentro") + copy("cada pieza,<br>en su lugar."))
P["Feed08"] = ("carbón o hueso", photo("hueso", "52% 50%") + corner(C, "terminaciones") + copy("carbón<br>o hueso."))
P["Feed09"] = ("llega onda uno", '<div style="position: absolute; inset: 0; background: #B3322A"></div>'
               '<div style="position: absolute; left: 0; right: 0; top: 480px; display: flex; justify-content: center">%s</div>' % wm(780, B)
               + '<div style="position: absolute; left: 72px; right: 72px; top: 72px; display: flex; justify-content: space-between; align-items: center">%s<span style="%s; font-size: 20px; color: #EEEBE4">2027</span></div>' % (iso(120, B, C), MONO)
               + copy("llega onda uno.", "#EEEBE4", 72))

S = {}
S["Story01"] = ("llega onda uno · story", photo("cerrado", "36% 50%")
                + '<div style="position: absolute; left: 0; right: 0; top: 120px; display: flex; justify-content: center">%s</div>' % wm(330)
                + '<p style="position: absolute; left: 0; right: 0; bottom: 300px; margin: 0; text-align: center; font-size: 96px; font-weight: 300; line-height: 1; letter-spacing: -0.02em; color: #1C1B19">sonido que<br>se expande.</p>'
                + '<div style="position: absolute; left: 50%%; bottom: 140px; transform: translateX(-50%%); padding: 22px 44px; border-radius: 999px; background: #1C1B19; color: #EEEBE4; font-size: 34px">conocé onda uno</div>')
S["Story02"] = ("silencio · story", '<div style="position: absolute; inset: 0; background: #EEEBE4"></div>'
                + '<svg style="position: absolute; inset: 0" width="1080" height="1920" viewBox="0 0 1080 1920" aria-hidden="true"><circle cx="540" cy="960" r="160" fill="none" stroke="#1C1B19" stroke-opacity="0.50" stroke-width="2"/><circle cx="540" cy="960" r="270" fill="none" stroke="#1C1B19" stroke-opacity="0.45" stroke-width="2"/><circle cx="540" cy="960" r="380" fill="none" stroke="#1C1B19" stroke-opacity="0.40" stroke-width="2"/><circle cx="540" cy="960" r="490" fill="none" stroke="#1C1B19" stroke-opacity="0.35" stroke-width="2"/><circle cx="540" cy="960" r="600" fill="none" stroke="#1C1B19" stroke-opacity="0.30" stroke-width="2"/><circle cx="540" cy="960" r="710" fill="none" stroke="#1C1B19" stroke-opacity="0.25" stroke-width="2"/><circle cx="540" cy="960" r="820" fill="none" stroke="#1C1B19" stroke-opacity="0.20" stroke-width="2"/><circle cx="540" cy="960" r="930" fill="none" stroke="#1C1B19" stroke-opacity="0.15" stroke-width="2"/><circle cx="540" cy="800" r="9" fill="#B3322A"/></svg>'
                + '<div style="position: absolute; left: 0; right: 0; top: 140px; display: flex; justify-content: center">%s</div>' % wm(300)
                + '<p style="position: absolute; left: 0; right: 0; top: 900px; margin: 0; text-align: center; font-size: 150px; font-weight: 100; letter-spacing: 0.08em; color: #1C1B19">silencio.</p>'
                + '<p style="position: absolute; left: 0; right: 0; top: 1110px; margin: 0; text-align: center; %s; font-size: 24px; color: #4A4743">cancelación activa de ruido</p>' % MONO)

for name, (title, body) in P.items():
    open(ROOT + name + ".dc.html", "w").write(page("onda · " + title, 1080, 1350, body))
for name, (title, body) in S.items():
    open(ROOT + name + ".dc.html", "w").write(page("onda · " + title, 1080, 1920, body))
print("ok", len(P), len(S))
