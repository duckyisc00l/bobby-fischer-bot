# whole games in the real page: what he says and how long he takes. The visitor is the page's own small engine with some blunders
import asyncio,json,random,sys,time
from playwright.async_api import async_playwright
YEARS=[int(y) for y in sys.argv[1].split(',')];N=int(sys.argv[2]);BL=float(sys.argv[3]) if len(sys.argv)>3 else .12;NEXT=open('tsite.py').read().split('NEXT="')[1].split('"\nasync')[0].replace('\\\\','\\')
async def main():
  async with async_playwright() as p:
    br=await p.chromium.launch();errs=[];W=[]
    for q,y in enumerate(YEARS):
      rs=random.Random(q+7);side=q%2;cx=await br.new_context(viewport={'width':393,'height':852});await cx.add_init_script("window.fischerSide=%d;if(!sessionStorage.x){sessionStorage.x=1;localStorage.setItem('fischer-game',JSON.stringify({me:%d,moves:%s,who:{y:%d,d:[%f,%f]}}))}"%(side,side,json.dumps(['e2e4'] if side else ['e2e4','c7c5']),y,rs.random(),rs.random()));pg=await cx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)[:300]));await pg.goto('http://127.0.0.1:8123/');await pg.wait_for_function("document.getElementById('lo').hidden",timeout=60000)
      b=await pg.locator('#sq').bounding_box();c=b['width']/8;xy=lambda s:(b['x']+c*((7-(ord(s[0])-97)) if side else ord(s[0])-97)+c/2,b['y']+c*((int(s[1])-1) if side else 8-int(s[1]))+c/2);print('====',y,'you are','Black' if side else 'White');said=''
      for k in range(N):
        L=await pg.evaluate("fischer.lab().over?[]:fischer.lab().E.legal().map(m=>fischer.lab().E.uci(m))")
        if not L:break
        m=rs.choice(L) if rs.random()<BL else await pg.evaluate(NEXT.replace('THINK','200'));await pg.wait_for_timeout(700)
        if await pg.evaluate('fischer.lab().offered'):print('      he offers a draw; you play on')
        n=await pg.evaluate('fischer.lab().moves.length');t=time.time();await pg.mouse.click(*xy(m[:2]));await pg.mouse.click(*xy(m[2:4]))
        if len(m)>4:await pg.click('#pr button[data-k="q"]')
        await pg.wait_for_function("n=>fischer.lab().over||fischer.lab().moves.length>=n",arg=n+2,timeout=60000);w=time.time()-t;W.append(w);await pg.wait_for_timeout(150);s=(await pg.inner_text('#sy')).replace('\n',' / ');mv=await pg.evaluate("fischer.lab().moves.slice(-2).join(' ')");e=await pg.evaluate("fischer.last&&fischer.lab().moves.length>10?Math.max(...fischer.last.S.L.map(x=>x[1])):null")
        print('%3d %-12s %4.1f s %6s %s'%(n//2+1,mv,w,e,'' if s==said else '  « '+s));said=s
      await pg.wait_for_timeout(1500);print('     end:',await pg.inner_text('#st'),'|',(await pg.inner_text('#sy')).replace('\n',' / '),'|',(await pg.inner_text('#go')).replace('\n',' / '));await cx.close()
    W.sort();print('waits: average %.1f s, median %.1f, one in ten over %.1f, longest %.1f'%(sum(W)/len(W),W[len(W)//2],W[int(len(W)*.9)],W[-1]),'| errors',errs);await br.close()
asyncio.run(main())
