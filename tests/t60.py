import asyncio
from playwright.async_api import async_playwright
STUB=open('/home/claude/jingle-maker/tests/t41.py').read().split('STUB = """')[1].split('"""')[0]
STUB2="""window.addEventListener('DOMContentLoaded',()=>{ const o=window.showDirectoryPicker; window.showDirectoryPicker = async (opt) => { window.__picks=(window.__picks||0)+1; if (opt && opt.id==='usbDir') { const r=await navigator.storage.getDirectory(); return await r.getDirectoryHandle('USB',{create:true}); } return o(opt); }; });"""
async def ls(pg, path):
    return await pg.evaluate("async (p)=>{ let d=await navigator.storage.getDirectory(); for (const n of p) d=await d.getDirectoryHandle(n); const o=[]; for await (const [n,h] of d.entries()) o.push(n + (h.kind==='file' ? ':' + (await h.getFile()).size : '/')); return o.sort(); }", path)
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
    ctx = await b.new_context(viewport={'width':1600,'height':900}); await ctx.add_init_script(STUB); await ctx.add_init_script(STUB2)
    pg = await ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.goto('http://localhost:8765/jingle-maker.html'); await asyncio.sleep(0.8)
    await pg.evaluate("""async () => { const r = await navigator.storage.getDirectory(); for (const n of ['作業','USB']) try { await r.removeEntry(n, { recursive: true }); } catch (e) {}
      const d = await (await r.getDirectoryHandle('作業', { create: true })).getDirectoryHandle('ジングルオケ', { create: true });
      const ab = await (await fetch('/oke/sample_oke_14bars_034.2s_-12dB.wav')).arrayBuffer(); const w = await (await d.getFileHandle('sample_oke_14bars_034.2s_-12dB.wav', { create: true })).createWritable(); await w.write(ab); await w.close(); }""")
    await pg.click('.modalBack button[data-a="pick"]'); await asyncio.sleep(1.5)
    print('settings USB:', await pg.evaluate("()=>$('usbDirName').textContent"), '| oke', await pg.evaluate("()=>bgm.list.length"))
    await pg.set_input_files('#fileWav', 'iinaoshi_hard.wav'); await asyncio.sleep(3)
    await pg.evaluate("()=>{ for (const t of [10.5, 23.5, 31.5, 48]) addMark(t*48000); }"); await asyncio.sleep(0.6)
    # ---- right double-click on take 4 near the OK
    T=3; off=31.5
    await pg.evaluate(f"()=>{{ const t=takes[{T}]; t.dom.root.scrollIntoView({{block:'center'}}); fitView(t); }}"); await asyncio.sleep(0.4)
    cv=(await pg.query_selector_all('.take canvas'))[T]; bb=await cv.bounding_box()
    fx=await pg.evaluate(f"()=>{{const t=takes[{T}]; return ((43.8-{off})*48000-t.view.v0)/(t.view.v1-t.view.v0);}}")
    x=bb['x']+bb['width']*fx; y=bb['y']+60
    await pg.mouse.click(x,y,button='right'); await asyncio.sleep(0.15)
    m1=await pg.evaluate("()=>[...document.querySelectorAll('.menu button')].map(b=>b.innerText.split('\\n')[0])")
    await pg.mouse.click(x,y,button='right')
    played=[]; 
    for k in range(70):
        await asyncio.sleep(0.1); v=await pg.evaluate("()=>Player.src&&Player.lane?[takes.indexOf(Player.lane), Player.pos()/48000]:null")
        if v: played.append(round(v[1]+off,2))
    print('first right-click menu:', m1[-2:], '| menu after 2nd:', await pg.evaluate("()=>!!document.querySelector('.menu')"))
    print('retake chain', await pg.evaluate(f"()=>window._retakeDebug && window._retakeDebug.chain.map(v=>+(v+{off}).toFixed(2))"), 'OK', await pg.evaluate(f"()=>window._retakeDebug && window._retakeDebug.ok.map(v=>+(v+{off}).toFixed(2))"))
    # which ranges were heard, in order (start of each run)
    runs=[]; 
    for i,v in enumerate(played):
        if i==0 or v < played[i-1]-0.3 or v > played[i-1]+0.6: runs.append(v)
    print('played run starts (s):', runs)
    print('view', await pg.evaluate(f"()=>{{const t=takes[{T}]; return [t.view.v0/48000+{off}, t.view.v1/48000+{off}].map(v=>+v.toFixed(2))}}"), 'sel', await pg.evaluate(f"()=>takes[{T}].sel.map(v=>+(v/48000+{off}).toFixed(2))"))
    row=await (await pg.query_selector_all('.take'))[T].bounding_box(); await pg.screenshot(path='retake.png', clip={'x':row['x'],'y':row['y'],'width':row['width'],'height':125})
    # ---- clicks elsewhere keep the OK box and frames
    await pg.mouse.click(bb['x']+30, y); await asyncio.sleep(0.2)
    print('after a click: retk', await pg.evaluate("()=>!!retk"), 'cands', await pg.evaluate("()=>cands&&cands.length"))
    # ---- earliest frame -> ここから詰める
    g=await pg.evaluate(f"()=>[...candGroups(takes[{T}]).values()].map(r=>r.map(v=>v/48000)).sort((a,b)=>a[0]-b[0])")
    first=g[0]; fx=await pg.evaluate(f"()=>{{const t=takes[{T}]; return (({first[0]}+{first[1]})/2*48000-t.view.v0)/(t.view.v1-t.view.v0);}}")
    await pg.mouse.click(bb['x']+bb['width']*fx, y, button='right'); await asyncio.sleep(0.3)
    m=await pg.evaluate("()=>[...document.querySelectorAll('.menu button')].map(b=>b.innerText.split('\\n')[0])"); print('frame menu:', m)
    L0=await pg.evaluate(f"()=>tlen(takes[{T}])")
    for bt in await pg.query_selector_all('.menu button'):
        if 'ここから詰める' in await bt.inner_text(): await bt.click(); break
    await asyncio.sleep(0.4)
    L1=await pg.evaluate(f"()=>tlen(takes[{T}])")
    print('詰めた秒', round((L0-L1)/48000,2), '(earliest frame', round(first[0]+off,2), '→ OK head)', 'cursor', await pg.evaluate(f"()=>+(takes[{T}].cursor/48000+{off}).toFixed(2)"), 'retk kept', await pg.evaluate("()=>!!retk"))
    # ---- 言い直しを解除
    await pg.mouse.click(bb['x']+30, y, button='right'); await asyncio.sleep(0.3)
    for bt in await pg.query_selector_all('.menu button'):
        if '言い直しを解除' in await bt.inner_text(): await bt.click(); break
    await asyncio.sleep(0.2); print('after 解除: retk', await pg.evaluate("()=>retk"), 'cands', await pg.evaluate("()=>cands"))
    # ---- USB: Done without a USB folder
    await pg.evaluate(f"()=>{{ const t=takes[{T}]; t.dom.root.querySelector('.noEd').click(); }}"); await asyncio.sleep(0.5)
    await pg.evaluate(f"()=>{{ const t=takes[{T}]; t.dom.fname.value='1207月ちょいJ'; t.dom.root.querySelector('.mk').click(); }}"); await asyncio.sleep(0.6)
    print('dialog 1:', await pg.evaluate("()=>{const d=document.querySelector('.modalBack .dmsg'); return d&&d.textContent}"), [await x.inner_text() for x in await pg.query_selector_all('.modalBack button')])
    await pg.click('.modalBack button.primary'); await pg.wait_for_function(f"()=>takes[{T}].made", timeout=60000); await asyncio.sleep(0.8)
    sname=await pg.evaluate("()=>sess.dir.name")
    print('toast:', await pg.evaluate("()=>$('toast').textContent")); print('USB:', await ls(pg,['USB']), '| ジングル:', await ls(pg,['作業','セッション',sname,'ジングル']), '| settings:', await pg.evaluate("()=>$('usbDirName').textContent"))
    # ---- Done again, same name: no questions, overwritten
    await pg.evaluate(f"()=>{{ takes[{T}].made=null; takes[{T}].dom.root.querySelector('.mk').click(); }}"); await asyncio.sleep(0.5)
    print('dialog on 2nd Done:', await pg.evaluate("()=>!!document.querySelector('.modalBack')"))
    await pg.wait_for_function(f"()=>takes[{T}].made", timeout=60000); await asyncio.sleep(0.6)
    print('toast:', await pg.evaluate("()=>$('toast').textContent")); print('USB:', await ls(pg,['USB']))
    # ---- USB pulled out
    await pg.evaluate("async()=>{ const r=await navigator.storage.getDirectory(); await r.removeEntry('USB',{recursive:true}); }")
    await pg.evaluate(f"()=>{{ takes[{T}].made=null; takes[{T}].dom.root.querySelector('.mk').click(); }}"); await asyncio.sleep(0.6)
    print('dialog (pulled out):', await pg.evaluate("()=>{const d=document.querySelector('.modalBack .dmsg'); return d&&d.textContent}"))
    for bt in await pg.query_selector_all('.modalBack button'):
        if '今は選ばない' in await bt.inner_text(): await bt.click(); break
    await pg.wait_for_function(f"()=>takes[{T}].made", timeout=60000); await asyncio.sleep(0.6)
    print('toast:', await pg.evaluate("()=>$('toast').textContent"))
    await pg.evaluate(f"()=>{{ takes[{T}].made=null; takes[{T}].dom.root.querySelector('.mk').click(); }}"); await asyncio.sleep(0.5)
    print('dialog after 今は選ばない:', await pg.evaluate("()=>!!document.querySelector('.modalBack')"))
    await pg.wait_for_function(f"()=>takes[{T}].made", timeout=60000)
    print('errors', errs); await b.close()
asyncio.run(main())
