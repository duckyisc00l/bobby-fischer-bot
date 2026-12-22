// ---- piece sounds, made by the page itself: short wooden knocks from a click of noise and a few tones that die away quickly ----
// a hit: [starts at (s), loudness, pitch, tones [[Hz, loudness, seconds to fade]...], click loudness, click length (s)]
const WOOD=[[235,.55,.030],[610,.5,.022],[1180,.65,.016],[2050,.5,.011],[3350,.35,.007],[5200,.2,.004]],SLAM=[[170,.7,.045],[480,.6,.030],[980,.6,.020],[1750,.6,.014],[2900,.5,.010],[4300,.35,.007]],bell=(f,l)=>[[f,.3,l],[2*f,.12,l*.6]];
const SOUNDS={
 move:[.82,[[0,1,1,WOOD,.9,.0022]]],
 take:[.92,[[0,1,1,SLAM,1,.0045],[.038,.6,1.12,WOOD,.8,.002]]],
 castle:[.82,[[0,1,1,WOOD,.9,.0022],[.125,.9,.92,WOOD,.9,.0022]]],
 check:[.88,[[0,1,1,WOOD,.9,.0022],[.02,1.1,1,[[1568,.35,.10],[2349,.25,.07],[3136,.12,.05]],0,1]]],
 promo:[.85,[[0,.9,1,WOOD,.9,.0022],[.07,1,1,bell(784,.12),0,1],[.13,1,1,bell(988,.12),0,1],[.19,1,1,bell(1175,.13),0,1],[.25,1.1,1,bell(1568,.22),0,1]]],
 end:[.85,[[0,1,.9,SLAM,.9,.004],[.11,1,1,[[196,.4,.42],[294,.34,.38],[392,.28,.34],[587,.16,.26]],0,1]]],
 pre:[.36,[[0,1,1,[[1900,.4,.007],[3100,.25,.004]],.5,.001]]]};
function render(name,rate){const [peak,hits]=SOUNDS[name],len=Math.max(...hits.map(h=>h[0]+6*Math.max(h[5]>.5?0:h[5],...h[3].map(t=>t[2])))),d=new Float32Array(Math.ceil(len*rate));let seed=7,low=0;
 for(const [at,loud,pitch,tones,click,cl] of hits){const s=Math.round(at*rate);
  for(const [f,a,fade] of tones){const w=2*Math.PI*f*pitch/rate,k=1/(fade*rate),n=Math.min(d.length-s,Math.ceil(7*fade*rate));for(let i=0;i<n;i++)d[s+i]+=loud*a*Math.sin(w*i)*Math.exp(-i*k)*Math.min(1,i/(rate*.0004))}
  if(click)for(let i=0,n=Math.min(d.length-s,Math.ceil(7*cl*rate));i<n;i++){seed=seed*16807%2147483647;const r=seed/1073741823-1;low+=(r-low)*.18;d[s+i]+=loud*click*(r-low)*Math.exp(-i/(cl*rate))}}
 let m=0;for(const x of d)m=Math.max(m,Math.abs(x));const e=Math.min(d.length,Math.round(rate*.004));for(let i=0;i<d.length;i++)d[i]*=peak/m*Math.min(1,(d.length-i)/e);return d}
const heard={};
// name: which sound; late: seconds to wait (until a sliding piece has arrived); pitch: his pieces sound a little heavier than yours
function sfx(name,late=0,pitch=1){sfx.last=name;if(!ctx||document.hidden)return;try{let b=heard[name];if(!b){const d=render(name,ctx.sampleRate);b=heard[name]=ctx.createBuffer(1,d.length,ctx.sampleRate);b.copyToChannel(d,0)}
 const s=ctx.createBufferSource();s.buffer=b;s.playbackRate.value=pitch*(.97+Math.random()*.06);s.connect(ctx.destination);s.start(ctx.currentTime+late)}catch(e){}}
// the first touch switches the sound on, as browsers want it
function ear(){if(!ctx){const C=window.AudioContext||window.webkitAudioContext;if(!C)return;try{ctx=new C()}catch(e){return}setTimeout(()=>{for(const n in SOUNDS)if(!heard[n])try{const d=render(n,ctx.sampleRate);(heard[n]=ctx.createBuffer(1,d.length,ctx.sampleRate)).copyToChannel(d,0)}catch(e){}},0)}
 if(ctx.state!=='running')ctx.resume().catch(()=>{})}
