import asyncio,time,json,subprocess,sys
from playwright.async_api import async_playwright
U='http://127.0.0.1:8123/'
async def main():
  async with async_playwright() as p:
    br=await p.chromium.launch();cx=await br.new_context(viewport={'width':393,'height':852},device_scale_factor=2,has_touch=True,is_mobile=True);errs=[]
    async def fresh(moves=None):
        pg=await cx.new_page();await pg.add_init_script('window.fischerSide=0');pg.on('pageerror',lambda e:errs.append(str(e)[:300]))
        if moves:await pg.add_init_script('window.claude={hot:{data:{moves:%s},snapshot(){}}}'%json.dumps(moves))
        await pg.goto(U);await pg.wait_for_function("document.getElementById('lo').hidden",timeout=60000);b=await pg.locator('#sq').bounding_box();c=b['width']/8;pg.xy=lambda s:(b['x']+c*(ord(s[0])-97)+c/2,b['y']+c*(8-int(s[1]))+c/2);return pg
    tap=lambda pg,s:pg.touchscreen.tap(*pg.xy(s))
    async def drag(pg,a,b,hold=False):
        x,y=pg.xy(a);X,Y=pg.xy(b);await pg.mouse.move(x,y);await pg.mouse.down();await pg.mouse.move((x+X)/2,(y+Y)/2,steps=3);await pg.mouse.move(X,Y,steps=3)
        if not hold:await pg.mouse.up()
    st=lambda pg:pg.inner_text('#st');mv=lambda pg:pg.inner_text('#mv');red=lambda pg:pg.evaluate("[...document.querySelectorAll('#sq .pm')].map(e=>{const i=[...e.parentNode.children].indexOf(e);return 'abcdefgh'[i%8]+(8-(i>>3))}).join(' ')")
    at=lambda pg,s:pg.evaluate("s=>{const f=s.charCodeAt(0)-97,r=8-s[1],e=[...document.querySelectorAll('#pc .p')].find(e=>Math.abs(parseFloat(e.style.left)-f*12.5)<1&&Math.abs(parseFloat(e.style.top)-r*12.5)<1);if(!e)return '';for(const k in window.SPRK||{})if(0)k;return e.querySelector('.pi').src.length+''}",s)
    plies=lambda pg:pg.evaluate("document.getElementById('mv').textContent.replace(/\\d+\\./g,' ').trim().split(/\\s+/).filter(Boolean).length")
    wait=lambda pg,n:pg.wait_for_function("n=>document.getElementById('mv').textContent.replace(/\\d+\\./g,' ').trim().split(/\\s+/).filter(Boolean).length>=n",arg=n,timeout=30000)
    # 1. a pre-move by tapping, out of his book so that he thinks for three seconds
    pg=await fresh();await tap(pg,'h2');await tap(pg,'h4');await pg.wait_for_timeout(500);print('1 after h4:',await mv(pg),'|',await st(pg))
    await wait(pg,2);await tap(pg,'a2');await tap(pg,'a4');await pg.wait_for_timeout(300);s1=await st(pg)
    await tap(pg,'b1');await pg.wait_for_timeout(100);await pg.screenshot(path='pre_sel.png');await tap(pg,'c3');await pg.wait_for_timeout(200);print('  lined up b1c3:',await st(pg),'| red:',await red(pg),'| moves so far',await plies(pg));await pg.screenshot(path='pre1.png')
    await wait(pg,5);print('  played by itself:',await mv(pg),'|',await st(pg),'| red:',repr(await red(pg)))
    # 2. three at once by dragging
    await wait(pg,6);await tap(pg,'h4');await tap(pg,'h5');await pg.wait_for_timeout(250);await drag(pg,'g2','g3');await drag(pg,'f1','g2');await drag(pg,'g1','f3');print('2 three lined up:',await st(pg),'| red:',await red(pg));await pg.screenshot(path='pre3.png')
    n=await plies(pg);t=time.time()
    try:
        await wait(pg,n+6);print('  after all:',await mv(pg),'| %.1fs'%(time.time()-t),'|',await st(pg))
    except Exception:print('  stopped at:',await mv(pg),'|',await st(pg),'| red',repr(await red(pg)))
    await pg.close()
    # 3. cancel by tapping an empty square; 4. an illegal one is dropped
    pg=await fresh();await tap(pg,'h2');await tap(pg,'h4');await wait(pg,2);await tap(pg,'a2');await tap(pg,'a4');await pg.wait_for_timeout(250);await tap(pg,'e2');await tap(pg,'e4');a=await st(pg);await tap(pg,'d5');print('3 lined up:',a,'| after tapping an empty square:',await st(pg),'| red:',repr(await red(pg)));await wait(pg,4);await pg.wait_for_timeout(600);print('  he moved, mine stayed cancelled:',await mv(pg),'|',await st(pg))
    await tap(pg,'b2');await tap(pg,'b4');await pg.wait_for_timeout(250);await tap(pg,'a1');await tap(pg,'h8');print('4 impossible a1h8:',await st(pg),'| red:',await red(pg));n=await plies(pg);await wait(pg,n+1);await pg.wait_for_timeout(700);print('  dropped:',await mv(pg),'|',await st(pg),'| red:',repr(await red(pg)))
    # 5. holding a piece while he moves, then letting go
    await tap(pg,'c2');await tap(pg,'c3');await pg.wait_for_timeout(300);await drag(pg,'d2','d4',hold=True);n=await plies(pg);await wait(pg,n+1);await pg.wait_for_timeout(300);h=await pg.evaluate("!!document.querySelector('.p.drag')");await pg.mouse.up();await pg.wait_for_timeout(300);print('5 still in my hand after his move:',h,'| let go:',await mv(pg),'|',await st(pg));await pg.close()
    print('errors',errs);await br.close()
asyncio.run(main())
