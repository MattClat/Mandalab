from pathlib import Path
PAGE=Path(__file__).resolve().parent.parent/'index.html'
import asyncio, urllib.parse, xml.dom.minidom
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':390,'height':844})
        errs=[]; pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
        await pg.goto(PAGE.as_uri()); await pg.wait_for_timeout(2500)
        await pg.click('[data-pre="2"]'); await pg.wait_for_timeout(300)   # Rose window
        await pg.click('[data-act="save"]'); await pg.wait_for_timeout(1500)
        print('png ready', await pg.evaluate("!!document.querySelector('#ovimg')"))
        await pg.click('[data-ext="svg"]'); await pg.wait_for_timeout(500)
        async def grab(name):
            src=await pg.get_attribute('#exBody img.exprev','src'); svg=urllib.parse.unquote(src.split(',',1)[1])
            xml.dom.minidom.parseString(svg)  # must be well-formed
            open(f'/tmp/{name}.svg','w').write(svg)
            summ=await pg.inner_text('#exBody .sum'); print(name,'|',summ)
        await grab('ex_default')
        await pg.click('[data-ex="colors"][data-v="draw"]'); await pg.click('[data-ex="line"][data-v="drawn"]'); await pg.click('[data-ex="wobble"][data-v="true"]'); await pg.wait_for_timeout(300); await grab('ex_drawn')
        await pg.click('[data-ex="split"][data-v="false"]'); await pg.click('[data-ex="fills"][data-v="true"]'); await pg.click('[data-ex="circle"][data-v="false"]'); await pg.wait_for_timeout(300); await grab('ex_merged')
        await pg.fill('#ex_size','8'); await pg.press('#ex_size','Tab'); await pg.click('[data-ex="unit"][data-v="in"]'); await pg.wait_for_timeout(300); await grab('ex_inch')
        head=open('/tmp/ex_inch.svg').read()[:300]; print(head)
        await pg.screenshot(path='/tmp/ex_ui.png',full_page=False)
        print('errors',errs); await b.close()
asyncio.run(main())
