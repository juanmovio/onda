# Genera los 6 posts como artboards .dc.html (1080x1350). Las imágenes van como BLOB:<archivo>.
import json,sys
WM='<svg role="img" aria-label="onda" viewBox="-2 -67 451 182" style="width: {w}px; height: {h}px; color: {c}" fill="none" stroke="currentColor" stroke-width="9" stroke-linecap="butt"><circle cx="50" cy="39" r="47.2"></circle><path d="M120 11 V111"></path><path d="M120 111 V61 A46 46 0 0 1 212 61 V111"></path><circle cx="282" cy="39" r="47.2"></circle><path d="M328 -63 V89"></path><circle cx="398" cy="61" r="47.2"></circle><path d="M444 11 V111"></path></svg>'
def iso(style,c1,c2,sw=8): return f'<svg aria-hidden="true" viewBox="-50 -50 192 100" style="{style}" fill="none" stroke-width="{sw}" stroke-linecap="butt"><path d="M-46 0 A46 46 0 0 1 46 0" stroke="{c1}"></path><path d="M46 0 A46 46 0 0 0 138 0" stroke="{c2}"></path></svg>'
MONO="font-family: 'IBM Plex Mono', Consolas, monospace"
def head(fg,label,lc):
    return (f'<div style="position: absolute; left: 72px; top: 66px">{WM.format(w=124,h=50,c=fg)}</div>\n'
            f'<p style="position: absolute; right: 72px; top: 84px; margin: 0; {MONO}; font-size: 18px; letter-spacing: 0.3em; color: {lc}; white-space: nowrap">{label}</p>\n')
