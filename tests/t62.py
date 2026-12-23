import asyncio, sys
from playwright.async_api import async_playwright
STUB=open('/home/claude/jingle-maker/tests/t41.py').read().split('STUB = """')[1].split('"""')[0]
DEV="""
window.__gum=[]; window.__sink=[]; window.__force=null; window.__devs=[
 {kind:'audioinput',deviceId:'default',label:'既定 - マイク (3- USB Audio CODEC )',groupId:'g1'},
 {kind:'audioinput',deviceId:'communications',label:'通信 - マイク (3- USB Audio CODEC )',groupId:'g1'},
 {kind:'audioinput',deviceId:'pcmic',label:'マイク (USB Advanced Audio Device)',groupId:'g2'},
 {kind:'audioinput',deviceId:'ufo',label:'マイク (3- USB Audio CODEC )',groupId:'g1'},
 {kind:'audioinput',deviceId:'us22',label:'IN 1-2 (US-2x2)',groupId:'g3'},
 {kind:'audiooutput',deviceId:'default',label:'既定 - スピーカー (USB Advanced Audio Device)',groupId:'g2'},
 {kind:'audiooutput',deviceId:'spk',label:'スピーカー (USB Advanced Audio Device)',groupId:'g2'},
 {kind:'audiooutput',deviceId:'ufoout',label:'スピーカー (3- USB Audio CODEC )',groupId:'g1'}];
navigator.mediaDevices.enumerateDevices = async () => window.__devs.filter(d=>!d.gone);
navigator.mediaDevices.getUserMedia = async (c) => {
  const want = c.audio && c.audio.deviceId && c.audio.deviceId.exact; window.__gum.push(want || '(指定なし)');
  const got = window.__force || want || 'pcmic';
  const ac = new AudioContext({sampleRate:48000}); const o = ac.createOscillator(); const d = ac.createMediaStreamDestination(); o.connect(d); o.start();
  const tr = d.stream.getAudioTracks()[0]; const lab = window.__devs.find(x=>x.deviceId===got).label;
  Object.defineProperty(tr,'label',{get:()=>lab}); const gs = tr.getSettings.bind(tr); tr.getSettings = () => Object.assign(gs(), {deviceId: got, sampleRate:48000});
  return d.stream;
};
const _sS = AudioContext.prototype.setSinkId;
AudioContext.prototype.setSinkId = async function(id){ window.__sink.push(id); Object.defineProperty(this,'sinkId',{get:()=>id, configurable:true}); };
"""
async def st(pg):
    return await pg.evaluate("()=>({in:[...$('selIn').options].map(o=>o.text), inVal:$('selIn').value, out:[...$('selOut').options].map(o=>o.text), outVal:$('selOut').value, mon:mon.on, label:$('monDev').textContent, toast:$('toast').classList.contains('show')?$('toast').textContent:''})")
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
    ctx = await b.new_context(viewport={'width':1600,'height':900}); await ctx.add_init_script(STUB); await ctx.add_init_script(DEV)
    pg = await ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.goto('http://localhost:8765/jingle-maker.html'); await asyncio.sleep(0.8)
    await pg.click('.modalBack button[data-a="pick"]'); await asyncio.sleep(0.8)
    s=await st(pg); print('一覧 入力:', s['in']); print('一覧 出力:', s['out'])
    # 1) nothing chosen -> monitor refuses
    await pg.click('#btnMon'); await asyncio.sleep(0.6); s=await st(pg)
    print('1 未選択でモニター: mon', s['mon'], '| toast', s['toast'], '| gUM', await pg.evaluate("()=>__gum"))
    # 2) choose UFO202
    await pg.evaluate("()=>{__gum.length=0}"); await pg.select_option('#selIn','ufo'); await asyncio.sleep(0.2)
    await pg.click('#btnMon'); await asyncio.sleep(0.8); s=await st(pg)
    print('2 UFO を選んでモニター: mon', s['mon'], '| gUM', await pg.evaluate("()=>__gum"), '| ボタン下', s['label'], '| toast', s['toast'])
    # 3) Chrome hands back a different device
    await pg.click('#btnMon'); await asyncio.sleep(0.3)
    await pg.evaluate("()=>{__force='pcmic'}"); await pg.click('#btnMon'); await asyncio.sleep(0.8); s=await st(pg)
    print('3 違う機器が開いた: ボタン下', s['label'], '| toast', s['toast'])
    await pg.click('#btnMon'); await asyncio.sleep(0.3); await pg.evaluate("()=>{__force=null}")
    # 4) output not chosen -> play refuses; choose -> sink set
    await pg.set_input_files('#fileWav', 'iinaoshi_8.wav'); await asyncio.sleep(2.5)
    await pg.evaluate("()=>{ setActive(topL); togglePlay(); }"); await asyncio.sleep(0.4); s=await st(pg)
    print('4 出力未選択で再生: playing', await pg.evaluate("()=>!!Player.src"), '| toast', s['toast'])
    await pg.select_option('#selOut','ufoout'); await asyncio.sleep(0.3)
    await pg.evaluate("()=>{ setActive(topL); togglePlay(); }"); await asyncio.sleep(0.4)
    print('  出力を選んで再生: playing', await pg.evaluate("()=>!!Player.src"), '| setSinkId', await pg.evaluate("()=>__sink"), '| sinkId', await pg.evaluate("()=>actx.sinkId"))
    await pg.evaluate("()=>Player.stop()")
    # 5) reload with US-2x2 saved but unplugged
    await pg.select_option('#selIn','us22'); await asyncio.sleep(0.2)
    await ctx.add_init_script("window.__devs && (window.__devs.find(d=>d.deviceId==='us22').gone=true);")
    await pg.reload(); await asyncio.sleep(1.2)
    if await pg.query_selector('.modalBack button[data-a="pick"]'): await pg.click('.modalBack button[data-a="pick"]'); await asyncio.sleep(0.8)
    s=await st(pg); print('5 US-2x2 を覚えているが抜けている: 入力', s['in'][int(0)] if s['inVal']=='' else s['inVal'], '| 選択値', repr(s['inVal']), '| 出力は覚えている', s['outVal'])
    await pg.click('#btnMon'); await asyncio.sleep(0.6); s=await st(pg); print('  モニター: mon', s['mon'], '| toast', s['toast'])
    print('errors', errs); await b.close()
asyncio.run(main())
