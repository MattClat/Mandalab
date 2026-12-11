from pathlib import Path
PAGE=Path(__file__).resolve().parent.parent/'index.html'
import asyncio, xml.dom.minidom, time
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); ctx=await b.new_context(viewport={'width':390,'height':844}); await ctx.grant_permissions(['clipboard-read','clipboard-write'])
        pg=await ctx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
        await pg.goto(PAGE.as_uri()); await pg.wait_for_timeout(2500)
        for pre,name in [(0,'sketch'),(2,'rose')]:
            await pg.click(f'[data-pre="{pre}"]'); await pg.wait_for_timeout(300)
            await pg.click('[data-tab="paint"]'); 
            on=await pg.evaluate("JSON.parse(localStorage.getItem('pc-current-v1')).auto.on")
            if not on: await pg.click('[data-act="auto"]')
            await pg.wait_for_timeout(1500)
            await pg.click('[data-act="save"]'); await pg.wait_for_timeout(500); await pg.click('[data-ext="svg"]')
            t=time.time()
            for i in range(40):
                s=await pg.inner_text('#exBody .sum')
                if 'Tracing' not in s: break
                await pg.wait_for_timeout(250)
            print(name,'trace wait %.1fs'%(time.time()-t),'|',s)
            await pg.click('[data-ex="colors"][data-v="draw"]'); await pg.wait_for_timeout(300)
            await pg.click('[data-act="copysvg"]'); await pg.wait_for_timeout(300)
            svg=await pg.evaluate("navigator.clipboard.readText()")
            xml.dom.minidom.parseString(svg.encode()); open(f'/tmp/tr_{name}.svg','w').write(svg)
            print(' size KB',len(svg)//1024,'paint layers',svg.count('id="paint-'))
            await pg.click('[data-ex="colors"][data-v="layer"]'); await pg.click('[data-act="close"]')
        print('errors',errs); await b.close()
asyncio.run(main())