def page(title,bg,fg,inner):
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
a{{color:#B3322A}}a:hover{{color:#D9473D}}
</style>
</helmet>
<div style="position: relative; width: 1080px; height: 1350px; overflow: hidden; background: {bg}; font-family: 'Urbanist', system-ui, sans-serif; color: {fg}">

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
H1="position: absolute; left: 72px; bottom: 92px; margin: 0; font-size: 92px; font-weight: 300; line-height: 1.02; letter-spacing: -0.015em"
SCRIM='<div aria-hidden="true" style="position: absolute; left: 0; right: 0; bottom: 0; height: 520px; background: linear-gradient(180deg, rgba(19,18,16,0) 0%, rgba(19,18,16,0.72) 62%, rgba(19,18,16,0.9) 100%)"></div>\n'
def specs(items,lc,vc,accent_first=False,top=1150):
    cols=''.join(f'<div style="display: flex; flex-direction: column; gap: 10px"><span style="font-size: 19px; letter-spacing: 0.2em; color: {lc}">{a}</span><span style="font-size: 30px; letter-spacing: 0.06em; color: {vc}">{b}</span></div>' for a,b in items)
    return f'<div style="position: absolute; left: 72px; right: 72px; top: {top}px; display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 24px; {MONO}">{cols}</div>\n'

posts={}
# 1 pro
posts['post-10-pro.dc.html']=page('onda pro — post 10','#131210','#EEEBE4',
 '<img src="BLOB:pro_penumbra.jpg" alt="Headset onda pro en penumbra con el logo de luz encendido" style="position: absolute; inset: 0; width: 1080px; height: 1350px; object-fit: cover">\n'+SCRIM+head('#EEEBE4','ONDA PRO','#B5AFA7')+
 f'<h1 style="{H1}; color: #EEEBE4">el mundo,<br>en pausa.</h1>\n')
# 2 datos pro
posts['post-11-pro-datos.dc.html']=page('onda pro — post 11 datos','#EEEBE4','#1C1B19',
 head('#1C1B19','DATOS — PRO','#8E8981')+
 '<h1 style="position: absolute; left: 56px; top: 250px; margin: 0; font-size: 440px; font-weight: 200; line-height: 1; letter-spacing: -0.06em; color: #1C1B19; white-space: nowrap">50<span style="font-size: 150px; letter-spacing: -0.02em; color: #B3322A">mm</span></h1>\n'
 '<p style="position: absolute; left: 76px; top: 760px; width: 760px; margin: 0; font-size: 46px; font-weight: 300; line-height: 1.2; color: #2B2926">drivers de neodimio,<br>con sonido espacial 7.1.</p>\n'
 '<div aria-hidden="true" style="position: absolute; left: 76px; top: 1096px; width: 928px; height: 1px; background: #CFC8BD"></div>\n'+
 specs([('BATERÍA','60 H'),('LATENCIA','&lt;20 MS'),('PESO','318 G')],'#8E8981','#1C1B19'))
# 3 led
posts['post-12-pro-luz.dc.html']=page('onda pro — post 12 luz','#131210','#EEEBE4',
 '<img src="BLOB:pro_led.jpg" alt="Detalle del logo de luz en la copa del onda pro" style="position: absolute; inset: 0; width: 1080px; height: 1350px; object-fit: cover">\n'+SCRIM+'<div aria-hidden="true" style="position: absolute; left: 0; right: 0; top: 0; height: 300px; background: linear-gradient(180deg, rgba(19,18,16,0.88) 0%, rgba(19,18,16,0.5) 45%, rgba(19,18,16,0) 100%)"></div>\n'+head('#EEEBE4','EL LOGO DE LUZ','#EEEBE4')+
 f'<h1 style="{H1}; color: #EEEBE4">una luz<br>que respira.</h1>\n')
# 4 ola
posts['post-13-ola.dc.html']=page('onda ola — post 13','#090708','#EEEBE4',
 '<img src="BLOB:ola_late.jpg" alt="Parlante onda ola con el radiador iluminado en rojo" style="position: absolute; inset: 0; width: 1080px; height: 1350px; object-fit: cover">\n'+SCRIM+head('#EEEBE4','ONDA OLA','#B5AFA7')+
 f'<h1 style="{H1}; color: #EEEBE4">a pulso.</h1>\n')
# 5 datos ola (rojo)
posts['post-14-ola-datos.dc.html']=page('onda ola — post 14 datos','#B3322A','#EEEBE4',
 iso('position: absolute; left: -120px; top: 330px; width: 1500px; height: 781px','#A02C25','#A02C25',5)+'\n'+
 head('#EEEBE4','DATOS — OLA','#F0C9C4')+
 '<h1 style="position: absolute; left: 56px; top: 250px; margin: 0; font-size: 360px; font-weight: 200; line-height: 1; letter-spacing: -0.05em; color: #EEEBE4; white-space: nowrap">IP67</h1>\n'
 '<p style="position: absolute; left: 76px; top: 690px; width: 800px; margin: 0; font-size: 76px; font-weight: 300; line-height: 1.04; color: #EEEBE4">agua, arena,<br>lo que venga.</p>\n'
 '<div aria-hidden="true" style="position: absolute; left: 76px; top: 1096px; width: 928px; height: 1px; background: #CE6A62"></div>\n'+
 specs([('POTENCIA','40 W'),('BATERÍA','24 H'),('SUMERGIBLE','30 MIN A 1 M')],'#F0C9C4','#EEEBE4'))
# 6 linea
posts['post-15-linea.dc.html']=page('onda — post 15 la línea','#131210','#EEEBE4',
 '<img src="BLOB:linea.jpg" alt="La línea onda: parlante ola, headset pro y auriculares uno" style="position: absolute; left: 20px; top: 330px; width: 1040px; height: 585px; object-fit: cover; -webkit-mask-image: linear-gradient(180deg, transparent 0%, #000 12%, #000 74%, transparent 100%); mask-image: linear-gradient(180deg, transparent 0%, #000 12%, #000 74%, transparent 100%)">\n'+head('#EEEBE4','LA LÍNEA','#B5AFA7')+
 '<p style="position: absolute; left: 100px; top: 930px; width: 200px; margin: 0; text-align: center; font-family: \'IBM Plex Mono\', Consolas, monospace; font-size: 18px; letter-spacing: 0.3em; color: #8E8981">OLA</p>\n<p style="position: absolute; left: 519px; top: 930px; width: 200px; margin: 0; text-align: center; font-family: \'IBM Plex Mono\', Consolas, monospace; font-size: 18px; letter-spacing: 0.3em; color: #8E8981">PRO</p>\n<p style="position: absolute; left: 800px; top: 930px; width: 200px; margin: 0; text-align: center; font-family: \'IBM Plex Mono\', Consolas, monospace; font-size: 18px; letter-spacing: 0.3em; color: #8E8981">UNO</p>\n'
 f'<h1 style="{H1}; color: #EEEBE4">tres formas<br>de escuchar.</h1>\n')
blobs=json.load(open(sys.argv[1])) if len(sys.argv)>1 else None
for n,h in posts.items():
    if blobs:
        for k,v in blobs.items(): h=h.replace('BLOB:'+k,v)
    open('/home/claude/ig/canvas/project/'+n,'w').write(h)
print(list(posts))
