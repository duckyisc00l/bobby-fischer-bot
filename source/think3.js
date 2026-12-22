let shut=location.protocol.startsWith('http');   // no playing until his whole brain is here (see gate)
let losing=false,slowT=0,lastEval=null,W2=null;const second=()=>W2||(W2=makeEngine());   // a second board for looking around
function botMove(){
 if(over)return;busy=true;status();if(away)return;   // he hasn't come to the board yet: comeLate() carries on
 const id=++reqId,t0=Date.now(),key=moves.join(' '),ply=moves.length;let got=false;const live=()=>!got&&id===reqId;
 clearTimeout(slowT);slowT=setTimeout(()=>{if(id===reqId&&busy&&!over&&!asked&&!pre.length)st.textContent=often(.5)?'He has his head in his hands…':'Fischer is still thinking…'},4600);
 // e: how he stands, if he knows. An offer of yours is answered with his move; after it he may offer a draw himself
 const done=(u,nt,least,e=null)=>{if(!live())return;got=true;setTimeout(()=>{if(id!==reqId)return;
  if(asked){asked=false;if(agrees(e||0)){agree();return}refuse(e||0)}
  busy=false;note=nt||'';const mine=e!==null&&!pre.length&&wasLevel&&Math.abs(e)<=30&&ply-lastOffer>=16&&often(peace(e,ply/2)/2);if(e!==null)wasLevel=Math.abs(e)<=30;
  play(E.fromUci(u)||E.legal()[0],true);if(mine&&!over){offered=true;lastOffer=ply;saidAt=0;say('offer',8);status()}
  runPre();if(!preT)ponder()},Math.max(0,(least||300)-(Date.now()-t0)))};
 // A position the real Fischer had: play one of his moves. Where the network has a say in which one, ask it.
 const bk=recall();
 if(bk){const go=P=>{if(!live())return;const [u,n,g]=recall(P)[0];book={opp:g[1]==='NN'?'somebody':g[1],yr:g[2],res:g[4]};
  done(u,'Real Fischer move: he played this against '+(g[1]==='NN'?'an unknown player':g[1])+' in '+g[2]+(n>1?' ('+n+' games)':'')+'.',ply<2?1200:300+rhythm(P?openness(P.b):.1)*.6)};
  if(bk[1]<2||!brain.ready)go(null);else{askNets().then(go,()=>go(null));setTimeout(()=>go(null),7000)}return}
 const legal=E.legal(),pos='position startpos moves '+key;if(legal.length===1){done(E.uci(legal[0]),'',500);return}
 const backup=()=>{if(!live())return;let u='';try{const W=makeEngine();W.setFen(START);for(const x of moves)W.make(W.fromUci(x));u=W.think(500).uci}catch(e){}done(u)};
 // he gives up as readily as the real one did, but not on the first bad look
 const lost=top=>{const p=ply>=24&&losing?(GIVEUP.find(x=>top<=x[0])||[0,0])[1]:0;losing=top<=-300;if(often(p)){got=true;resign();return true}};
 const full=async(e,views)=>{e.cancel();const R=await study(e,views,moves.slice(),lastEval&&lastEval[0]===ply-2?lastEval[1]:null,live);if(!live()||R===null)return;if(R===0){quick(e,1100,600);return}
  if(lost(R.top))return;mood={top:R.top,before:lastEval&&lastEval[0]===ply-2?lastEval[1]:null};lastEval=[ply,R.top];const u=R.pick();window.fischer.last={S:R.S,P:R.P,u,ms:Date.now()-t0};
  if(hint&&hint.k===ply-1&&hint.u!==moves[ply-1]){const c=cap(R.top)-cap(hint.s);if(c>=120&&(!yours||c>yours.c))yours={c,k:ply-1,u:hint.u}}   // what your last move cost you
  own={k:ply,b:R.S.b,u,top:R.top};done(u,'',rhythm(openness(R.P.b))*sofar(R.top),R.top)};
 // The shorter way, for when no network answers or the engine has to run inside the page
 const quick=async(e,a,b)=>{let H=null;e.cancel();const r=await e.search([pos,'setoption name MultiPV value 1'],'movetime '+a);if(!live()||!r)return;
  const q=await e.search(['setoption name MultiPV value 4'],'movetime '+b);if(!live())return;const l=q?Object.entries(lastOf(q[1])).map(([m,x])=>[m,x[0],x[1]]):[];
  if(l.length&&lost(Math.max(...l.map(x=>x[1]))))return;let f='';try{H=human();f=chooseFischer(E,r[0],l,STYLE,MIX,moves,H,steer)}catch(err){}done(f||r[0])};
 const inPage=()=>{if(!live())return;try{quick(local(),455,196)}catch(e){pageSF=null;backup();return}setTimeout(()=>{if(live()){pageSF=null;backup()}},4000)};
 if(bg&&bg.ready){full(bg,askNets()).catch(()=>{if(live())inPage()});setTimeout(()=>{if(live()){dropBg();inPage()}},14000)}
 else setTimeout(inPage,60);
}
// Three looks with Stockfish: a glance at every move, a long look for the best one, then a comparison of the moves that
// strong players would think of. The networks say meanwhile what those are. Same effort as in the accuracy test.
// Gives {S, P, top, pick}; 0 if no network answers; null if the game has moved on.
async function study(e,views,mv,before,live){const W=second();W.setFen(START);for(const u of mv)W.make(W.fromUci(u));const legal=W.legal().map(m=>W.uci(m));
 const g=await e.search(['position startpos moves '+mv.join(' '),'setoption name MultiPV value 256'],'depth 6');if(!live()||!g)return null;
 const gl=Object.entries(lastOf(g[1])).map(([m,x])=>[m,x[0]]).sort((a,b)=>b[1]-a[1]);
 const a=await e.search(['setoption name MultiPV value 1'],'nodes 850000 movetime 2600');if(!live()||!a)return null;
 const P=await views;if(!live())return null;if(!P)return 0;
 const h=[];for(const x of a[1])if(x[2]>=4){const q=h[h.length-1];if(q&&q[0]===x[2])h.pop();h.push([x[2],x[0],x[1]])}
 const fav=(p,n,least)=>Object.keys(p).sort((x,y)=>p[y]-p[x]).slice(0,n).filter(u=>p[u]>=least);
 const c=[...new Set([a[0],...fav(P.b,5,.01),...fav(P.m,3,.04),...gl.slice(0,2).map(x=>x[0])])].filter(u=>legal.includes(u));
 const q=await e.search(['setoption name MultiPV value '+c.length],'nodes 400000 movetime 1300 searchmoves '+c.join(' '));if(!live()||!q)return null;
 const L=Object.entries(lastOf(q[1])).map(([m,x])=>[m,x[0],x[1],x[2]]);if(!L.length)L.push([a[0],0,1,0]);
 const S={g:gl,h,b:a[0],L,d:before},pick=(count=steer)=>{const seen=[],W=second();W.setFen(START);for(const u of mv){seen.push(W.hash);W.make(W.fromUci(u))}return pickFischer(W,S,P,P.big?BIGPICK:SMALLPICK,STYLE,mv,seen,m=>count(m,W))};
 return {S,P,top:Math.max(...L.map(x=>x[1])),pick}}
