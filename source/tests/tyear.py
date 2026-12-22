# does the page choose among his remembered moves exactly like the scored version? and is every game a fresh mix?
import asyncio,json,collections,numpy as np
from playwright.async_api import async_playwright
from final3 import *
def cases():
    U={}
    for k,(g,p) in enumerate(KEYS):U[(g,p)]=real[k]
    out=[];rs=np.random.RandomState(3)
    for k,(g,p) in enumerate(KEYS):
        L=[(q,u) for q,u in P2[key(g,p)] if q!=g]
        if not L:continue
        nets=dict(zip(LM[k],B[k]));h=p//2;mv=sorted({u for _,u in L});w=np.bincount([mv.index(u) for _,u in L],np.exp(-np.abs(Y[[q for q,_ in L]]-Y[g])/2.5),len(mv));d=[float(x) for x in rs.rand(2)]
        if h<2:
            o=sorted(range(len(mv)),key=lambda i:-w[i]);c=np.cumsum(w[o]);t=d[h]*w.sum();want=mv[o[min(int(np.searchsorted(c,t,side='right')),len(o)-1)]];tie=len({round(float(x),9) for x in w})<len(w)
        else:want=mv[int(np.argmax(w+np.array([nets.get(u,0) for u in mv])))];tie=False
        out.append(dict(g=g,p=p,mv=full.meta[g][4][:2*p],y=int(Y[g]),d=d,b={u:float(nets.get(u,0)) for u in mv},want=want,tie=tie))
    return out
async def main():
  C=cases()
  async with async_playwright() as p:
    br=await p.chromium.launch();cx=await br.new_context(viewport={'width':393,'height':852});await cx.add_init_script('window.fischerSide=0');pg=await cx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:200]));await pg.goto('http://127.0.0.1:8123/');await pg.wait_for_timeout(1500)
    r=await pg.evaluate("""C=>{const {recall}=fischer.lab(),W=makeEngine(),A='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_';let bad=[],ties=0,n=0;
      for(const c of C){W.setFen("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1");const mv=c.mv;for(let i=0;i<c.p;i++){const f=A.indexOf(mv[2*i]),t=A.indexOf(mv[2*i+1]),s=x=>String.fromCharCode(97+(x&7))+((x>>3)+1);W.make(W.fromUci(s(f)+s(t))||W.fromUci(s(f)+s(t)+'q'))}
       fischer.lab().who={y:c.y,d:c.d};const x=recall({b:c.b},c.p>>1,W,c.g);n++;if(!x||x[0][0]!==c.want){if(c.tie)ties++;else bad.push([c.g,c.p,c.want,x&&x[0][0]])}}
      return {n,ties,bad:bad.length,show:bad.slice(0,8)}}""",C);print('remembered decisions',r['n'],'| page and score differ in',r['bad'],r['show'],'| equal weights, other order:',r['ties'])
    # what a hundred new games would look like: years, and his first moves
    q=await pg.evaluate("""()=>{const o=[];localStorage.removeItem('fischer-mix');for(let i=0;i<120;i++){fischer.lab().newWho();o.push(JSON.parse(JSON.stringify(fischer.lab().who)))}return {o,mix:localStorage.getItem('fischer-mix')}}""")
    ys=[x['y'] for x in q['o']];print('120 new games: years',sorted(collections.Counter(ys).items()),'| same year within 8 games:',sum(y in ys[max(0,i-8):i] for i,y in enumerate(ys)),'| kept for next time',q['mix'][:120]);d=np.array([x['d'] for x in q['o']]);print('draws spread: first',np.histogram(d[:,0],5,(0,1))[0],'second',np.histogram(d[:,1],5,(0,1))[0],'| errors',errs);await br.close()
asyncio.run(main())
