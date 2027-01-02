import asyncio
from playwright.async_api import async_playwright
from PIL import Image
A=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"]
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch(args=A); c=await b.new_context(viewport={"width":1200,"height":630},device_scale_factor=2); p=await c.new_page()
        async def g(r): s=open('out/assets/m1/page.js').read(); t=s.replace("if (frozen) return 1; if","if (1) return .47; if"); assert s!=t; await r.fulfill(body=t,content_type='text/javascript')
        await p.route('**/page.js',g); await p.goto('http://127.0.0.1:8790/'); await p.wait_for_timeout(6000)
        await p.add_style_tag(content='.top,.cue,.shard .acts,.shard .fine{display:none!important}.cover{padding:14px!important;height:630px!important;min-height:0!important}.shard{left:17px!important;bottom:17px!important;width:600px!important;padding:74px 60px 40px 44px!important}.shard h1{font-size:74px!important}.lead{font-size:21px!important;max-width:24ch!important;margin-top:16px!important;font-weight:600}')
        await p.evaluate("document.querySelector('.lead').textContent='Golam Robbanie Sajib, AI engineer'"); await p.wait_for_timeout(1500); await p.screenshot(path='/tmp/og.png'); Image.open('/tmp/og.png').convert('RGB').resize((1200,630),3).save('src/og.jpg',quality=86,optimize=True); await b.close()
asyncio.run(main())
