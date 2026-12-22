import asyncio,time,json
from playwright.async_api import async_playwright
U='http://127.0.0.1:8123/'
async def main():
  async with async_playwright() as p:
    br=await p.chromium.launch();errs=[]
    async def ctx(side=None):
        cx=await br.new_context(viewport={'width':393,'height':852},device_scale_factor=2,has_touch=True,is_mobile=True)
        if side is not None:await cx.add_init_script('window.fischerSide=%d'%side)
        return cx
    async def page(cx):
        pg=await cx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)[:300]));await pg.goto(U);await pg.wait_for_function("document.getElementById('lo').hidden",timeout=60000);b=await pg.locator('#sq').bounding_box();c=b['width']/8;me=await pg.evaluate("fischer.lab().me")
        pg.xy=lambda s:(b['x']+c*((7-(ord(s[0])-97)) if me else ord(s[0])-97)+c/2,b['y']+c*((int(s[1])-1) if me else 8-int(s[1]))+c/2);pg.me=me;return pg
    tap=lambda pg,s:pg.touchscreen.tap(*pg.xy(s));st=lambda pg:pg.inner_text('#st');mv=lambda pg:pg.inner_text('#mv');say=lambda pg:pg.inner_text('#sy');S="document.getElementById('mv').textContent.replace(/\\d+\\./g,' ').trim().split(/\\s+/).filter(Boolean)"
    wait=lambda pg,n:pg.wait_for_function("n=>"+S+".length>=n",arg=n,timeout=30000)
    sides=[]
    for i in range(10):cx=await ctx();pg=await page(cx);sides.append('Black' if pg.me else 'White');await cx.close()
    print('1 you are:',' '.join(sides))
    cx=await ctx(1);pg=await page(cx);await pg.wait_for_timeout(150);print('2 as Black, at once:',await st(pg),'| moves',repr(await mv(pg)));await wait(pg,1);await pg.wait_for_timeout(400);print('  he starts:',await mv(pg),'|',await st(pg),'| says:',await say(pg));await pg.screenshot(path='c1.png')
    await tap(pg,'c7');await tap(pg,'c5');await pg.wait_for_timeout(150);print('  c5:',await say(pg));await wait(pg,3);await tap(pg,'d7');await tap(pg,'d6');await wait(pg,5);await tap(pg,'h7');await tap(pg,'h5');await pg.wait_for_timeout(300);await tap(pg,'g8');await tap(pg,'f6');await pg.wait_for_timeout(200);print('  pre-move as Black:',await st(pg));await pg.screenshot(path='c2.png');await wait(pg,8);await pg.wait_for_timeout(200);print('  ',await mv(pg),'|',await st(pg))
    a=await mv(pg);await pg.reload();await pg.wait_for_function("document.getElementById('lo').hidden",timeout=60000);await pg.wait_for_timeout(300);b_=await mv(pg);print('3 refreshed while he was thinking: same game',b_.startswith(a),'| still Black',await pg.evaluate('fischer.lab().me')==1,'|',await st(pg),'| says:',await say(pg));await wait(pg,9);print('  he goes on:',await mv(pg))
    await pg.close();pg=await page(cx);await pg.wait_for_timeout(300);print('  closed and opened again:',await mv(pg),'|',await st(pg),'| says:',await say(pg))
    await pg.tap('#hd');await pg.wait_for_timeout(200);print('4 tapped Bobby:',(await pg.inner_text('#go')).replace('\n',' / '));await pg.screenshot(path='c3.png');await pg.tap('#gl');await pg.wait_for_timeout(200);print('  keep playing:',len(await mv(pg))>10,'| card gone',not await pg.is_visible('#go'));await pg.tap('#gu');await pg.tap('#gb');await pg.wait_for_timeout(1800);print('  resigned:',(await pg.inner_text('#go')).replace('\n',' / '),'| still there:',len(await mv(pg))>10,'| saved game:',await pg.evaluate("localStorage.getItem('fischer-game')"));await pg.tap('#gb');await pg.wait_for_timeout(300);print('  play again:',repr(await mv(pg)),await st(pg),'| says:',await say(pg),'| saved game:',await pg.evaluate("localStorage.getItem('fischer-game')"));await cx.close()
    cx=await ctx(0);await cx.add_init_script("if(!sessionStorage.x){sessionStorage.x=1;localStorage.setItem('fischer-game',JSON.stringify({me:0,moves:['f2f3','e7e5']}))}");pg=await page(cx);print('5 saved game as White:',await mv(pg),'|',await st(pg));await tap(pg,'g2');await tap(pg,'g4');await wait(pg,4);await pg.wait_for_timeout(1700);print('  mated:',await st(pg),'| card',(await pg.inner_text('#go')).replace('\n',' / '),'| saved:',await pg.evaluate("localStorage.getItem('fischer-game')"));await pg.reload();await pg.wait_for_function("document.getElementById('lo').hidden",timeout=60000);print('  refreshed after the end:',repr(await mv(pg)),await st(pg))
    print('manifest',await pg.evaluate("fetch('manifest.webmanifest').then(r=>r.json()).then(j=>[j.name,j.display,j.icons.length])"),'errors',errs);await br.close()
asyncio.run(main())
