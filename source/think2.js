let losing=0,H3=null,h3key='';
function botMove(){
 if(over)return;busy=true;status();
 const id=++reqId,t0=Date.now(),key=moves.join(' ');let got=false;const live=()=>!got&&id===reqId;
 const done=(u,nt)=>{if(!live())return;got=true;setTimeout(()=>{if(id!==reqId)return;busy=false;note=nt||'';play(E.fromUci(u)||E.legal()[0]);ponder()},Math.max(0,300-(Date.now()-t0)))};
 const bk=recall();
 if(bk){const g=bk[1].g.slice().sort((a,b)=>b[0]-a[0])[0];
  done(bk[0],'Real Fischer move: he played this against '+g[1]+' in '+g[2]+(bk[1].n>1?' ('+bk[1].n+' games)':'')+'.');return}
 const one=E.legal().length===1,pos='position startpos moves '+key;let H=null;
 const small=()=>{H=human();return H};
 const backup=()=>{if(!live())return;let u='';try{const W=makeEngine();W.setFen(START);for(const x of moves)W.make(W.fromUci(x));u=W.think(500).uci}catch(e){}done(u)};
 // One long look for the best move, then a look at alternatives Fischer might have preferred.
 // Obvious moves are cut short; if he keeps changing his mind he takes longer.
 const ask=async(e,a,b)=>{e.cancel();let best='',since=0,flips=0,depth=0;
  const watch=(d,u)=>{if(d<=depth)return;depth=d;const t=Date.now()-t0;if(u!==best){if(best&&d>9)flips+=t>a*.4?2:1;best=u;since=d}
   if(b>400&&H&&t>450&&d>=13&&d-since>=6&&(H[u]||0)>.8)e.hurry()};
  let r=await e.search([pos,'setoption name MultiPV value 1'],one?40:a,watch);if(!live()||!r)return;if(one||!r[0]){done(r[0]);return}
  const easy=b>400&&H&&(H[r[0]]||0)>.8&&Date.now()-t0<a*.7;
  if(b>400&&!easy&&flips>=2){r=await e.search(['setoption name MultiPV value 1'],Math.round(a*.7));if(!live()||!r)return}
  const q=await e.search(['setoption name MultiPV value 4'],easy?150:b);if(!live())return;if(!H)small();
  const top=q&&q[1].length?Math.max(...q[1].map(x=>x[1])):0;losing=top<=-700&&moves.length>=20?losing+1:0;
  if(losing>=3){got=true;resign();return}
  let f='';try{f=chooseFischer(E,r[0],q?q[1]:[],STYLE,H.big?MIX3:MIX,moves,H,steer)}catch(err){}done(f||r[0])};
 const inPage=()=>{if(!live())return;try{ask(local(),455,196)}catch(e){pageSF=null;backup();return}setTimeout(()=>{if(live()){pageSF=null;backup()}},4000)};
 if(bg&&bg.ready){ask(bg,2100,900);bigHuman().then(h=>{if(!live())return;if(h)H=h;else small()});setTimeout(()=>{if(live()){dropBg();inPage()}},9000)}
 else setTimeout(inPage,60);
}
function resign(){busy=false;over=true;losing=0;if(bg)bg.cancel();note='';$('nt').textContent='';st.textContent='Fischer resigns. You beat him!';clearTimeout(endT);endT=setTimeout(()=>card('You won!','Fischer resigns.','Play again',true),900)}
// how many of Fischer's real positions could come up after this move
function steer(m){let n=0;E.make(m);for(const r of E.legal()){E.make(r);const e=MEM.get(E.side+':'+E.hash);if(e)for(const u in e)n+=e[u].n;E.unmake()}E.unmake();return n}
// one engine, one search at a time
function makeEng(send){
 const e={ready:false,cur:null,tail:Promise.resolve(),gen:0};
 e.heard=s=>{if(typeof s!=='string'||!e.cur)return;if(s.startsWith('bestmove')){const c=e.cur;e.cur=null;c.end([s.split(' ')[1],Object.values(c.pv)])}
  else{const m=s.match(/ depth (\d+) .*multipv (\d+) score (cp|mate) (-?\d+).* pv (\S+)/);if(m&&!/bound/.test(s)){e.cur.pv[m[2]]=[m[5],m[3]==='mate'?(+m[4]>0?3000:-3000):+m[4],+m[1]];if(m[2]==='1'&&e.cur.watch)e.cur.watch(+m[1],m[5])}}};
 e.cancel=()=>{e.gen++;if(e.cur)send('stop')};
 e.hurry=()=>{if(e.cur&&!e.cur.told){e.cur.told=true;send('stop')}};
 e.search=(pre,ms,watch)=>{const g=e.gen;return e.tail=e.tail.then(()=>g!==e.gen?null:new Promise(r=>{e.cur={pv:{},end:r,watch};pre.forEach(send);send('go movetime '+ms)}))};
 return e}
