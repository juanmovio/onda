import asyncio,sys
from playwright.async_api import async_playwright
CSS=open('/tmp/t1.py').read().split('CSS="""')[1].split('"""')[0]
async def shot(b,mode,hash_,scroll,out,wait=2600):
    if mode=='d': ctx=await b.new_context(viewport={'width':1440,'height':900},device_scale_factor=2)
    else: ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=3,is_mobile=True,has_touch=True)
    pg=await ctx.new_page()
    await pg.route('https://fonts.googleapis.com/**',lambda r: r.fulfill(status=200,content_type='text/css',body=CSS))
    await pg.add_init_script("document.addEventListener('DOMContentLoaded',()=>{const s=document.createElement('style');s.textContent='#cur,#ring,.grain{display:none!important}';document.head.appendChild(s)})")
    await pg.goto('http://localhost:8765/'+hash_);await pg.wait_for_timeout(wait)
    if scroll:
        await pg.evaluate(scroll);await pg.wait_for_timeout(1800)
    await pg.screenshot(path=out,type='png')
    await ctx.close()
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
    await shot(b,'d','',None,'/tmp/ed/d_home.png',4200)
    await shot(b,'d','#pro',None,'/tmp/ed/d_pro.png')
    await shot(b,'d','#tienda',None,'/tmp/ed/d_tienda.png')
    await shot(b,'m','',None,'/tmp/ed/m_home.png',4200)
    await shot(b,'m','#pro',None,'/tmp/ed/m_pro.png')
    await shot(b,'m','#uno',None,'/tmp/ed/m_uno.png')
    await shot(b,'m','#ola',None,'/tmp/ed/m_ola.png')
    await b.close()
asyncio.run(main())