// last word on every move: [score, depth, score one step earlier]
function lastOf(L){const o={};for(const x of L){const q=o[x[0]];if(!q)o[x[0]]=[x[1],x[2],x[1]];else if(x[2]>q[1])o[x[0]]=[x[1],x[2],q[0]];else q[0]=x[1]}return o}
function pickFischer(W,S,P,M,style,mv,seen,steer){const [C,X]=rows4(W,S,P,style,mv,seen,steer),t=treeScore(M.trees,X);let bi=0,bs=-1e9;X.forEach((x,i)=>{let s=0;M.li.forEach((k,j)=>s+=M.w[j]*x[k]);s=s*M.a+t[i]*M.b;if(s>bs){bs=s;bi=i}});return C[bi]}
function resign(){busy=false;over=true;ended='won';losing=false;offered=asked=false;save();tell('resign');if(pre.length||preT)noPre();if(bg)bg.cancel();note='';$('nt').textContent='';mark();st.textContent='Fischer resigns. You beat him!';clearTimeout(idleT);sfx('end');say('resign',9);clearTimeout(endT);endT=setTimeout(()=>card('You won!','Fischer stops the clock and shakes your hand.','Play again',true),900)}
// how many of Fischer's real positions could come up after this move
function steer(m,W=E){let n=0;W.make(m);for(const r of W.legal()){W.make(r);const e=MEM.get(W.side+':'+W.hash);if(e)for(const u in e)n+=e[u].n;W.unmake()}W.unmake();return n}
// one engine, one search at a time. An answer: [best move, [[move, score, depth], ...] as they came]
function makeEng(send){
 const e={ready:false,cur:null,tail:Promise.resolve(),gen:0};
 e.heard=s=>{if(typeof s!=='string'||!e.cur)return;if(s.startsWith('bestmove')){const c=e.cur;e.cur=null;c.end([s.split(' ')[1],c.got])}
  else{const m=s.match(/ depth (\d+) .*multipv (\d+) score (cp|mate) (-?\d+).* pv (\S+)/);if(m&&!/bound/.test(s))e.cur.got.push([m[5],m[3]==='mate'?(+m[4]>0?3000:-3000):+m[4],+m[1]])}};
 e.cancel=()=>{e.gen++;if(e.cur)send('stop')};
 e.search=(pre,how)=>{const g=e.gen;return e.tail=e.tail.then(()=>g!==e.gen?null:new Promise(r=>{e.cur={got:[],end:r};pre.forEach(send);send('go '+how)}))};
 return e}
