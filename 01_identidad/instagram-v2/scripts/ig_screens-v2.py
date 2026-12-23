# Pantallas de Instagram (modo oscuro, íconos genéricos) para los mockups. 390x805 css a 3x.
import asyncio
from playwright.async_api import async_playwright
P='file:///home/claude/ig/'
new=[P+'out2x/post-15-linea.png',P+'out2x/post-14-ola-datos.png',P+'out2x/post-13-ola.png',P+'out2x/post-12-pro-luz.png',P+'out2x/post-11-pro-datos.png',P+'out2x/post-10-pro.png']
old=[P+f'feedold/onda-post-0{i}.jpg' for i in range(9,0,-1)]
I=lambda d,extra='':f'<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="#F5F5F5" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" {extra}>{d}</svg>'
ic={
'plus':I('<rect x="3" y="3" width="18" height="18" rx="5"/><path d="M12 8v8M8 12h8"/>'),
'menu':I('<path d="M4 7h16M4 12h16M4 17h16"/>'),
'back':I('<path d="M15 5l-7 7 7 7"/>'),
'home':I('<path d="M4 10.5L12 4l8 6.5V20h-5v-6h-6v6H4z"/>'),
'search':I('<circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/>'),
'play':I('<rect x="3" y="3" width="18" height="18" rx="5"/><path d="M10 8.5v7l6-3.5z"/>'),
'grid':I('<rect x="3.5" y="3.5" width="17" height="17" rx="1"/><path d="M9.2 3.5v17M14.8 3.5v17M3.5 9.2h17M3.5 14.8h17"/>'),
'tag':I('<rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="10" r="3"/><path d="M7 18c1-2.5 3-3.5 5-3.5s4 1 5 3.5"/>'),
'heart':I('<path d="M12 20s-7.5-4.6-7.5-10A4.3 4.3 0 0 1 12 7.6 4.3 4.3 0 0 1 19.5 10c0 5.4-7.5 10-7.5 10z"/>'),
'comment':I('<path d="M20.5 11.5a8.5 8.5 0 1 1-3.2-6.6A8.4 8.4 0 0 1 20.5 11.5z"/><path d="M20.5 20.5l-1.8-4.4"/>'),
'send':I('<path d="M21 3L10 14M21 3l-7 18-4-7-7-4z"/>'),
'save':I('<path d="M6 3.5h12v17l-6-4.5-6 4.5z"/>'),
'dots':'<svg viewBox="0 0 24 24" width="22" height="22" fill="#F5F5F5"><circle cx="5" cy="12" r="1.6"/><circle cx="12" cy="12" r="1.6"/><circle cx="19" cy="12" r="1.6"/></svg>',
'chev':'<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="#F5F5F5" stroke-width="2.2" stroke-linecap="round"><path d="M7 10l5 5 5-5"/></svg>',
'link':'<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="#E0F1FF" stroke-width="2" stroke-linecap="round"><path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1"/><path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/></svg>',
'addp':'<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="#F5F5F5" stroke-width="2" stroke-linecap="round"><circle cx="10" cy="8" r="3.5"/><path d="M3.5 19c.8-3.4 3.4-5 6.5-5s5.7 1.6 6.5 5M19 8v6M16 11h6"/></svg>',
}
AV=lambda s:f'<div style="width:{s}px;height:{s}px;border-radius:50%;background:#1C1B19;display:grid;place-items:center;border:1px solid #2a2a2a"><svg viewBox="-50 -50 192 100" style="width:{s*.58}px" fill="none" stroke-width="9"><path d="M-46 0 A46 46 0 0 1 46 0" stroke="#EEEBE4"/><path d="M46 0 A46 46 0 0 0 138 0" stroke="#B3322A"/></svg></div>'
CSS='''*{box-sizing:border-box}body{margin:0;background:#000;color:#F5F5F5;font-family:Inter,system-ui,sans-serif;-webkit-font-smoothing:antialiased}
.scr{width:390px;height:805px;overflow:hidden;position:relative;background:#000}
.top{height:46px;display:flex;align-items:center;justify-content:space-between;padding:0 14px}
.nav{position:absolute;left:0;right:0;bottom:0;height:52px;background:#000;border-top:1px solid #1f1f1f;display:flex;justify-content:space-around;align-items:center;padding-bottom:4px}
b{font-weight:600}.g{color:#A8A8A8}
'''
def nav(av=True): return f'<div class="nav">{ic["home"]}{ic["search"]}{ic["plus"]}{ic["play"]}<div style="width:26px;height:26px;border-radius:50%;overflow:hidden;border:{"2px solid #F5F5F5" if av else "0"}">{AV(22 if av else 26)}</div></div>'
def tile(src,i): return f'<div style="aspect-ratio:3/4;background:url({src}) center/cover"></div>'
def profile(scroll=0):
    hl=[('uno',P+'feedold/onda-post-01.jpg'),('pro',P+'img/pro_led.jpg'),('ola',P+'img/ola_late.jpg'),('la línea',P+'img/linea.jpg'),('web',None)]
    hls=''.join(f'<div style="display:flex;flex-direction:column;align-items:center;gap:6px;width:62px"><div style="width:62px;height:62px;border-radius:50%;border:1.5px solid #3a3a3a;padding:3px"><div style="width:100%;height:100%;border-radius:50%;background:{("url("+s+") center/cover") if s else "#1C1B19"};display:grid;place-items:center">{"" if s else AV(52)}</div></div><span style="font-size:12px">{n}</span></div>' for n,s in hl)
    grid=''.join(tile(s,i) for i,s in enumerate(new+old))
    return f'''<div class="scr"><div style="transform:translateY(-{scroll}px)">
<div class="top"><div style="display:flex;align-items:center;gap:4px"><b style="font-size:22px;letter-spacing:-.01em">onda.audio</b>{ic["chev"]}</div><div style="display:flex;gap:22px">{ic["plus"]}{ic["menu"]}</div></div>
<div style="display:flex;align-items:center;gap:22px;padding:8px 16px 0">{AV(80)}
<div style="flex:1"><div style="font-size:15px;font-weight:600;margin-bottom:8px">onda</div><div style="display:grid;grid-template-columns:1.15fr 1fr 0.85fr;gap:8px;font-size:13px;line-height:1.3"><div><b style="font-size:15px">15</b><div>publicaciones</div></div><div><b style="font-size:15px">12,4 mil</b><div>seguidores</div></div><div><b style="font-size:15px">48</b><div>seguidos</div></div></div></div></div>
<div style="padding:12px 16px 0;font-size:14px;line-height:1.38"><div class="g">Electrónica</div><div>sonido que se expande.</div><div>auriculares, headsets y parlantes · Buenos Aires</div><div style="display:flex;align-items:center;gap:5px;color:#E0F1FF;font-weight:600;margin-top:1px">{ic["link"]}moviojuanmanuel.github.io/onda</div></div>
<div style="display:flex;gap:6px;padding:14px 16px 0"><div style="flex:1;height:32px;border-radius:8px;background:#0095F6;display:grid;place-items:center;font-weight:600;font-size:14px">Seguir</div><div style="flex:1;height:32px;border-radius:8px;background:#262626;display:grid;place-items:center;font-weight:600;font-size:14px">Mensaje</div><div style="width:34px;height:32px;border-radius:8px;background:#262626;display:grid;place-items:center">{ic["addp"]}</div></div>
<div style="display:flex;justify-content:space-between;padding:18px 16px 0">{hls}</div>
<div style="display:flex;margin-top:16px;border-bottom:1px solid #1f1f1f"><div style="flex:1;display:grid;place-items:center;height:44px;border-bottom:1.5px solid #F5F5F5">{ic["grid"]}</div><div style="flex:1;display:grid;place-items:center;opacity:.55">{ic["play"]}</div><div style="flex:1;display:grid;place-items:center;opacity:.55">{ic["tag"]}</div></div>
<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:1.5px;margin-top:1.5px">{grid}</div>
</div>{nav()}</div>'''
def post(img,likes,coms,shares,caption,when,nextimg):
    return f'''<div class="scr">
<div class="top" style="justify-content:flex-start;gap:14px">{ic["back"]}<div style="line-height:1.15"><div class="g" style="font-size:12px;font-weight:600;letter-spacing:.02em">ONDA.AUDIO</div><b style="font-size:16px">Publicaciones</b></div></div>
<div style="display:flex;align-items:center;gap:10px;padding:8px 12px">{AV(32)}<div style="flex:1;line-height:1.2"><b style="font-size:14px">onda.audio</b><div style="font-size:12px">Buenos Aires</div></div>{ic["dots"]}</div>
<div style="width:390px;height:487.5px;background:url({img}) center/cover"></div>
<div style="display:flex;align-items:center;gap:16px;padding:10px 12px 6px;font-size:14px;font-weight:600"><span style="display:flex;align-items:center;gap:6px">{ic["heart"]}{likes}</span><span style="display:flex;align-items:center;gap:6px">{ic["comment"]}{coms}</span><span style="display:flex;align-items:center;gap:6px">{ic["send"]}{shares}</span><span style="margin-left:auto">{ic["save"]}</span></div>
<div style="padding:0 12px;font-size:14px;line-height:1.38"><b>onda.audio</b> {caption} <span class="g">más</span></div>
<div class="g" style="padding:6px 12px 0;font-size:14px">Ver los {coms} comentarios</div>
<div class="g" style="padding:5px 12px 0;font-size:12px">{when}</div>
<div style="display:flex;align-items:center;gap:10px;padding:14px 12px 8px">{AV(32)}<div style="flex:1"><b style="font-size:14px">onda.audio</b></div>{ic["dots"]}</div>
<div style="width:390px;height:487.5px;background:url({nextimg}) center/cover"></div>
{nav()}</div>'''
screens={
 'ig_perfil':profile(0),
 'ig_grilla':profile(318),
 'ig_post_pro':post(new[5],'2.381','64','112','el mundo, en pausa. onda pro: cuero, acero y un logo de luz en cada copa. Ya está en la web.','Hace 7 horas',old[0]),
 'ig_post_pro_datos':post(new[4],'1.204','29','47','50 mm de neodimio y sonido espacial 7.1. Hasta 60 horas de batería y menos de 20 ms de latencia por 2,4 GHz.','Hace 3 horas',new[5]),
 'ig_post_pro_luz':post(new[3],'2.736','58','131','una luz que respira. El logo de cada copa se enciende con lo que escuchás: fijo, respirando o al ritmo.','Hace 4 horas',new[4]),
 'ig_post_ola_datos':post(new[1],'1.512','33','74','IP67. Aguanta 30 minutos sumergido a un metro, arena y polvo. 40 W y 24 horas de batería.','Hace 6 horas',new[2]),
 'ig_post_linea':post(new[0],'3.105','87','154','tres formas de escuchar. uno, pro y ola: la línea completa, en la web.','Hace 1 hora',new[1]),
 'ig_post_ola':post(new[2],'1.947','41','86','a pulso. onda ola: 40 W, malla tejida y 24 horas de batería. Para llevar a todos lados.','Hace 5 horas',new[3]),
}
async def m():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--allow-file-access-from-files'])
    pg=await b.new_page(viewport={'width':390,'height':805},device_scale_factor=3)
    for n,h in screens.items():
      open('/tmp/'+n+'.html','w').write(f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{h}</body></html>')
      await pg.goto('file:///tmp/'+n+'.html');await pg.wait_for_timeout(500)
      await pg.screenshot(path=f'/home/claude/ig/screens/{n}.png',clip={'x':0,'y':0,'width':390,'height':805})
    await b.close()
asyncio.run(m())
