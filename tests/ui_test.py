from pathlib import Path
PAGE=Path(__file__).resolve().parent.parent/'index.html'
import asyncio, sys
from playwright.async_api import async_playwright
URL=PAGE.as_uri()
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        pg=await b.new_page(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=False)
        errs=[]
        pg.on('pageerror',lambda e:errs.append('pageerror: '+str(e)))
        pg.on('console',lambda m:errs.append('console '+m.type+': '+m.text) if m.type in('error','warning') else None)
        await pg.goto(URL); await pg.wait_for_timeout(2500)
        async def click(sel,wait=300):
            await pg.click(sel); await pg.wait_for_timeout(wait)
        art=await pg.query_selector('#art'); bb=await art.bounding_box(); cx=bb['x']+bb['width']/2; cy=bb['y']+bb['height']/2
        # turn gesture
        await pg.mouse.move(cx+100,cy); await pg.mouse.down()
        for i in range(10): await pg.mouse.move(cx+100,cy+i*8); await pg.wait_for_timeout(16)
        await pg.mouse.up(); await pg.wait_for_timeout(300)
        rot=await pg.evaluate("JSON.parse(localStorage.getItem('pc-current-v1')).rot"); print('rot after drag',rot)
        # tabs
        for t in ['center','paint','motion','style','layers']:
            await click(f'[data-tab="{t}"]')
        # presets
        n=await pg.locator('[data-pre]').count()
        for i in range(n): await click(f'[data-pre="{i}"]',150)
        # layer type cycle on layer 0
        types=await pg.eval_on_selector_all('.types [data-v]','els=>els.map(e=>e.dataset.v)')
        for t in types: await click(f'.types [data-v="{t}"]',80)
        print('types tried',len(types))
        # sliders: move every visible range input
        cnt=await pg.evaluate("""()=>{let c=0;for(const r of document.querySelectorAll('#panel input[type=range]')){r.value=(+r.min+ +r.max)/2;r.dispatchEvent(new Event('input',{bubbles:true}));r.dispatchEvent(new Event('change',{bubbles:true}));c++}return c}""")
        print('sliders',cnt)
        # add, dup, hide, fwd, back, delete
        for a in ['add','dup','hide','hide','back','fwd','reseed' ,'modreset','del']:
            if await pg.locator(f'[data-act="{a}"]').count(): await click(f'[data-act="{a}"]',150)
        # auto colour
        await click('[data-tab="paint"]'); await click('[data-act="auto"]',1500)
        has_paint=await pg.evaluate("!!document.querySelector('#art svg image')"); print('auto colour image',has_paint)
        await click('[data-act="surprise"]',1500)
        # tap paint
        await click('#tPaint'); await pg.mouse.click(cx+40,cy+40); await pg.wait_for_timeout(1200)
        fills=await pg.evaluate("JSON.parse(localStorage.getItem('pc-current-v1')).fills.length"); print('fills',fills)
        await click('#tPaint')
        # play with paint
        await click('#tPlay',2500)
        imgs=await pg.evaluate("document.querySelectorAll('#art svg image').length"); print('play images',imgs)
        tr=await pg.evaluate("[...document.querySelectorAll('#art g[data-i]')].map(g=>g.getAttribute('transform')).filter(Boolean).length"); print('spinning groups',tr)
        await click('[data-tab="motion"]')
        for a in ['counter','together','gears','center','mrand']: await click(f'[data-act="{a}"]',200)
        for st in ['sway','tick','spin']: await click(f'[data-set="M.style"][data-v="{st}"]',300)
        await click('#tPlay'); await click('#tPlay'); await click('#tPlay',400)  # toggle quickly: no double loop
        await click('[data-act="mstop"]')
        # draw mode stroke
        await click('#tDraw')
        await pg.mouse.move(cx+60,cy-30); await pg.mouse.down()
        for i in range(15): await pg.mouse.move(cx+60+i*6,cy-30+i*3); await pg.wait_for_timeout(16)
        await pg.mouse.up(); await pg.wait_for_timeout(300)
        await pg.mouse.click(cx+20,cy+20); await pg.wait_for_timeout(200)  # tap: no empty layer
        st=await pg.evaluate("JSON.parse(localStorage.getItem('pc-current-v1')).layers.map(l=>l.type+(l.strokes?':'+l.strokes.length:''))"); print('layers',st)
        await click('#tDraw')
        # mutate
        await click('[data-act="mutate"]',600); await click('[data-mu="2"]',600); await click('[data-mw="true"]',300); await click('[data-mu="0"]',600); await click('[data-act="mclose"]')
        # shuffle, undo, redo, ink
        await click('[data-act="shuffle"]'); await click('[data-act="undo"]'); await click('[data-act="redo"]'); await click('[data-act="draw"]',2500)
        # save
        await click('[data-act="save"]',1500)
        ok=await pg.evaluate("!document.querySelector('#ov').hidden && document.querySelector('#ovimg').src.startsWith('data:image/png')"); print('export png',ok)
        await click('[data-act="close"]')
        await click('[data-act="gsave"]')
        # symmetry buttons
        for a in ['symp','symp','symm']: await click(f'[data-act="{a}"]',100)
        await pg.screenshot(path='/tmp/ui_final.png')
        print('ERRORS:',len(errs)); [print(' ',e) for e in errs[:20]]
        await b.close()
asyncio.run(main())
