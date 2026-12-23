# Renderiza artboards .dc.html localmente (para revisar y exportar). uso: render.py salida_dir escala archivo...
import re,asyncio,sys,os
CSS=open('/tmp/t1.py').read().split('CSS="""')[1].split('"""')[0]
out,scale,files=sys.argv[1],float(sys.argv[2]),sys.argv[3:]
from playwright.async_api import async_playwright
async def m():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--allow-file-access-from-files'])
    for f in files:
      h=open(f).read()
      w,hh=map(int,re.search(r'"\$preview":\{"width":(\d+),"height":(\d+)',h).groups())
      h=re.sub(r'BLOB:([\w.-]+)',lambda m_:'file:///home/claude/ig/img/'+m_.group(1),h)
      h=re.sub(r'/_blob/(\w+)',lambda m_:'file:///home/claude/ig/blobmap/'+m_.group(1),h)
      h=h.replace('<script src="./support.js"></script>','')
      h=re.sub(r'<link href="https://fonts[^>]*>','<style>'+CSS+'</style>',h)
      t='/tmp/ig_render.html'; open(t,'w').write(h)
      pg=await b.new_page(viewport={'width':w,'height':hh},device_scale_factor=scale)
      await pg.goto('file://'+t);await pg.wait_for_timeout(700)
      o=os.path.join(out,os.path.basename(f).replace('.dc.html','.png'))
      await pg.screenshot(path=o,clip={'x':0,'y':0,'width':w,'height':hh});await pg.close();print(o)
    await b.close()
asyncio.run(m())