const STYLE=__STYLE__,MIX=__MIXW__,BIGPICK=__BIGPICK__,SMALLPICK=__SMALLPICK__;
// ---- the networks, in a worker of their own: Maia-3 first, then the big one that has learnt from grandmaster games ----
const brain=shut?startNets('net/worker.js?v=__NETV__',gate):{ready:false};
// The board stays shut until all of it has arrived. A broken download goes on by itself from where it was.
function gate(b){if(!shut)return;const l=b.loading,A=__MB_SMALL__,B=__MB_BIG__;
 if(b.ready==='both'||b.lost==='device'){if(b.lost)$('ld').textContent='This device can\'t hold Fischer\'s full brain, so he plays with a smaller one.';unlock();return}
 if(b.lost){$('lt').textContent='Connection lost';$('ls').textContent='Trying again…';clearTimeout(gate.t);gate.n=(gate.n||0)+1;gate.t=setTimeout(b.again,Math.min(30,3*gate.n)*1000);gate.again=()=>{clearTimeout(gate.t);gate.again=null;b.again()};return}
 if(!l)return;gate.again=null;let mb=l.name==='maia'?A*l.p/100:A+B*l.p/100;if(l.stored||mb>(gate.top||0)-13)mb=Math.max(mb,gate.top||0);gate.top=mb;   // reading back what is already here is no step back
 if(!l.stored){if(!gate.net)say('loading',5);gate.net=1;gate.n=0}
 $('lt').textContent=gate.net?'Loading Fischer\'s brain':'Waking Fischer up';$('lm').textContent=gate.net?Math.round(mb)+' of '+Math.round(A+B)+' MB':'';$('ls').textContent=gate.net?'Only the first time. Wi-Fi is best.':'';
 const p=Math.round(mb/(A+B)*100);$('lb').setAttribute('aria-valuenow',p);$('lb').firstChild.style.width=p+'%'}
function unlock(){shut=false;$('lo').hidden=true;if(resumed)say('back',9);else if(gate.net)say('start',9);else if(!moves.length)comeLate();saidAt=0;if(gate.wake)gate.wake.release().catch(()=>{});
 // in the Home Screen app, ask the phone not to throw his brain away
 try{if((navigator.standalone||matchMedia('(display-mode: standalone)').matches)&&navigator.storage&&navigator.storage.persist)navigator.storage.persist().catch(()=>{})}catch(e){}
 status();if(!over&&!busy&&E.side!==me)botMove()}
