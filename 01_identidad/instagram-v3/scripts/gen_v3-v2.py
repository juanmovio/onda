# Feed cinematográfico de onda (instagram-v3): 12 posts 1080x1350. Imágenes como BLOB:<archivo>.
WM='<svg role="img" aria-label="onda" viewBox="-2 -67 451 182" style="width: 104px; height: 42px; color: #EEEBE4" fill="none" stroke="currentColor" stroke-width="9" stroke-linecap="butt"><circle cx="50" cy="39" r="47.2"></circle><path d="M120 11 V111"></path><path d="M120 111 V61 A46 46 0 0 1 212 61 V111"></path><circle cx="282" cy="39" r="47.2"></circle><path d="M328 -63 V89"></path><circle cx="398" cy="61" r="47.2"></circle><path d="M444 11 V111"></path></svg>'
MONO="font-family: 'IBM Plex Mono', Consolas, monospace"
def head(slate,col='#B5AFA7',left=False):
    return (f'<div style="position: absolute; left: 64px; top: 60px">{WM}</div>\n'
            f'<p style="position: absolute; {"left: 66px; top: 124px" if left else "right: 64px; top: 72px"}; margin: 0; {MONO}; font-size: 17px; letter-spacing: 0.28em; color: {col}; white-space: nowrap">{slate}</p>\n')
def full(img,alt): return f'<img src="BLOB:{img}" alt="{alt}" style="position: absolute; inset: 0; width: 1080px; height: 1350px; object-fit: cover">\n'
def strip(img,alt): return f'<img src="BLOB:{img}" alt="{alt}" style="position: absolute; left: 0; top: 448px; width: 1080px; height: 454px; object-fit: cover">\n'
def sub(text,bottom=150,size=42): return f'<p style="position: absolute; left: 90px; right: 90px; bottom: {bottom}px; margin: 0; text-align: center; font-size: {size}px; font-weight: 400; line-height: 1.3; color: #EEEBE4; text-shadow: 0 2px 18px rgba(0,0,0,0.85)">{text}</p>\n'
SCRIM='<div aria-hidden="true" style="position: absolute; left: 0; right: 0; bottom: 0; height: 620px; background: linear-gradient(180deg, rgba(11,10,9,0) 0%, rgba(11,10,9,0.78) 55%, rgba(11,10,9,0.92) 100%)"></div>\n'
TOPS='<div aria-hidden="true" style="position: absolute; left: 0; right: 0; top: 0; height: 260px; background: linear-gradient(180deg, rgba(11,10,9,0.85) 0%, rgba(11,10,9,0) 100%)"></div>\n'
def big(text,bottom=84,size=104,center=False,col='#EEEBE4'):
    pos=f'left: 0; right: 0; top: 50%; transform: translateY(-50%); text-align: center' if center else f'left: 60px; right: 60px; bottom: {bottom}px'
    return f'<p style="position: absolute; {pos}; margin: 0; font-size: {size}px; font-weight: 300; line-height: 0.98; letter-spacing: -0.03em; color: {col}; text-shadow: 0 4px 30px rgba(0,0,0,0.6)">{text}</p>\n'
def tc(text,bottom=64,col='#6E6A64'): return f'<p style="position: absolute; left: 0; right: 0; bottom: {bottom}px; margin: 0; text-align: center; {MONO}; font-size: 16px; letter-spacing: 0.3em; color: {col}">{text}</p>\n'
def giant(text,style): return f'<p style="position: absolute; margin: 0; line-height: 0.8; white-space: nowrap; {style}">{text}</p>\n'
def monorow(text,style,col='#B5AFA7'): return f'<p style="position: absolute; margin: 0; {MONO}; font-size: 17px; letter-spacing: 0.24em; color: {col}; white-space: nowrap; {style}">{text}</p>\n'
def page(title,inner,bg='#0B0A09'):
    return f'''<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Urbanist:wght@200;300;400;850&amp;family=IBM+Plex+Mono:wght@400&amp;display=swap" rel="stylesheet">
<style>
body{{margin:0}}
</style>
</helmet>
<div style="position: relative; width: 1080px; height: 1350px; overflow: hidden; background: {bg}; font-family: 'Urbanist', system-ui, sans-serif; color: #EEEBE4">

{inner}
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":1080,"height":1350}}}}'>
class Component extends DCLogic {{
renderVals() {{
return {{}};
}}
}}
</script>
</body>
</html>
'''
P={}
P['v3-01-uno']=page('onda — feed cine 01 · uno', full('p01_uno_auricular.jpg','Auricular onda uno recortado por una línea de luz')+head('ONDA UNO — ESC. 01')+
  giant('escuchá.','left: -10px; bottom: -12px; font-size: 238px; font-weight: 300; letter-spacing: -0.04em; color: #EEEBE4'))
