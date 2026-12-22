function botMove(){
 if(over)return;busy=true;status();
 const id=++reqId,t0=Date.now();let got=false;const live=()=>!got&&id===reqId;
 const done=(u,nt)=>{if(!live())return;got=true;setTimeout(()=>{if(id!==reqId)return;busy=false;note=nt||'';play(E.fromUci(u)||E.legal()[0]);ponder()},Math.max(0,250-(Date.now()-t0)))};
 const bk=recall();
 if(bk){const g=bk[1].g.slice().sort((a,b)=>b[0]-a[0])[0];
  done(bk[0],'Real Fischer move: he played this against '+g[1]+' in '+g[2]+(bk[1].n>1?' ('+bk[1].n+' games)':'')+'.');return}
 const one=E.legal().length===1,pos='position startpos moves '+moves.join(' ');let H=null;
 const backup=()=>{if(!live())return;let u='';try{const W=makeEngine();W.setFen(START);for(const x of moves)W.make(W.fromUci(x));u=W.think(500).uci}catch(e){}done(u)};
 // one long look for the best move, then a short look at alternatives Fischer might have preferred
 const ask=async(e,a,b)=>{e.cancel();const r=await e.search([pos,'setoption name MultiPV value 1'],one?40:a);if(!live()||!r)return;if(one||!r[0]){done(r[0]);return}
  const q=await e.search(['setoption name MultiPV value 4'],b);if(!live())return;if(!H)H=human();
  let f='';try{f=chooseFischer(E,r[0],q?q[1]:[],STYLE,MIX,moves,H)}catch(err){}done(f||r[0])};
 const inPage=()=>{if(!live())return;try{ask(local(),455,196)}catch(e){pageSF=null;backup();return}setTimeout(()=>{if(live()){pageSF=null;backup()}},3500)};
 if(bg&&bg.ready){ask(bg,485,205);setTimeout(()=>{if(live())H=human()},0);setTimeout(()=>{if(live()){dropBg();inPage()}},2200)}
 else setTimeout(inPage,60);
}
// one engine, one search at a time
function makeEng(send){
 const e={ready:false,cur:null,tail:Promise.resolve(),gen:0};
 e.heard=s=>{if(typeof s!=='string'||!e.cur)return;if(s.startsWith('bestmove')){const c=e.cur;e.cur=null;c.end([s.split(' ')[1],Object.values(c.pv)])}
  else{const m=s.match(/ depth (\d+) .*multipv (\d+) score (cp|mate) (-?\d+).* pv (\S+)/);if(m&&!/bound/.test(s))e.cur.pv[m[2]]=[m[5],m[3]==='mate'?(+m[4]>0?3000:-3000):+m[4],+m[1]]}};
 e.cancel=()=>{e.gen++;if(e.cur)send('stop')};
 e.search=(pre,ms)=>{const g=e.gen;return e.tail=e.tail.then(()=>g!==e.gen?null:new Promise(r=>{e.cur={pv:{},end:r};pre.forEach(send);send('go movetime '+ms)}))};
 return e}
const STYLE=__STYLE__,MIX=__MIXW__;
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
