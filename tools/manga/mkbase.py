"""the first picture of every panel: taken from the drawing engine itself, so nothing jumps when it takes over"""
import asyncio,sys,io; sys.path.insert(0,'/home/claude/manga'); from conf import SCENES
from playwright.async_api import async_playwright
from PIL import Image
A=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"]
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch(args=A)
        for v,vp,k in (('d',{"width":1600,"height":900},{}),('p',{"width":390,"height":844},{"is_mobile":True,"has_touch":True,"device_scale_factor":2})):
            c=await b.new_context(viewport=vp,**k); p=await c.new_page(); p.on("pageerror",lambda e:print("ERR",e))
            async def w(r): s=open('out/assets/m1/wake.js').read(); t=s.replace("/*DOT*/clamp(r-d+.5,0.,1.)","lev"); assert s!=t; await r.fulfill(body=t,content_type='text/javascript')
            async def g(r): s=open('out/assets/m1/page.js').read(); t=s.replace("if (frozen) return 1; if","if (1) return 0; if"); assert s!=t; await r.fulfill(body=t,content_type='text/javascript')
            await p.route('**/wake.js',w); await p.route('**/page.js',g); await p.goto('http://127.0.0.1:8790/'); await p.wait_for_timeout(5000)
            for n,sc in SCENES.items():
                W,H=(1600,900) if v=='d' else ((390,round(390/sc['ca'])) if sc['ca']>.62 else (390,844))
                await p.evaluate("n=>{const e=document.querySelector(`[data-wake=${n}]`);e.closest('[data-scene]').scrollIntoView({block:'start',behavior:'instant'})}",n); await p.wait_for_function("n=>{const v=__V.find(v=>v.name===n);return v.w.ready}",arg=n,timeout=60000); await p.wait_for_timeout(1500)
                # draw it alone at the exact size wanted
                await p.evaluate("([n,W,H])=>{document.body.insertAdjacentHTML('beforeend','<div id=bx style=\"position:fixed;left:0;top:0;z-index:999;background:#fff\"></div>');const bx=document.querySelector('#bx');bx.style.width=W+'px';bx.style.height=H+'px';const e=document.querySelector(`[data-wake=${n}]`);e.__p=e.parentNode;e.__s=e.nextSibling;bx.append(e)}",[n,W,H]); await p.wait_for_timeout(900)
                raw=await p.locator('#bx').screenshot(); await p.evaluate("n=>{const e=document.querySelector(`[data-wake=${n}]`);e.__p.insertBefore(e,e.__s);document.querySelector('#bx').remove()}",n)
                im=Image.open(io.BytesIO(raw)).convert('RGB'); f=f'src/base-{n}-{v}.webp'; im.save(f,quality=66 if v=='d' else 60,method=6); import os; print(f,im.size,os.path.getsize(f))
        await b.close()
asyncio.run(main())