P['v3-02-uno']=page('onda — feed cine 02 · uno', full('p02_uno_macro.jpg','Primerísimo plano desenfocado de onda uno con un brillo rojo')+SCRIM+TOPS+head('ONDA UNO — ESC. 02')+
  big('cerrá los ojos.<br>subí el volumen.'))
P['v3-03-uno']=page('onda — feed cine 03 · uno', full('p03_uno_flotando.jpg','Los auriculares onda uno flotando sobre su estuche')+head('ONDA UNO — ESC. 03')+
  monorow('40 H · CANCELACIÓN ACTIVA · 4,8 G','left: 68px; bottom: 400px')+
  giant('uno.','left: -34px; bottom: -26px; font-size: 520px; font-weight: 200; letter-spacing: -0.06em; color: #EEEBE4'))
P['v3-04-pro']=page('onda — feed cine 04 · pro', full('p04_pro_sombra.jpg','onda pro en la sombra, con un filo de luz roja')+SCRIM+head('ONDA PRO — ESC. 04')+
  big('¿qué se escucha<br>cuando no se<br>escucha nada?',size=96))
P['v3-05-pro']=page('onda — feed cine 05 · pro', full('p05_pro_luz.jpg','La copa del onda pro con el logo de luz encendido')+head('ONDA PRO — ESC. 05')+
  giant('pausa.','left: -14px; bottom: -16px; font-size: 300px; font-weight: 850; letter-spacing: -0.05em; color: #B3322A'))
P['v3-06-pro']=page('onda — feed cine 06 · dongle', '<img src="BLOB:p06_dongle.jpg" alt="El dongle USB-C del onda pro con la onda encendida" style="position: absolute; left: 300px; top: 0; width: 1080px; height: 1350px; object-fit: cover; -webkit-mask-image: linear-gradient(90deg, transparent 0%, #000 22%); mask-image: linear-gradient(90deg, transparent 0%, #000 22%)">\n'+head('DONGLE — ESC. 06',left=True)+
  giant('&lt;20<span style="font-size: 100px; letter-spacing: -0.02em; color: #B3322A">ms</span>','left: 44px; top: 190px; font-size: 280px; font-weight: 200; letter-spacing: -0.06em; color: #EEEBE4')+
  monorow('2,4 GHZ · SIN DEMORA','left: 68px; bottom: 72px'))
P['v3-07-ola']=page('onda — feed cine 07 · ola', full('p07_ola_silueta.jpg','La silueta del parlante onda ola apenas iluminada')+SCRIM+head('ONDA OLA — ESC. 07')+
  big('algo late<br>en la oscuridad.'))
P['v3-08-ola']=page('onda — feed cine 08 · ola', full('p08_ola_malla.jpg','La malla tejida del onda ola con la onda encendida en rojo')+head('ONDA OLA — ESC. 08')+
  giant('late.','right: -30px; bottom: -22px; font-size: 360px; font-weight: 850; letter-spacing: -0.05em; color: #EEEBE4'))
P['v3-09-ola']=page('onda — feed cine 09 · ola', full('p09_ola_luz.jpg','El parlante onda ola de costado con el logo encendido')+head('ONDA OLA — ESC. 09')+
  monorow('40 W · 24 H · IP67','left: 68px; bottom: 400px')+
  giant('ola.','left: -30px; bottom: -26px; font-size: 520px; font-weight: 200; letter-spacing: -0.06em; color: #EEEBE4'))
P['v3-10-eco']=page('onda — feed cine 10 · eco', full('p10_eco_luz.jpg','Negro casi total con una luz tenue en el centro')+head('PRÓXIMAMENTE — ESC. 10')+
  big('algo se está<br>gestando.',size=120,center=True)+tc('15 · 03 · 2027',col='#8E8981'))
P['v3-11-eco']=page('onda — feed cine 11 · eco', full('p11_eco_rojo.jpg','Fondo rojo')+
  giant('eco','left: 50%; top: 50%; transform: translate(-50%, -54%); font-size: 820px; font-weight: 200; letter-spacing: -0.06em; color: transparent; -webkit-text-stroke: 3px #EEEBE4')+
  head('ONDA ECO — ESC. 11','#F0C9C4')+big('el sonido,<br>en casa.',bottom=120,size=104)+tc('15 · 03 · 2027',col='#F0C9C4'),bg='#5A120E')
P['v3-12-linea']=page('onda — feed cine 12 · la línea', full('p12_linea.jpg','La línea onda: parlante ola, headset pro y auriculares uno en la oscuridad')+SCRIM+head('LA LÍNEA — ESC. 12')+
  big('tres formas<br>de escuchar.',size=112))
import json,sys
blobs=json.load(open(sys.argv[1])) if len(sys.argv)>1 else None
for n,h in P.items():
    if blobs:
        for k,v in blobs.items(): h=h.replace('BLOB:'+k,v)
    open(f'/home/claude/v3/canvas/project/{n}.dc.html','w').write(h)
print(len(P))
