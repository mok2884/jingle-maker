import asyncio, time
from playwright.async_api import async_playwright
STUB=open('/home/claude/jingle-maker/tests/t41.py').read().split('STUB = """')[1].split('"""')[0]
async def setup(b, wav, marks):
    ctx = await b.new_context(viewport={'width':1600,'height':900}); await ctx.add_init_script(STUB)
    pg = await ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.goto('http://localhost:8765/jingle-maker.html'); await asyncio.sleep(0.8)
    await pg.click('.modalBack button[data-a="pick"]'); await asyncio.sleep(1)
    await pg.set_input_files('#fileWav', wav); await asyncio.sleep(3)
    await pg.evaluate(f"()=>{{ for (const t of {marks}) addMark(t*48000); }}"); await asyncio.sleep(0.6)
    return ctx, pg, errs
async def retake(pg, ti, off, click):
    await pg.evaluate(f"()=>{{ window._retakeDebug=null; findRetake(takes[{ti}], ({click}-{off})*48000); }}"); await asyncio.sleep(2.2)
    d=await pg.evaluate("()=>window._retakeDebug")
    return d and [round(v+off,2) for v in d['chain']], d and round(d['med'],3)
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
    # ---- 8 attempts, the first read straight on from the sentence before
    ctx, pg, errs = await setup(b, 'iinaoshi_8.wav', [25.0])
    await pg.evaluate("()=>{ window._retakeDebug=null; findRetake(takes[0], 20.5*48000); }")
    log=[]; t0=time.time()
    for k in range(90):
        await asyncio.sleep(0.05); log.append(await pg.evaluate("()=>Player.src&&Player.lane?Player.pos()/48000:null"))
    d=await pg.evaluate("()=>window._retakeDebug")
    print('8回: chain (new→old)', d['chain'], '| expect NG7..NG1 = 17.72 16.15 13.78 11.71 9.32 7.59 3.52')
    runs=[]; 
    for i,v in enumerate(log):
        if v is not None and (i==0 or log[i-1] is None or v < log[i-1]-0.3): runs.append([v,v])
        elif v is not None: runs[-1][1]=v
    print('   played:', [f'{a:.2f}→{c:.2f}' for a,c in runs], '| active lane is take', await pg.evaluate("()=>takes.indexOf(activeLane)"))
    # 詰める from the earliest frame
    first=min(d['chain']); 
    r=await pg.evaluate("()=>{ const t=takes[0]; const r=[...candGroups(t).values()].sort((a,b)=>a[0]-b[0])[0]; return [r[0]/48000, r[1]/48000, tsumeRange(t, r)]; }")
    L0=await pg.evaluate("()=>tlen(takes[0])"); await pg.evaluate("()=>{ const t=takes[0]; const r=[...candGroups(t).values()].sort((a,b)=>a[0]-b[0])[0]; const tr=tsumeRange(t, r); opDelete(t, tr[0], tr[1]); }")
    L1=await pg.evaluate("()=>tlen(takes[0])")
    print('   earliest frame', [round(v,2) for v in r[:2]], '→ cut', round((L0-L1)/48000,2), 's (from', round(r[2][0]/48000,2), 'to', round(r[2][1]/48000,2), ')')
    # Space stops the chain; a click cancels it
    await ctx.close()
    ctx, pg, errs2 = await setup(b, 'iinaoshi_8.wav', [25.0])
    await pg.evaluate("()=>findRetake(takes[0], 20.5*48000)"); await asyncio.sleep(0.6)
    await pg.keyboard.press('Space'); await asyncio.sleep(0.2)
    s1=await pg.evaluate("()=>!!Player.src"); await asyncio.sleep(2.5); s2=await pg.evaluate("()=>!!Player.src")
    print('Space: playing right after', s1, '| 2.5 s later (no 2nd item)', s2)
    await pg.evaluate("()=>findRetake(takes[0], 20.5*48000)"); await asyncio.sleep(1.2)
    cv=(await pg.query_selector_all('.take canvas'))[0]; bb=await cv.bounding_box()
    await pg.mouse.click(bb['x']+40, bb['y']+60); await asyncio.sleep(0.1)
    c1=await pg.evaluate("()=>!!Player.src"); await asyncio.sleep(2.5); c2=await pg.evaluate("()=>!!Player.src")
    print('click: playing right after', c1, '| 2.5 s later', c2)
    await ctx.close()
    # ---- earlier file: unchanged results?
    ctx, pg, errs3 = await setup(b, 'iinaoshi_hard.wav', [10.5, 23.5, 31.5, 48])
    for ti, off, click, exp in [(0,0,4.6,[1.5]),(1,10.5,17.4,[13.68,11.96]),(3,31.5,43.8,[40.59,37.87,35.43])]:
        c,m=await retake(pg, ti, off, click); print(f'hard take{ti+1}', c, 'expect ~', exp)
    print('errors', errs, errs2, errs3); await ctx.close(); await b.close()
asyncio.run(main())
