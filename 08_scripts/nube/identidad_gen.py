# onda — editorial de identidad (1920x1200). Genera Identidad.dc.html
MONO="font-family: 'IBM Plex Mono', Consolas, monospace"
def iso(w, crest='#EEEBE4', valley='#B3322A'):
    h=w*100/192
    return (f'<svg aria-hidden="true" viewBox="-50 -50 192 100" style="width: {w:.0f}px; height: {h:.0f}px; display: block" fill="none" stroke-width="8" stroke-linecap="butt">'
            f'<path d="M-46 0 A46 46 0 0 1 46 0" stroke="{crest}"></path><path d="M46 0 A46 46 0 0 0 138 0" stroke="{valley}"></path></svg>')
def wm(w, color='#EEEBE4'):
    h=w*182/451
    return (f'<svg role="img" aria-label="onda" viewBox="-2 -67 451 182" style="width: {w:.0f}px; height: {h:.0f}px; display: block; color: {color}" fill="none" stroke="currentColor" stroke-width="9" stroke-linecap="butt">'
            '<circle cx="50" cy="39" r="47.2"></circle><path d="M120 11 V111"></path><path d="M120 111 V61 A46 46 0 0 1 212 61 V111"></path>'
            '<circle cx="282" cy="39" r="47.2"></circle><path d="M328 -63 V89"></path><circle cx="398" cy="61" r="47.2"></circle><path d="M444 11 V111"></path></svg>')
k=2.6  # lockup scale (svg units 92 / 26 / 150)
lock=(f'<div style="display: flex; align-items: center; gap: {26*k:.0f}px">{iso(92*k)}{wm(150*k)}</div>')
cols=[('hueso','#EEEBE4','238 235 228','principal'),('carbón','#1C1B19','28 27 25','principal'),('rojo señal','#B3322A','179 50 42','acento'),
      ('nácar','#D6D1C7','214 209 199','apoyo'),('sombra','#4A4743','74 71 67','apoyo'),('crema','#F4EDE4','244 237 228','fondos claros')]
sw=''
for n,hx,rgb,rol in cols:
    border='border: 1px solid #3A3835;' if hx=='#1C1B19' else ''
    sw+=(f'<div style="width: 140px; display: flex; flex-direction: column; gap: 14px">'
         f'<div style="width: 140px; height: 250px; background: {hx}; {border} box-sizing: border-box"></div>'
         f'<p style="margin: 0; font-size: 24px; font-weight: 400; color: #EEEBE4; white-space: nowrap">{n}</p>'
         f'<p style="margin: 0; {MONO}; font-size: 12px; letter-spacing: 0.1em; line-height: 1.8; color: #8E8981; white-space: nowrap">{hx}<br>{rgb}<br><span style="color: #6E6A64">{rol.upper()}</span></p></div>')
label=lambda t: f'<p style="margin: 0; {MONO}; font-size: 13px; letter-spacing: 0.32em; color: #B3322A; white-space: nowrap">{t}</p>'
html=f'''<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>onda — identidad de marca</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Urbanist:ital,wght@0,100..900;1,200&amp;family=IBM+Plex+Mono:wght@400&amp;display=swap" rel="stylesheet">
<style>
body{{margin:0}}
</style>
</helmet>
<div style="position: relative; width: 1920px; height: 1200px; overflow: hidden; background: #1C1B19; font-family: 'Urbanist', system-ui, sans-serif; color: #EEEBE4">

<p style="position: absolute; left: 92px; top: 150px; margin: 0; font-size: 92px; font-weight: 850; line-height: 0.9; letter-spacing: -0.04em; color: #B3322A; white-space: nowrap">sonido que se</p>
<h2 style="position: absolute; left: 66px; top: 192px; margin: 0; font-size: 300px; font-weight: 200; line-height: 1; letter-spacing: -0.065em; color: #EEEBE4; white-space: nowrap; width: max-content">ve.</h2>

<div style="position: absolute; left: 1000px; top: 170px; width: 828px; display: flex; flex-direction: column; gap: 40px">
{label("00 — LOGO")}
{lock}
<p style="margin: 0; font-size: 22px; font-weight: 400; line-height: 1.6; color: #C9C3B8; max-width: 760px">Un isotipo de dos semicírculos, la cresta en hueso y el valle en rojo señal, y un wordmark de una sola línea cuyas letras suben y bajan como la misma onda.</p>
<p style="margin: 0; {MONO}; font-size: 12px; letter-spacing: 0.18em; line-height: 1.9; color: #8E8981; white-space: nowrap">ISOTIPO · RADIO 46 · TRAZO 8<br>WORDMARK · MONOLÍNEA · LETRAS ±11 SOBRE LA BASE</p>
</div>

<div aria-hidden="true" style="position: absolute; left: 92px; right: 92px; top: 598px; height: 1px; background: #3A3835"></div>

<div style="position: absolute; left: 92px; top: 650px; display: flex; flex-direction: column; gap: 34px">
{label("01 — COLOR")}
<div style="display: flex; gap: 18px">{sw}</div>
</div>

<div style="position: absolute; left: 1130px; top: 650px; width: 698px; display: flex; flex-direction: column; gap: 34px">
{label("02 — TIPOGRAFÍA")}
<div style="display: flex; align-items: flex-end; gap: 40px">
<p style="margin: 0; font-size: 190px; font-weight: 200; line-height: 0.78; letter-spacing: -0.04em; color: #EEEBE4">Aa</p>
<div style="display: flex; flex-direction: column; gap: 10px; padding-bottom: 6px">
<p style="margin: 0; font-size: 40px; font-weight: 850; letter-spacing: -0.02em; color: #EEEBE4; line-height: 1">Urbanist</p>
<p style="margin: 0; {MONO}; font-size: 12px; letter-spacing: 0.18em; line-height: 1.8; color: #8E8981; white-space: nowrap">LIGHT 200–250 · TÍTULOS Y PALABRAS SUELTAS<br>BOLD 850 · NOMBRES Y ACENTOS EN ROJO</p>
</div>
</div>
<p style="margin: 0; font-size: 40px; line-height: 1; white-space: nowrap"><span style="font-weight: 850; color: #B3322A">onda pro</span> <span style="font-weight: 250; color: #C9C3B8">sonido que se expande.</span></p>
<div aria-hidden="true" style="height: 1px; background: #3A3835"></div>
<div style="display: flex; align-items: flex-end; gap: 40px">
<p style="margin: 0; {MONO}; font-size: 92px; line-height: 0.8; color: #EEEBE4">Aa</p>
<div style="display: flex; flex-direction: column; gap: 10px">
<p style="margin: 0; {MONO}; font-size: 26px; color: #EEEBE4; line-height: 1">IBM Plex Mono</p>
<p style="margin: 0; {MONO}; font-size: 12px; letter-spacing: 0.18em; line-height: 1.8; color: #8E8981; white-space: nowrap">REGULAR 400 · DATOS, ETIQUETAS Y FICHAS<br>MAYÚSCULAS CON ESPACIADO ABIERTO</p>
</div>
</div>
</div>

<p style="position: absolute; right: 44px; top: 640px; margin: 0; transform: rotate(90deg); transform-origin: right top; {MONO}; font-size: 14px; letter-spacing: 0.32em; color: #6E6A64; white-space: nowrap">IDENTIDAD — ONDA — 2027</p>

</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":1920,"height":1200}}}}'>
class Component extends DCLogic {{
renderVals() {{
return {{}};
}}
}}
</script>
</body>
</html>
'''
import os; os.makedirs('canvas/project',exist_ok=True)
open('canvas/project/Editorial-identidad.dc.html','w').write(html)