const STYLE=__STYLE__,MIX=__MIXW__,MIX3=__MIX3__;
// ---- the big network (Maia-3, taught Fischer's games): its own worker, downloaded once and kept ----
let net=null;
function startNet(){try{
 const w=new Worker('net/worker.js');net={w,ready:false,wait:{}, n:0};const ld=$('ld');
 w.onmessage=m=>{const d=m.data;if(d.p!==undefined)ld.textContent=d.p<100?'Loading Fischer\'s full brain: '+d.p+'%. You can play already.':'';else if(d.ready){net.ready=true;ld.textContent=''}else if(d.bad){net=null;ld.textContent=''}else{const f=net&&net.wait[d.id];if(f){delete net.wait[d.id];f(d.s)}}};
 w.onerror=()=>{net=null;ld.textContent=''}}catch(e){net=null}}
if(location.protocol.startsWith('http'))startNet();
window.fischer={get ready(){return !!(net&&net.ready)},guess:()=>bigHuman()};
function bigHuman(){if(!net||!net.ready)return Promise.resolve(null);const mv=moves.slice(),E3=bigHuman.e||(bigHuman.e=makeEngine());E3.setFen(START);const S=[];
 const snap=()=>{const c=E3.side,b=new Uint8Array(64);for(let r=0;r<8;r++)for(let f=0;f<8;f++){const p=E3.pieceAt(f,r);if(p){const bl=p===p.toLowerCase()?1:0;b[(c?7-r:r)*8+f]=1+'pnbrqk'.indexOf(p.toLowerCase())+(bl===c?0:6)}}S.push(b)};
 snap();for(const u of mv){E3.make(E3.fromUci(u));snap()}
 const t=new Uint8Array(6144);for(let h=0;h<8;h++){const b=S[Math.max(0,S.length-8+h)];for(let s=0;s<64;s++)if(b[s])t[s*96+h*12+b[s]-1]=1}
 const c=E3.side,L=E3.legal().map(m=>E3.uci(m)),sq=x=>{const f=x.charCodeAt(0)-97,r=+x[1]-1;return (c?7-r:r)*8+f};
 return new Promise(res=>{const id=++net.n,to=setTimeout(()=>{if(net)delete net.wait[id];res(null)},1500);
  net.wait[id]=s=>{clearTimeout(to);const v=L.map(u=>{const a=sq(u),b=sq(u.slice(2));return u[4]?s[4096+((a&7)*8+(b&7))*4+'qrbn'.indexOf(u[4])]:s[a*64+b]}),m=Math.max(...v),x=v.map(z=>Math.exp(z-m)),q=x.reduce((a,b)=>a+b,0),H={};L.forEach((u,i)=>H[u]=x[i]/q);Object.defineProperty(H,'big',{value:true});res(H)};
  net.w.postMessage({id,t},[t.buffer])})}
let bg=null,pageSF=null;
function local(){if(!pageSF){let raw=null,q=[];const send=c=>q?q.push(c):raw(c),e=makeEng(send);
 const fail=()=>{if(pageSF===e)pageSF=null};
 raw=startSF(s=>e.heard(s),k=>{window.engineKind=k+', in the page';const l=q;q=null;l.forEach(raw);e.ready=true},fail);pageSF=e}return pageSF}
function dropBg(){try{bg&&bg.w.terminate()}catch(e){}bg=null}
// while you think, he thinks too (background engine only, 20 seconds at most to spare the battery)
function ponder(){if(over||!bg||!bg.ready||document.hidden||E.side!==me)return;bg.cancel();bg.search(['position startpos moves '+moves.join(' '),'setoption name MultiPV value 1'],20000)}
document.addEventListener('visibilitychange',()=>{if(document.hidden&&bg&&!busy)bg.cancel()});
try{
 const src=$('sfs').textContent+';let raw=null,q=[];onmessage=e=>q?q.push(e.data):raw(e.data);raw=startSF(s=>postMessage(s),k=>{const l=q;q=null;l.forEach(raw);postMessage("up "+k)},()=>postMessage("dead"));';
 const w=new Worker(URL.createObjectURL(new Blob([src],{type:'text/javascript'})));
 const e=bg=makeEng(c=>w.postMessage(c));e.w=w;
 w.onmessage=m=>{const s=m.data;if(s==='dead')dropBg();else if(typeof s==='string'&&s.startsWith('up ')){e.ready=true;window.engineKind=s.slice(3)+', in the background'}else e.heard(s)};w.onerror=dropBg;
}catch(e){bg=null}
// if the background one hasn't woken up, warm up the in-page one before it's needed
setTimeout(()=>{if(!(bg&&bg.ready))try{local()}catch(e){}},1800);
