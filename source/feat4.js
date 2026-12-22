// What the final choice looks at, for every candidate move. The same code teaches the chooser and runs on the website.
// S.g: a glance at all legal moves [[move,score]..] best first. S.h: the long look [[depth,move,score]..]. S.b: its best move.
// S.L: the comparison [[move,score,depth,score one step earlier]..]. S.d: evaluation when he last chose (or null).
// P.b, P.m: how likely a grandmaster (big network) and an ordinary strong player (Maia-3) are to play each legal move.
// steer(m): how many positions from his real games could come next.
const F4=['loss','lossw','rank','deepbest','trend','gloss','grank','led','ledfirst','ledlast','margin','bl','br','bd','bm','ml','mr','md','style','eval','abseval','ply','phase','legal','entropy','bmax','close','agree','favloss','pbest','evald','piece','cap','check','recap','same','castle','promo','fromatt','toatt','defended','hang','kdist','fwd','repeat','clock','incheck','steer','black','exploss'];
function candidates4(S,P){const c=S.L.map(x=>x[0]),o=Object.keys(P.b).sort((x,y)=>P.b[y]-P.b[x]);for(let i=0;i<Math.min(4,o.length);i++)if((i<2||P.b[o[i]]>=.02)&&!c.includes(o[i]))c.push(o[i]);return c}
function rows4(E,S,P,W,moves,seen,steer){
 const C=candidates4(S,P),n=moves.length,sqo=u=>E.sqOf(u.charCodeAt(0)-97,+u[1]-1),last=n?sqo(moves[n-1].slice(2)):0,own=n>1?sqo(moves[n-2].slice(2)):0;
 const wp=x=>1/(1+Math.exp(-x/150)),clip=(x,a,b)=>Math.max(a,Math.min(b,x)),L={},gl={},gr={};S.L.forEach(x=>L[x[0]]=x);S.g.forEach((x,i)=>{gl[x[0]]=x[1];gr[x[0]]=i});
 const ord=S.L.slice().sort((a,b)=>b[1]-a[1]),best=ord.length?ord[0][1]:0,sec=ord.length>1?ord[1][1]:best-300,rk={};ord.forEach((x,i)=>rk[x[0]]=i);const g0=S.g.length?S.g[0][1]:0;
 const rank=p=>{const o=Object.keys(p).sort((a,b)=>p[b]-p[a]),r={};o.forEach((u,i)=>r[u]=i);return [o,r]},[bo,br]=rank(P.b),[mo,mr]=rank(P.m),fav=bo[0],b1=P.b[fav],b2=bo.length>1?P.b[bo[1]]:0,mm=Math.log(P.m[mo[0]]+.002);
 let ent=0;for(const u in P.b){const q=P.b[u];if(q>1e-9)ent-=q*Math.log(q)}
 const H=S.h.filter(x=>x[0]>=7),led={},f1={},l1={};for(const x of H){led[x[1]]=(led[x[1]]||0)+1;if(!f1[x[1]])f1[x[1]]=x[0];l1[x[1]]=x[0]}
 const cnt=E.counts();let ph=0;for(const k in cnt){const q=k&7;ph+=cnt[k]*(q===2||q===3?1:q===4?2:q===5?4:0)}
 const loss=u=>L[u]?best-L[u][1]:gl[u]!==undefined?Math.max(best-Math.max(gl[u]+best-g0,-3000),30):600;let ex=0;for(const u of C)ex+=(P.b[u]||0)*Math.min(loss(u),500)/100;
 const close=ord.filter(x=>best-x[1]<=25).length,nl=bo.length,chk=E.inCheck()?1:0,X=[];
 for(const u of C){const m=E.fromUci(u),x=L[u],l=loss(u),pb=P.b[u]||0,pm=P.m[u]||0;let st=0;const has={};for(const [k,v] of moveFeats(E,m,Math.max(l,0),best,rk[u]===undefined?5:rk[u],last,own)){if(k>=8)st+=W[k]*v;has[k]=v}
  const [ff,fr]=E.sqFR(m&127),[tf,tr]=E.sqFR((m>>7)&127),pc=E.pieceAt(ff,fr).toLowerCase(),cp=E.pieceAt(tf,tr),ep=(m>>17)&1;let kd=0,fw=0;for(let i=0;i<6;i++){if(has[68+i]!==undefined)kd=has[68+i];if(has[74+i]!==undefined)fw=has[74+i]}
  let fa=0,ta=0;for(let i=0;i<6;i++){if(has[83+i])fa=1;if(has[89+i])ta=1}E.make(m);const rep=seen.includes(E.hash)?1:0;E.unmake();
  X.push([Math.min(l,500)/100,x?wp(best)-wp(x[1]):1,x?rk[u]:9,u===S.b?1:0,x?clip(x[1]-x[3],-100,100)/100:0,gl[u]===undefined?6:Math.min(g0-gl[u],500)/100,gr[u]===undefined?40:gr[u],H.length?(led[u]||0)/H.length:0,f1[u]||31,l1[u]||0,x?clip(x[1]-(rk[u]===0?sec:best),-500,500)/100:-6,
   Math.log(pb+.0005),br[u]===undefined?60:br[u],Math.log(pb+.0005)-Math.log(b1+.0005),u===fav?pb-b2:pb-b1,Math.log(pm+.002),mr[u]===undefined?60:mr[u],Math.log(pm+.002)-mm,st,clip(best,-1000,1000)/100,Math.min(Math.abs(best),1000)/100,n,ph,nl,ent,b1,close,fav===S.b?1:0,Math.min(loss(fav),500)/100,P.b[S.b]||0,S.d===null||S.d===undefined?0:clip(best-S.d,-500,500)/100,
   'pnbrqk'.indexOf(pc),ep?0:cp?'pnbrqk'.indexOf(cp.toLowerCase()):-1,has[95]?1:0,has[80]?1:0,has[81]?1:0,has[82]?1:0,u[4]?1:0,fa,ta,has[97]?1:0,has[96]?1:0,kd,fw,rep,E.half,chk,Math.log(1+steer(m)),E.side,ex])}
 return [C,X]}
