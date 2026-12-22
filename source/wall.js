// ---- everyone who has played him ---- When a game ends, its result and moves go to the scoreboard (source/scoreboard.sql). No name goes
// with them, only a random key that this browser has made up. The scoreboard plays the game through itself, then gives out a player number.
// tell('mate' | 'draw' | 'agreed' | 'quit' | 'resign') reports the game that has just ended, once.
const tell=(()=>{
 const URL_=window.fischerWall||(location.hostname==='duckyisc00l.github.io'?'https://heysaklspvammwwdqhmc.supabase.co':''),PUBLIC='sb_publishable_SU7lmbieWyUOpiSip-Nu5Q_He4S_Ru0';
 const get=k=>{try{return localStorage.getItem(k)}catch(e){return null}},put=(k,v)=>{try{localStorage.setItem(k,v)}catch(e){}};
 const uid=()=>crypto.randomUUID?crypto.randomUUID():'10000000-1000-4000-8000-100000000000'.replace(/[018]/g,c=>(c^crypto.getRandomValues(new Uint8Array(1))[0]&15>>c/4).toString(16));
 let key=get('fischer-key'),list='lost',rows=[],data=null,at=0,turn=0,sending=false,told=null,again=0,tries=0,Q=[];
 try{Q=JSON.parse(get('fischer-results'))||[]}catch(e){}if(!Array.isArray(Q))Q=[];
 // three tries, in case the connection hiccups; null if there is no answer
 async function ask(fn,d){for(let i=0;i<3;i++){if(i)await new Promise(r=>setTimeout(r,1500*i));const c=new AbortController(),t=setTimeout(()=>c.abort(),8000);
  try{const r=await fetch(URL_+'/rest/v1/rpc/'+fn,{method:'POST',headers:{apikey:PUBLIC,'Content-Type':'application/json'},body:JSON.stringify(d),signal:c.signal});if(r.ok)return await r.json();if(r.status<500&&r.status!==429)return null}catch(e){}finally{clearTimeout(t)}}
  return null}
 // results wait here until they have arrived, so a game that ended without a connection still counts
 async function flush(){if(!URL_||sending||!Q.length)return;sending=true;clearTimeout(again);let last=null;
  while(Q.length){if(!key){key=uid();put('fischer-key',key)}const {won,...g}=Q[0],a=await ask('finish_game',{p_key:key,...g});
   if(!a||a.why==='busy'){again=setTimeout(flush,Math.min(600,9*3**tries++)*1000);break}
   tries=0;if(a.ok)last=Q[0];Q.shift();put('fischer-results',JSON.stringify(Q))}
  sending=false;if(last){if(last.p_how!=='draw'&&last.p_how!=='agreed')list=last.won?'won':'lost';rows=[];load()}}
 async function load(more){if(!URL_)return;const n=++turn,l=list,d=await ask('scoreboard',{p_key:key,p_list:l,p_after:more&&rows.length?rows[rows.length-1].at:null,p_many:more?20:Math.min(50,Math.max(5,rows.length))});
  if(!d||n!==turn)return;data=d;at=Date.now();rows=more?rows.concat(d.rows):d.rows;show()}
 const N=x=>Number(x).toLocaleString('en-GB'),times=n=>n===1?'once':n===2?'twice':N(n)+' times',some=(n,a,b)=>N(n)+' '+(+n===1?a:b);
 const ago=s=>s<60?'just now':s<3600?Math.floor(s/60)+' min ago':s<86400?Math.floor(s/3600)+' h ago':s<172800?'yesterday':s<5184000?Math.floor(s/86400)+' days ago':Math.floor(s/2592000)+' months ago';
 function show(){const d=data,m=d.me;$('wl').hidden=false;$('wL').firstChild.textContent=N(d.lost);$('wW').firstChild.textContent=N(d.won);
  $('wL').setAttribute('aria-pressed',list==='lost');$('wW').setAttribute('aria-pressed',list==='won');
  const did=m?[m.won&&'beaten him '+times(m.won),m.lost&&'lost '+times(m.lost),m.drew&&'drawn '+times(m.drew)].filter(Boolean):[];
  $('wm').textContent=m?"You're player "+N(m.no)+". You've "+did.join(', ').replace(/, ([^,]*)$/,' and $1')+'.':'Finish a game to get your player number.';
  $('wr').replaceChildren(...rows.map(r=>{const li=document.createElement('li'),a=[r.you?'You':'Player '+N(r.no),list==='won'?'won in '+some(r.moves,'move','moves')+(r.times>1?', '+N(r.times)+' wins':''):'lasted '+some(r.moves,'move','moves')+(r.times>1?', '+N(r.times)+' losses':''),ago(r.ago)];
   if(r.you)li.className='you';for(const [i,x] of a.entries()){const e=document.createElement(i?'span':'b');e.textContent=x;li.append(e)}return li}));
  $('wn').textContent=rows.length?'':list==='won'?'Nobody has beaten him yet.':'Nobody has lost to him yet.';$('wn').hidden=!!rows.length;$('wo').hidden=!d.more;
  $('ws').textContent=(+d.drew?some(d.drew,'person','people')+' got a draw. ':'')+'Counting since '+new Date(d.since).toLocaleDateString('en-GB',{day:'numeric',month:'long',year:'numeric'})+'.'}
 for(const [id,l] of [['wL','lost'],['wW','won']])$(id).onclick=()=>{if(list===l)return;list=l;rows=[];$('wL').setAttribute('aria-pressed',l==='lost');$('wW').setAttribute('aria-pressed',l==='won');load()};
 $('wo').onclick=()=>load(true);
 // fresh numbers when it comes into view
 if(URL_){load();flush();addEventListener('online',flush);if(window.IntersectionObserver)new IntersectionObserver(e=>{if(e[0].isIntersecting&&Date.now()-at>30000)load()}).observe($('wl'))}
 return how=>{if(!URL_||told===moves||how==='quit'&&moves.length<6)return;told=moves;Q.push({p_game:uid(),p_side:me?'b':'w',p_how:how,p_moves:moves.join(' '),won:how==='resign'||how==='mate'&&E.side!==me});Q=Q.slice(-20);put('fischer-results',JSON.stringify(Q));flush()}})();
