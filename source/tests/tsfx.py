import asyncio,json
from playwright.async_api import async_playwright
U='http://127.0.0.1:8123/';PR=json.load(open('promo.json'))
HOOK="{const S=AudioContext.prototype.createBufferSource;window.PL=[];AudioContext.prototype.createBufferSource=function(){const n=S.call(this),st=n.start.bind(n),c=this;n.start=t=>{let k='?';if(n.buffer.duration<4){k=fischer.lab().sfx.last+(n.playbackRate.value<.965?' (his)':' (yours)');let p=0;for(const x of n.buffer.getChannelData(0))p=Math.max(p,Math.abs(x));PL.push(k+' '+Math.round(n.buffer.duration*1000)+'ms peak '+p.toFixed(2)+' in '+Math.max(0,(t||0)-c.currentTime).toFixed(2)+'s '+c.state)}return st(t)};return n}}"
async def main():
  async with async_playwright() as p:
    br=await p.chromium.launch(args=['--autoplay-policy=user-gesture-required']);errs=[]
    async def fresh(moves=None):
        cx=await br.new_context(viewport={'width':393,'height':852},has_touch=True,is_mobile=True);await cx.add_init_script('window.fischerSide=0;'+HOOK+(('window.claude={hot:{data:{moves:%s},snapshot(){}}}'%json.dumps(moves)) if moves else ''));pg=await cx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)[:300]));await pg.goto(U);await pg.wait_for_function("document.getElementById('lo').hidden",timeout=60000);b=await pg.locator('#sq').bounding_box();c=b['width']/8;pg.xy=lambda s:(b['x']+c*(ord(s[0])-97)+c/2,b['y']+c*(8-int(s[1]))+c/2);return pg
    tap=lambda pg,s:pg.touchscreen.tap(*pg.xy(s))
    async def case(name,moves,steps,wait=4200):
        pg=await fresh(moves)
        for a in steps:
            if a=='...':await pg.wait_for_function("!document.getElementById('st').textContent.includes('thinking')&&!document.getElementById('st').textContent.includes('re-move')",timeout=20000);await pg.wait_for_timeout(350)
            elif a=='queen':await pg.locator('#pr button').first.tap()
            else:await tap(pg,a[:2]);await pg.wait_for_timeout(60);await tap(pg,a[2:4]);await pg.wait_for_timeout(120)
        await pg.wait_for_timeout(wait);print(name,'|',(await pg.inner_text('#mv'))[-60:]);print('    ',await pg.evaluate('PL'),'music on:',await pg.evaluate("(()=>{const a=document.getElementById('a0');return !a.paused&&a.currentTime>0})()"));await pg.context.close()
    await case('first moves, music and sounds together',None,['e2e4','...','g1f3'])
    await case('castling, then a pre-move',['g2g3','d7d5','f1g2','c7c5','g1f3','b8c6'],['e1g1','a2a3'])
    await case('capture and recapture',['e2e4','d7d5'],['e4d5'])
    await case('promotion with check',PR['moves']+[PR['quiet'],'b8d7'],['a7a8','queen'],600)
    await case('checkmate',['f2f3','e7e5'],['g2g4'])
    print('errors',errs);await br.close()
asyncio.run(main())
