# plays the finished page on unseen test positions. The page gets a picker that was taught without the test games, and the game itself is taken out of its memory.
import asyncio,json,sys,time;sys.path.insert(0,'port');from final import *;from export_trees import pack
from playwright.async_api import async_playwright
N=int(sys.argv[1]);D=Data('ft/les');Q=Data('ft/lesq');tr=np.where(~D.te)[0];P=teach(D,tr,(0,1));M=dict(w=[float(x) for x in P['w']],li=D.li,a=float(P['a']),b=float(P['b']),trees=pack([t.model_to_string() for t in P['T']]))
tq=np.where(Q.te)[0];sc=choose(P,Q,tq);py={};a=0
for i in tq:n=Q.m[i,2];py[(int(Q.m[i,0]),int(Q.m[i,1]))]=Q.c[i][int(np.argmax(sc[a:a+n]))];a+=n
S={(d[0],d[1]):d for d in map(json.loads,open('study.jsonl'))};G=[x.split('|') for x in json.load(open('games2.json'))]
c=[k for k in py if k[1]>=12 and full.fav(*k) is None];np.random.RandomState(12).shuffle(c);c=[tuple(int(v) for v in x) for x in c[:N]]
JS="""async([gm,p,before])=>{const {study,MEM,engine}=fischer.lab(),START="rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",A='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_',q=c=>{const i=A.indexOf(c);return 'abcdefgh'[i&7]+((i>>3)+1)},B=window._B||(window._B=makeEngine()),all=[],own={},c=gm[3]==='b'?1:0;B.setFen(START);
 for(let i=0;i<gm[4].length;i+=2){if(B.side===c){const k=B.side+':'+B.hash;own[k]=(own[k]||0)+1}const m=B.quick(q(gm[4][i])+q(gm[4][i+1]));all.push(B.uci(m));B.make(m)}
 const mv=all.slice(0,p),count=(m,W)=>{let n=0;W.make(m);for(const r of W.legal()){W.make(r);const k=W.side+':'+W.hash,e=MEM.get(k);if(e){for(const u in e)n+=e[u].n;n-=own[k]||0}W.unmake()}W.unmake();return n},t=performance.now();
 const R=await study(engine,fischer.ask(mv),mv,before,()=>true);return [R.pick(count),R.P.big,R.S.b,Math.round(performance.now()-t),all[p]]}"""
async def main():
  async with async_playwright() as p:
    br=await p.chromium.launch();pg=await br.new_page(viewport={'width':390,'height':844});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:200]));await pg.goto('http://127.0.0.1:8123/');await pg.wait_for_function("fischer.ready==='both'",timeout=60000);await pg.evaluate("M=>{Object.assign(fischer.lab().BIGPICK,M)}",M)
    same=hit=ph=big=n=0;T=[];t0=time.time()
    for g,q in c:
        if time.time()-t0>float(sys.argv[2]):break
        b=S.get((g,q-2));before=max(x[1] for x in b[6]) if b and b[6] else None;u,bg,sf,ms,rl=await pg.evaluate(JS,[G[g],q,before]);n+=1;same+=u==py[(g,q)];hit+=u==rl;ph+=py[(g,q)]==rl;big+=bg;T.append(ms)
    print('positions',n,'| the page picks his move %.3f | my scored version %.3f on the same | same choice %.3f | big network used %d | %.1f s each'%(hit/n,ph/n,same/n,big,np.mean(T)/1000),errs);await br.close()
asyncio.run(main())
