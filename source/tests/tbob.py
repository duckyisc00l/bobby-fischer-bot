# how he behaves: every line in every year, coming late, draws, going over the game, noise
import asyncio,json,sys
from playwright.async_api import async_playwright
U='http://127.0.0.1:8123/';YEARS=[1956,1957,1958,1959,1960,1961,1962,1963,1964,1965,1966,1967,1968,1970,1971,1972,1992];ok=[]
def t(n,c,x=''):ok.append(bool(c));print('ok  ' if c else 'BAD ',n,x)
async def main():
  async with async_playwright() as p:
    br=await p.chromium.launch();errs=[]
    async def page(y=None,moves=None,side=0,w=393,rnd=None,wall='http://127.0.0.1:8125'):
      cx=await br.new_context(viewport={'width':w,'height':852},has_touch=True,is_mobile=w<700);await cx.add_init_script(("Math.random=()=>%s;"%rnd if rnd is not None else '')+"window.fischerSide=%d;window.fischerWall='%s';"%(side,wall)+("if(!sessionStorage.x){sessionStorage.x=1;localStorage.setItem('fischer-game',JSON.stringify({me:%d,moves:%s,who:{y:%d,d:[.1,.1]}}))}"%(side,json.dumps(moves),y) if moves else ''))
      pg=await cx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)[:300]));await pg.goto(U);await pg.wait_for_function("document.getElementById('lo').hidden",timeout=60000);b=await pg.locator('#sq').bounding_box();c=b['width']/8;pg.xy=lambda s:(b['x']+c*((7-(ord(s[0])-97)) if side else ord(s[0])-97)+c/2,b['y']+c*((int(s[1])-1) if side else 8-int(s[1]))+c/2);pg.cx=cx;return pg
    async def mv(pg,u):await pg.evaluate('scrollTo(0,0)');await pg.touchscreen.tap(*pg.xy(u[:2]));await pg.touchscreen.tap(*pg.xy(u[2:4]))
    T=lambda pg,i:pg.inner_text('#'+i)
    # A. every line, every year, every width
    for w in(320,393,1000):
      pg=await page(1961,['e2e4','c7c5'],w=w)
      r=await pg.evaluate("""Y=>{const L=fischer.lab(),{LINES,say}=L,sy=document.getElementById('sy'),b=document.getElementById('say'),W=document.getElementById('hd').clientWidth,D={opp:'Jose Alvarez del Monte',yr:1960,at:'38… Nbxd7',better:'Rfxe8'};let n=0,bad=[],small=[],empty=[],q=0;
        for(const k in LINES){const K=LINES[k];for(const l of K){const y=Array.isArray(l)?Math.max(1956,Math.min(l[1],1992)):1961;L.who={y,d:[0,0]};LINES[k]=[l];if(!say(k,99,D)&&k!=='start')bad.push('not said: '+(l[0].t||l));LINES[k]=K;n++;if(sy.querySelector('small'))q++;const z=parseFloat(sy.style.fontSize)/W;if(sy.offsetHeight>b.clientHeight||sy.scrollWidth>b.clientWidth)bad.push(sy.textContent);if(z<.036)small.push(sy.textContent+' '+z.toFixed(3));if(/undefined|\\{/.test(sy.textContent))bad.push(sy.textContent)}}
        for(const y of Y){L.who={y,d:[0,0]};for(const k in LINES){const a=LINES[k].map(x=>Array.isArray(x)?x:[x,0,9999]).filter(x=>y>=x[1]&&y<=x[2]);if(!a.length)empty.push(k+' '+y)}}
        return {n,q,bad,small,empty}}""",YEARS)
      em={}
      for x in r['empty']:k,y=x.split();em.setdefault(k,[]).append(int(y))
      t('%d px wide: %d lines, %d of them his own words'%(w,r['n'],r['q']),not r['bad'],r['bad'][:4]);print('     smallest type:',r['small'][:4]);await pg.cx.close()
      if w==393:print('     nothing to say in some years:',{k:(len(v),v[:3]) for k,v in em.items()});must=set(em)-{'hello','late','caro','alekhine','gambit','start','story'};t('always something to say where he must',not must,must)
    # B. late in Reykjavik
    pg=await page(rnd=None);await pg.evaluate("()=>{const L=fischer.lab();L.who={y:1972,d:[.1,.1]};const r=Math.random;Math.random=()=>.3;L.comeLate();Math.random=r}")
    t('late: gone, nothing said',await pg.evaluate("document.getElementById('hd').classList.contains('gone')&&!document.getElementById('sy').textContent"));await mv(pg,'d2d4');await pg.wait_for_timeout(1500);n=await pg.evaluate('fischer.lab().moves.length');t('  you move, he does not',n==1,await T(pg,'st'));await pg.wait_for_function("fischer.lab().moves.length===2",timeout=20000);t('  he arrives and moves',True,(await T(pg,'sy')).replace('\n',' / '));t('  there he is',not await pg.evaluate("document.getElementById('hd').classList.contains('gone')"));await pg.cx.close()
    # C. your draw offers
    pg=await page(1966,['e2e4','c7c5']);await pg.tap('#gu');await pg.tap('#gd');a=await T(pg,'st');await pg.wait_for_timeout(3000);t('offer on move 2 in 1966: refused',await pg.evaluate("!fischer.lab().over"),a+' -> '+await T(pg,'sy')+' | '+await T(pg,'st'));await pg.tap('#gu');await pg.tap('#gd');await pg.wait_for_timeout(400);t('  asked again',await T(pg,'sy')=='You just asked me that.',await T(pg,'sy'))
    r=await pg.evaluate("""()=>{const L=fischer.lab(),o={},n0=L.moves.length;const f=(y,n,e)=>{L.who={y,d:[0,0]};while(L.moves.length<n)L.moves.push('a1a1');L.moves.length=n;let c=0;for(let i=0;i<4000;i++)c+=L.agrees(e);return (c/40).toFixed(0)+'%'};
      for(const [y,n,e] of [[1960,24,0],[1960,60,0],[1960,100,0],[1966,24,0],[1966,44,0],[1966,60,0],[1966,100,0],[1966,130,10],[1966,100,60],[1966,100,120],[1966,100,-100],[1966,60,-300],[1966,12,-300]])o[y+' move '+n/2+' '+(e>0?'+':'')+e]=f(y,n,e);L.moves.length=n0;return o}""");print('     he says yes to an offer:',r);await pg.cx.close()
    # D. his own offers, in a level ending from one of his real draws; your next move turns it down
    L=json.load(open('level.json'));E=L['moves'];side=1 if L['he']=='w' else 0;legal=lambda pg:pg.evaluate("fischer.lab().E.legal().map(m=>fischer.lab().E.uci(m))")
    pg=await page(1964,E,side=side,rnd=.004);of=False
    for k in range(6):
      u=L['next'][0] if k==0 else await pg.evaluate("(()=>{const h=fischer.lab().hint;return h&&h.k===fischer.lab().moves.length?h.u:null})()")
      if k and not u:await pg.wait_for_timeout(2500);await pg.evaluate("fischer.lab().engine.cancel()");await pg.wait_for_timeout(300);u=await pg.evaluate("fischer.lab().hint.u")
      n=await pg.evaluate('fischer.lab().moves.length');await mv(pg,u);await pg.wait_for_function("n=>fischer.lab().moves.length>=n",arg=n+2,timeout=40000);await pg.wait_for_timeout(200);of=await pg.evaluate('fischer.lab().offered');print('     you',u,'he',await pg.evaluate("fischer.lab().moves.at(-1)"),'stands at',await pg.evaluate("fischer.last&&Math.max(...fischer.last.S.L.map(x=>x[1]))"),'|',await T(pg,'st'),'|',(await T(pg,'sy')).replace('\n',' / '))
      if of:break
    t('he offers a draw in a level ending',of)
    if of:
      await mv(pg,[z for z in await legal(pg) if len(z)==4][0]);await pg.wait_for_timeout(100);t('  playing on turns it down',not await pg.evaluate('fischer.lab().offered') and not await pg.is_visible('#ad'));await pg.wait_for_function("!fischer.lab().busy",timeout=40000);await pg.evaluate("()=>{fischer.lab().offered=true}");await pg.evaluate('scrollTo(0,0)');await pg.tap('#ad');await pg.wait_for_timeout(2300);t('  accepting ends the game',await pg.evaluate('fischer.lab().over'),(await T(pg,'go')).replace('\n',' / ')+' | '+(await T(pg,'sy')).replace('\n',' / ')+' | '+await T(pg,'wm'))
    await pg.cx.close()
    # E. a blunder, then you resign: he goes over it with you
    pg=await page(1961,['e2e4','c7c5','g1f3','d7d6','d2d4','c5d4','f3d4','g8f6','b1c3','a7a6']);await mv(pg,'f1c4');await pg.wait_for_function("fischer.lab().moves.length>=12",timeout=30000);await pg.wait_for_timeout(3500);await mv(pg,'d1g4');await pg.wait_for_function("fischer.lab().moves.length>=14",timeout=40000);print('     after the blunder he plays',await pg.evaluate("fischer.lab().moves.at(-1)"),'and says',(await T(pg,'sy')).replace('\n',' / '));await pg.wait_for_timeout(300)
    await pg.tap('#gu');await pg.wait_for_timeout(200);c=(await T(pg,'go')).replace('\n',' / ');await pg.tap('#gb');await pg.wait_for_timeout(1900);t('you resign: the game ends, nothing restarts',await pg.evaluate('fischer.lab().over'),c+' -> '+(await T(pg,'go')).replace('\n',' / ')+' | '+(await T(pg,'sy')).replace('\n',' / ')+' | '+await T(pg,'wm'));t('  he offers to go over it',await T(pg,'gl')=='Go over it with him');await pg.tap('#gl');await pg.wait_for_timeout(500);t('  he shows the mistake',await pg.locator('.no').count()==2 and await pg.locator('.yes').count()==2,await T(pg,'st')+' | '+await T(pg,'sy'));await pg.screenshot(path='b_over.png');await pg.tap('#ag');await pg.wait_for_timeout(300);t('  then a new game',not await pg.evaluate('fischer.lab().over') and await pg.locator('.no').count()==0);await pg.cx.close()
    pg=await page(1961,['e2e4','c7c5']);await pg.tap('#gu');await pg.tap('#gb');await pg.wait_for_timeout(300);t('resigning after two moves just starts again',await pg.evaluate('!fischer.lab().over&&fischer.lab().moves.length===0'));await pg.cx.close()
    # F. noise while he thinks
    pg=await page(1972,['e2e4','c7c5','g1h3','a7a6']);await mv(pg,'a2a3');
    for _ in range(9):await pg.touchscreen.tap(*pg.xy('e5'));await pg.wait_for_timeout(40)
    x=(await T(pg,'sy')).replace('\n',' / ');t('noise while he thinks',any(k in x.lower() for k in('noise','quiet')),x);await pg.cx.close()
    print('errors',errs);print('ALL OK' if all(ok) and not errs else 'PROBLEMS',len(ok));await br.close()
asyncio.run(main())
