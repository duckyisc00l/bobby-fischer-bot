# his year and his draws stay with a game that is picked up again, and nothing breaks without storage or with a damaged one
import asyncio,json
from playwright.async_api import async_playwright
U='http://127.0.0.1:8123/';W="(()=>{const w=fischer.lab().who;return [w.y,...w.d.map(x=>+x.toFixed(4))]})()"
async def main():
  async with async_playwright() as p:
    br=await p.chromium.launch();errs=[]
    async def page(cx):
        pg=await cx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)[:300]));await pg.goto(U);await pg.wait_for_function("document.getElementById('lo').hidden",timeout=60000);b=await pg.locator('#sq').bounding_box();c=b['width']/8;pg.xy=lambda s:(b['x']+c*(ord(s[0])-97)+c/2,b['y']+c*(8-int(s[1]))+c/2);return pg
    async def go(pg,u,n):await pg.touchscreen.tap(*pg.xy(u[:2]));await pg.touchscreen.tap(*pg.xy(u[2:]));await pg.wait_for_function("n=>fischer.lab().moves.length>=n",arg=n,timeout=30000)
    new=lambda init='':br.new_context(viewport={'width':393,'height':852},has_touch=True,is_mobile=True)
    cx=await new();await cx.add_init_script('window.fischerSide=0');pg=await page(cx);a=await pg.evaluate(W);await go(pg,'e2e4',2);await pg.reload();await pg.wait_for_function("document.getElementById('lo').hidden",timeout=60000);b=await pg.evaluate(W);print('refresh in the middle: same year and draws',a==b,a,'| shown',await pg.inner_text('#wy'));await go(pg,'g1f3',4)
    await pg.tap('#gu');await pg.tap('#gb');await pg.wait_for_timeout(200);c=await pg.evaluate(W);print('next game: another year',c[0]!=a[0],c,'| shown',await pg.inner_text('#wy'));await cx.close()
    for name,s in(('saved by the version before this one',"localStorage.setItem('fischer-game',JSON.stringify({me:0,moves:['e2e4','c7c5']}))"),('damaged notes',"localStorage.setItem('fischer-mix','[{\"d\":3},7');localStorage.setItem('fischer-game','{')"),('odd notes',"localStorage.setItem('fischer-mix','[{\"d\":3},7]')"),('no storage at all',"Object.defineProperty(window,'localStorage',{get(){throw new Error('no')}})")):
      cx=await new();await cx.add_init_script('window.fischerSide=0;'+("if(!sessionStorage.x){sessionStorage.x=1;%s}"%s if 'define' not in s else s));pg=await page(cx);n=await pg.evaluate('fischer.lab().moves.length');await go(pg,'g1f3' if n else 'd2d4',n+2);print(name+':',await pg.evaluate(W),'| moves',await pg.inner_text('#mv'));await cx.close()
    # only the small network: the big one refused
    cx=await new();await cx.add_init_script('window.fischerSide=0');pg=await cx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)[:300]));await pg.goto(U);await pg.wait_for_function("document.getElementById('lo').hidden",timeout=60000)
    r=await pg.evaluate("""async()=>{const {recall}=fischer.lab(),W=makeEngine();W.setFen("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1");const mv=['e2e4','c7c5','g1f3','d7d6','d2d4','c5d4','f3d4','g8f6','b1c3'];const o=[];for(const u of mv)W.make(W.fromUci(u));for(const y of [1957,1960,1963,1967,1971,1992]){fischer.lab().who={y,d:[0,0]};const P=await fischer.ask(mv),k=recall(P,4,W),n=recall(null,4,W),s=recall({b:P.m},4,W);o.push([y,'both networks',k[0][0],'none',n[0][0],'small one',s[0][0],'choices',k[1]].join(' '))}return o}""");print('after 5.Nc3 in the Sicilian:');print(*['    '+x for x in r],sep='\n');await cx.close()
    print('errors',errs);await br.close()
asyncio.run(main())
