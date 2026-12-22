import asyncio,time,json
from playwright.async_api import async_playwright
U='http://127.0.0.1:8123/';PR=json.load(open('promo.json'))
async def main():
  async with async_playwright() as p:
    br=await p.chromium.launch();cx=await br.new_context(viewport={'width':393,'height':852},device_scale_factor=2,has_touch=True,is_mobile=True);errs=[]
    async def fresh(moves=None):
        pg=await cx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)[:300]))
        if moves:await pg.add_init_script('window.claude={hot:{data:{moves:%s},snapshot(){}}}'%json.dumps(moves))
        await pg.goto(U);await pg.wait_for_function("document.getElementById('lo').hidden",timeout=60000);b=await pg.locator('#sq').bounding_box();c=b['width']/8;pg.xy=lambda s:(b['x']+c*(ord(s[0])-97)+c/2,b['y']+c*(8-int(s[1]))+c/2);return pg
    tap=lambda pg,s:pg.touchscreen.tap(*pg.xy(s))
    async def drag(pg,a,b,hold=False):
        x,y=pg.xy(a);X,Y=pg.xy(b);await pg.mouse.move(x,y);await pg.mouse.down();await pg.mouse.move((x+X)/2,(y+Y)/2,steps=3);await pg.mouse.move(X,Y,steps=3)
        if not hold:await pg.mouse.up()
    st=lambda pg:pg.inner_text('#st');mv=lambda pg:pg.inner_text('#mv');S="document.getElementById('mv').textContent.replace(/\\d+\\./g,' ').trim().split(/\\s+/).filter(Boolean)"
    plies=lambda pg:pg.evaluate(S+'.length');last=lambda pg:pg.evaluate(S+'.slice(-3).join(" ")');wait=lambda pg,n:pg.wait_for_function("n=>"+S+".length>=n",arg=n,timeout=30000);red=lambda pg:pg.evaluate("document.querySelectorAll('#sq .pm').length")
    bub=lambda pg:pg.inner_text('#sy')
    async def case(name,moves,first,pre,by='tap'):
        pg=await fresh(moves);n=await plies(pg);await tap(pg,first[:2]);await tap(pg,first[2:4]);await pg.wait_for_timeout(300)
        if by=='tap':await tap(pg,pre[0]);await tap(pg,pre[1])
        else:await drag(pg,*pre)
        await pg.wait_for_timeout(150);a=(await st(pg),await red(pg));await wait(pg,n+2);await pg.wait_for_timeout(900);print('%-34s'%name,'lined up:',a,'| then:',await last(pg),'| red left',await red(pg),'| he says:',await bub(pg));await pg.close()
    await case('promotion',PR['moves'],PR['quiet'],PR['pre'])
    await case('castling',['g2g3','d7d5','f1g2','c7c5','g1f3','b8c6'],'a2a3',['e1','g1'])
    await case('taking back on my own pawn',['e2e4','d7d5','b1c3','g8f6'],'h2h3',['c3','e4'],'drag')
    await case('blocked rook',['e2e4','e7e5'],'h2h3',['a1','a6'])
    await case('a pinned or impossible knight',['h2h4','e7e5','a2a4','d7d5'],'h4h5',['b1','d2'],'drag')
    # he takes the piece in my hand; mate with a pre-move waiting
    pg=await fresh(['f2f3','e7e5']);await tap(pg,'g2');await tap(pg,'g4');await pg.wait_for_timeout(200);await tap(pg,'a2');await tap(pg,'a3');await tap(pg,'b2');await tap(pg,'b3');print('mate with two waiting: lined up',await st(pg));await wait(pg,4);await pg.wait_for_timeout(1800);print('  ',await mv(pg),'|',await st(pg),'| red',await red(pg),'| he says:',await bub(pg),'| card:',(await pg.inner_text('#go')).replace('\n',' / '));await pg.tap('#gb');await pg.wait_for_timeout(400);print('   new game:',repr(await mv(pg)),await st(pg),'| he says:',await bub(pg));await pg.close()
    print('errors',errs);await br.close()
asyncio.run(main())
