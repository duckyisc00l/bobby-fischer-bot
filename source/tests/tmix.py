# many games in a row in one browser: does he really open differently, and does the page say which year he is?
import asyncio,collections,time
from playwright.async_api import async_playwright
U='http://127.0.0.1:8123/';S="document.getElementById('mv').textContent.replace(/\\d+\\./g,' ').trim().split(/\\s+/).filter(Boolean)"
async def main():
  async with async_playwright() as p:
    br=await p.chromium.launch();errs=[]
    for side,reply in((0,['e2e4','g1f3']),(0,['d2d4','c2c4']),(1,['e7e5','b8c6']),(1,['c7c6','d7d5'])):
      cx=await br.new_context(viewport={'width':393,'height':852},device_scale_factor=2,has_touch=True,is_mobile=True);await cx.add_init_script('window.fischerSide=%d'%side);pg=await cx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)[:300]));await pg.goto(U);await pg.wait_for_function("document.getElementById('lo').hidden",timeout=60000)
      b=await pg.locator('#sq').bounding_box();c=b['width']/8;xy=lambda s:(b['x']+c*((7-(ord(s[0])-97)) if side else ord(s[0])-97)+c/2,b['y']+c*((int(s[1])-1) if side else 8-int(s[1]))+c/2);out=[];slow=[]
      for n in range(12):
        yr=await pg.inner_text('#yr');say=await pg.inner_text('#sy')
        if side:await pg.wait_for_function(S+".length>=1",timeout=30000)
        for i,u in enumerate(reply):
          have=await pg.evaluate(S+'.length')
          await pg.touchscreen.tap(*xy(u[:2]));await pg.touchscreen.tap(*xy(u[2:]));await pg.wait_for_timeout(60)
          if await pg.evaluate(S+'.length')==have:break
          t=time.time();await pg.wait_for_function("n=>"+S+".length>=n",arg=have+2,timeout=30000);slow.append(time.time()-t)
        out.append((yr,' '.join((await pg.evaluate(S))[1-side::2][:3]),say))
        if n==1 and side==0 and reply[0]=='e2e4':await pg.screenshot(path='y1.png')
        k=await pg.evaluate('fischer.lab().moves.length');await pg.tap('#gu');await pg.tap('#gb');await pg.wait_for_timeout(300)
        if k>=6:await pg.wait_for_function("document.getElementById('go').classList.contains('on')",timeout=9000);await pg.tap('#gb');await pg.wait_for_timeout(300)
        await pg.wait_for_function("!fischer.lab().away",timeout=12000)
      print('you are','Black' if side else 'White','and play',reply,'| his moves took up to %.1f s'%max(slow));[print('    ',a,b_.ljust(16),'|',s) for a,b_,s in out];await cx.close()
    print('errors',errs);await br.close()
asyncio.run(main())
