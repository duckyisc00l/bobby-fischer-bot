# the scoreboard in the real page, against a stand-in server: every way a game can end, no connection, paging, looks
import asyncio,json,sys
from playwright.async_api import async_playwright
U='http://127.0.0.1:8123/';W='http://127.0.0.1:8125'
async def main():
  async with async_playwright() as p:
    br=await p.chromium.launch();errs=[]
    async def ctx(side=0,moves=None,w=393,h=852,wall=W):
        cx=await br.new_context(viewport={'width':w,'height':h},device_scale_factor=2,has_touch=True,is_mobile=True);await cx.add_init_script("window.fischerSide=%d;window.fischerWall=%s;"%(side,json.dumps(wall))+("if(!sessionStorage.x){sessionStorage.x=1;localStorage.setItem('fischer-game',JSON.stringify({me:%d,moves:%s}))}"%(side,json.dumps(moves)) if moves else ''));return cx
    async def page(cx):
        pg=await cx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)[:300]));await pg.goto(U);await pg.wait_for_function("document.getElementById('lo').hidden",timeout=60000);me=await pg.evaluate('fischer.lab().me');b=await pg.locator('#sq').bounding_box();c=b['width']/8;pg.xy=lambda s:(b['x']+c*((7-(ord(s[0])-97)) if me else ord(s[0])-97)+c/2,b['y']+c*((int(s[1])-1) if me else 8-int(s[1]))+c/2);return pg
    async def mv(pg,u):await pg.evaluate('scrollTo(0,0)');await pg.touchscreen.tap(*pg.xy(u[:2]));await pg.touchscreen.tap(*pg.xy(u[2:]))
    async def wall(pg,ms=900):
        await pg.wait_for_timeout(ms);return await pg.evaluate("""()=>{const $=i=>document.getElementById(i),w=$('wl');return w.hidden?'hidden':[$('wL').textContent+($('wL').ariaPressed==='true'?'*':''),$('wW').textContent+($('wW').ariaPressed==='true'?'*':''),$('wm').textContent,[...$('wr').children].slice(0,4).map(l=>[...l.children].map(x=>x.textContent).join(' | ')),$('wn').hidden?'':$('wn').textContent,$('wo').hidden?'':'[more]',$('ws').textContent]}""")
    over=lambda pg:pg.wait_for_function("fischer.lab().over",timeout=40000)
    cx=await ctx(0,['f2f3','e7e5']);pg=await page(cx);print('1 empty:',await wall(pg));await mv(pg,'g2g4');await over(pg);print('  mated:',await wall(pg));await pg.reload();await pg.wait_for_function("document.getElementById('lo').hidden",timeout=60000);print('  refreshed:',await wall(pg));k1=await pg.evaluate("localStorage.getItem('fischer-key')");A=cx,pg
    cx=await ctx(0,['e2e4','e7e5','f1c4','b8c6','d1h5','g8f6']);pg=await page(cx);await mv(pg,'h5f7');await over(pg);print('2 the visitor mates:',await wall(pg));await pg.wait_for_timeout(700);await pg.click('#gl');print('  looked at the board:',(await wall(pg,300))[:3]);await cx.close()
    cx=await ctx(1,['g1f3','g8f6','f3g1','f6g8','g1f3','g8f6','f3g1']);pg=await page(cx);await mv(pg,'f6g8');await over(pg);print('3 draw by repetition:',await wall(pg));await cx.close()
    cx=await ctx(0,['e2e4','c7c5','g1f3','d7d6']);pg=await page(cx);await pg.tap('#gu');await pg.tap('#gb');print('4 gave up after 4 half moves:',(await wall(pg))[:3]);await cx.close()
    cx=await ctx(0,['e2e4','c7c5','g1f3','d7d6','d2d4','c5d4']);pg=await page(cx);await pg.tap('#gu');await pg.tap('#gb');print('  gave up after 6:',(await wall(pg))[:4]);await cx.close()
    cx,pg=A;await pg.wait_for_timeout(4500);await cx.add_init_script("window.fischerWall='http://127.0.0.1:9'");await pg.evaluate("localStorage.setItem('fischer-game',JSON.stringify({me:0,moves:['f2f3','e7e5']}))");await pg.reload();await pg.wait_for_function("document.getElementById('lo').hidden",timeout=60000);print('5 no connection:',await wall(pg));await mv(pg,'g2g4');await over(pg);await pg.wait_for_timeout(300);print('  waiting to be sent:',len(json.loads(await pg.evaluate("localStorage.getItem('fischer-results')"))));await pg.close()
    cx2=await br.new_context(viewport={'width':393,'height':852},storage_state=await cx.storage_state(),has_touch=True,is_mobile=True);await cx2.add_init_script("window.fischerSide=0;window.fischerWall='%s'"%W);pg=await cx2.new_page();pg.on('pageerror',lambda e:errs.append(str(e)[:300]));await pg.goto(U);print('  connected again next time:',await wall(pg,1500),'same key',k1==await pg.evaluate("localStorage.getItem('fischer-key')"),'left over',await pg.evaluate("localStorage.getItem('fischer-results')"));await cx2.close()
    cx=await ctx(0,None,393,852,'');pg=await page(cx);print('6 anywhere but the real website:',await wall(pg,300));await cx.close()
    print('errors',errs);await br.close()
asyncio.run(main())
