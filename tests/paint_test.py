from pathlib import Path
PAGE=Path(__file__).resolve().parent.parent/'index.html'
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':390,'height':844},device_scale_factor=1)
        errs=[]; pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
        await pg.goto(PAGE.as_uri()); await pg.wait_for_timeout(2500)
        art=await pg.query_selector('#art'); bb=await art.bounding_box(); cx=bb['x']+bb['width']/2; cy=bb['y']+bb['height']/2
        shot=0
        async def snap(label,wait=1300):
            nonlocal shot; await pg.wait_for_timeout(wait)
            st=await pg.evaluate("(()=>{const s=JSON.parse(localStorage.getItem('pc-current-v1'));return {auto:s.auto,fills:s.fills.length,rainbow:s.rainbow,prep:s.prep,img:document.querySelectorAll('#art svg image').length,pill:document.querySelector('#pill').hidden?'':document.querySelector('#pill').textContent}})()")
            print(f'{shot:02d} {label}: {st}')
            await art.screenshot(path=f'/tmp/pt{shot:02d}.png'); shot+=1
        async def c(sel): await pg.click(sel); 
        await c('[data-tab="paint"]')
        await c('[data-act="auto"]'); await snap('auto on')
        for s in ['rings','gradient','confetti','stained']:
            await c(f'[data-set="A.scheme"][data-v="{s}"]'); await snap('scheme '+s)
        await c('[data-set="A.bg"][data-v="true"]'); await snap('bg fill')
        await c('[data-set="A.bg"][data-v="false"]'); await snap('bg leave')
        await pg.evaluate("(()=>{const r=document.querySelector('#s_A_cov');r.value=.4;r.dispatchEvent(new Event('input',{bubbles:true}));r.dispatchEvent(new Event('change',{bubbles:true}))})()"); await snap('coverage .4')
        await c('[data-act="mpaint"]')
        await pg.mouse.click(cx+60,cy+20); await snap('tap fill')
        await c('[data-pc=""]'); await pg.mouse.click(cx+60,cy+20); await snap('erase tap')
        await c('[data-pc="#3b6bd6"]')
        await c('[data-set="S.prep"][data-v="one"]'); await pg.mouse.click(cx-80,cy-40); await snap('just here')
        await c('[data-set="S.rainbow"][data-v="around"]'); await snap('rainbow around')
        await c('[data-act="unfill"]'); await snap('undo fill')
        await c('[data-act="autonew"]'); await snap('new colours')
        await c('[data-act="surprise"]'); await snap('surprise')
        await c('[data-act="clearpaint"]'); await snap('clear')
        await c('[data-act="undo"]'); await snap('undo clear')
        print('errors',errs); await b.close()
asyncio.run(main())