// a phone that locks itself would interrupt the download, so keep the screen on until it is done
function awake(){if(shut&&!document.hidden&&navigator.wakeLock)navigator.wakeLock.request('screen').then(x=>{gate.wake=x;if(!shut)x.release()}).catch(()=>{})}
if(shut)awake();else unlock();
for(const ev of ['online','visibilitychange'])(ev==='online'?window:document).addEventListener(ev,()=>{if(document.hidden)return;awake();if(gate.again)gate.again()});
// what the networks expect him to play: {b, m, big} with a probability for every legal move, or null
async function askNets(mv=moves.slice()){if(!brain.ready)return null;const W=second();W.setFen(START);const S=[];
 const snap=()=>{const c=W.side,b=new Uint8Array(64);for(let r=0;r<8;r++)for(let f=0;f<8;f++){const p=W.pieceAt(f,r);if(p){const bl=p===p.toLowerCase()?1:0;b[(c?7-r:r)*8+f]=1+'pnbrqk'.indexOf(p.toLowerCase())+(bl===c?0:6)}}S.push(b)};
 snap();for(const u of mv){W.make(W.fromUci(u));snap()}
 const t=new Uint8Array(6144);for(let h=0;h<8;h++){const b=S[Math.max(0,S.length-8+h)];for(let s=0;s<64;s++)if(b[s])t[s*96+h*12+b[s]-1]=1}
 const c=W.side,L=W.legal().map(m=>W.uci(m)),sq=x=>{const f=x.charCodeAt(0)-97,r=+x[1]-1;return (c?7-r:r)*8+f};
 const read=s=>{const v=L.map(u=>{const a=sq(u),b=sq(u.slice(2));return u[4]?s[4096+((a&7)*8+(b&7))*4+'qrbn'.indexOf(u[4])]:s[a*64+b]}),m=Math.max(...v),x=v.map(z=>Math.exp(z-m)),q=x.reduce((a,b)=>a+b,0),H={};L.forEach((u,i)=>H[u]=x[i]/q);return H};
 const {m,l}=await brain.ask(t,leelaPlanes(mv,W));if(!m)return null;const M=read(m);return l?{b:read(l),m:M,big:true}:{b:M,m:M,big:false}}
window.fischer={get ready(){return brain.ready},ask:askNets,lab:()=>({study,MEM,BIGPICK,engine:bg,E,pre,sel,busy,over,preT,drag,LINES,say,me,moves,sfx,recall,newWho,peace,agrees,rhythm,openness,standing,resign,comeLate,GIVEUP,get asked(){return asked},get offered(){return offered},set offered(x){offered=x;status()},get away(){return away},get yours(){return yours},get his(){return his},set yours(x){yours=x},get hint(){return hint},get who(){return who},set who(x){who=x}})};   // for testing
let bg=null,pageSF=null;
function local(){if(!pageSF){let raw=null,q=[];const send=c=>q?q.push(c):raw(c),e=makeEng(send);
 const fail=()=>{if(pageSF===e)pageSF=null};
 raw=startSF(s=>e.heard(s),k=>{window.engineKind=k+', in the page';const l=q;q=null;l.forEach(raw);e.ready=true},fail);pageSF=e}return pageSF}
function dropBg(){try{bg&&bg.w.terminate()}catch(e){}bg=null}
// while you think, he thinks too (background engine only, 20 seconds at most to spare the battery)
function ponder(){if(over||!bg||!bg.ready||document.hidden||E.side!==me)return;bg.cancel();const k=moves.length;
 bg.search(['position startpos moves '+moves.join(' '),'setoption name MultiPV value 1'],'movetime 20000').then(r=>{const l=r&&r[1][r[1].length-1];if(!l||l[2]<12)return;hint={k,u:r[0],s:-l[1]};   // your best move here, and how he stands after it
  if(own&&own.k===k-1&&own.b!==own.u){const c=cap(own.top)-cap(hint.s);if(c>=120&&(!his||c>his.c))his={c,k:k-1,u:own.b}}}).catch(()=>{})}
document.addEventListener('visibilitychange',()=>{if(document.hidden&&bg&&!busy)bg.cancel()});
try{
 const src=$('sfs').textContent+';let raw=null,q=[];onmessage=e=>q?q.push(e.data):raw(e.data);raw=startSF(s=>postMessage(s),k=>{const l=q;q=null;l.forEach(raw);postMessage("up "+k)},()=>postMessage("dead"));';
 const w=new Worker(URL.createObjectURL(new Blob([src],{type:'text/javascript'})));
 const e=bg=makeEng(c=>w.postMessage(c));e.w=w;
 w.onmessage=m=>{const s=m.data;if(s==='dead')dropBg();else if(typeof s==='string'&&s.startsWith('up ')){e.ready=true;window.engineKind=s.slice(3)+', in the background'}else e.heard(s)};w.onerror=dropBg;
}catch(e){bg=null}
// if the background one hasn't woken up, warm up the in-page one before it's needed
setTimeout(()=>{if(!(bg&&bg.ready))try{local()}catch(e){}},1800);
