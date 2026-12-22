function makeEngine(){
const OFF=16,P=1,N=2,B=3,R=4,Q=5,K=6,MATE=30000;
const KN=[-21,-19,-12,-8,8,12,19,21],KG=[-11,-10,-9,-1,1,9,10,11],BD=[-11,-9,9,11],RD=[-10,-1,1,10];
const VAL=[0,100,320,330,500,900,20000];
const b=new Int8Array(120);
let side=0,castle=0,ep=0,half=0,hash=0;const ks=[0,0];
const MX=4096,hM=new Int32Array(MX),hC=new Int8Array(MX),hCa=new Int8Array(MX),hE=new Int8Array(MX),hHa=new Int16Array(MX),hHs=new Int32Array(MX),hP=new Int8Array(MX),HH=new Int32Array(MX);let hp=0,hn=0;
let seed=0x2545F491;function rnd(){seed^=seed<<13;seed^=seed>>>17;seed^=seed<<5;return seed|0}
const Z=new Int32Array(16*120);for(let i=0;i<Z.length;i++)Z[i]=rnd();
const ZS=rnd(),ZC=new Int32Array(16),ZE=new Int32Array(120);
for(let i=0;i<16;i++)ZC[i]=rnd();for(let i=0;i<120;i++)ZE[i]=rnd();
const CR=new Uint8Array(120).fill(15);
const sq=(f,r)=>21+f+(7-r)*10,fileOf=s=>s%10-1,rowOf=s=>(s/10|0)-2;
CR[sq(4,0)]=12;CR[sq(7,0)]=14;CR[sq(0,0)]=13;CR[sq(4,7)]=3;CR[sq(7,7)]=11;CR[sq(0,7)]=7;
function name(s){return 'abcdefgh'[fileOf(s)]+(8-rowOf(s))}
function parse(n){return sq(n.charCodeAt(0)-97,+n[1]-1)}
function rehash(){let h=0;for(let s=21;s<99;s++){const p=b[s];if(p&&p!==OFF)h^=Z[p*120+s]}h^=ZC[castle];if(ep)h^=ZE[ep];if(side)h^=ZS;return h}
function setFen(fen){
 b.fill(OFF);for(let r=0;r<8;r++)for(let f=0;f<8;f++)b[sq(f,r)]=0;
 const [pl,st,cs,e,hm]=fen.split(' ');let row=0,f=0;
 for(const c of pl){if(c==='/'){row++;f=0;continue}if(c>='1'&&c<='8'){f+=+c;continue}
  const t='pnbrqk'.indexOf(c.toLowerCase())+1,col=c===c.toLowerCase()?1:0,s=21+f+row*10;b[s]=t|col<<3;if(t===K)ks[col]=s;f++}
 side=st==='b'?1:0;castle=(cs.includes('K')?1:0)|(cs.includes('Q')?2:0)|(cs.includes('k')?4:0)|(cs.includes('q')?8:0);
 ep=e&&e!=='-'?parse(e):0;half=+hm||0;hash=rehash();hp=0;hn=0;HH[hn++]=hash;
}
function attacked(s,by){
 const pc=P|by<<3;
 if(by===0){if(b[s+9]===pc||b[s+11]===pc)return true}else{if(b[s-9]===pc||b[s-11]===pc)return true}
 const n=N|by<<3,k=K|by<<3,bb=B|by<<3,rr=R|by<<3,qq=Q|by<<3;
 for(let i=0;i<8;i++){if(b[s+KN[i]]===n)return true;if(b[s+KG[i]]===k)return true}
 for(let i=0;i<4;i++){let o=BD[i],t=s+o;while(b[t]===0)t+=o;if(b[t]===bb||b[t]===qq)return true;
  o=RD[i];t=s+o;while(b[t]===0)t+=o;if(b[t]===rr||b[t]===qq)return true}
 return false}
function gen(caps){
 const ms=[],us=side,them=us^1;
 const add=(f,t,pr,fl)=>ms.push(f|t<<7|pr<<14|fl<<17);
 for(let s=21;s<99;s++){const p=b[s];if(!p||p===OFF||(p>>3)!==us)continue;const t=p&7;
  if(t===P){const d=us?10:-10,to=s+d,prow=us?7:0,srow=us?1:6;
   if(b[to]===0){if(rowOf(to)===prow){add(s,to,Q,0);if(!caps){add(s,to,N,0);add(s,to,R,0);add(s,to,B,0)}}
    else if(!caps){add(s,to,0,0);if(rowOf(s)===srow&&b[to+d]===0)add(s,to+d,0,4)}}
   for(const c of [to-1,to+1]){const q=b[c];
    if(q&&q!==OFF&&(q>>3)===them){if(rowOf(c)===prow){add(s,c,Q,0);if(!caps){add(s,c,N,0);add(s,c,R,0);add(s,c,B,0)}}else add(s,c,0,0)}
    else if(ep&&c===ep)add(s,c,0,1)}}
  else if(t===N||t===K){const os=t===N?KN:KG;for(let i=0;i<8;i++){const to=s+os[i],q=b[to];if(q===OFF)continue;
    if(q===0){if(!caps)add(s,to,0,0)}else if((q>>3)===them)add(s,to,0,0)}
   if(t===K&&!caps){
    if(us===0&&s===95){
     if(castle&1&&!b[96]&&!b[97]&&b[98]===R&&!attacked(95,1)&&!attacked(96,1)&&!attacked(97,1))add(95,97,0,2);
     if(castle&2&&!b[94]&&!b[93]&&!b[92]&&b[91]===R&&!attacked(95,1)&&!attacked(94,1)&&!attacked(93,1))add(95,93,0,2)}
    if(us===1&&s===25){
     if(castle&4&&!b[26]&&!b[27]&&b[28]===(R|8)&&!attacked(25,0)&&!attacked(26,0)&&!attacked(27,0))add(25,27,0,2);
     if(castle&8&&!b[24]&&!b[23]&&!b[22]&&b[21]===(R|8)&&!attacked(25,0)&&!attacked(24,0)&&!attacked(23,0))add(25,23,0,2)}}}
  else{const os=t===B?BD:t===R?RD:KG;for(let i=0;i<os.length;i++){const o=os[i];let to=s+o;
    for(;;){const q=b[to];if(q===OFF)break;if(q===0){if(!caps)add(s,to,0,0)}else{if((q>>3)===them)add(s,to,0,0);break}to+=o}}}}
 return ms}
function make(m){
 const f=m&127,t=(m>>7)&127,pr=(m>>14)&7,fl=m>>17,p=b[f];let cap=b[t],cs=t;
 hM[hp]=m;hCa[hp]=castle;hE[hp]=ep;hHa[hp]=half;hHs[hp]=hash;hP[hp]=p;
 if(fl&1){cs=t+(side?-10:10);cap=b[cs];b[cs]=0;hash^=Z[cap*120+cs]}
 else if(cap)hash^=Z[cap*120+t];
 const np=pr?(pr|side<<3):p;b[t]=np;b[f]=0;hash^=Z[p*120+f]^Z[np*120+t];
 if(fl&2){let rf,rt;if(t===97){rf=98;rt=96}else if(t===93){rf=91;rt=94}else if(t===27){rf=28;rt=26}else{rf=21;rt=24}
  const r=b[rf];b[rt]=r;b[rf]=0;hash^=Z[r*120+rf]^Z[r*120+rt]}
 if((p&7)===K)ks[side]=t;
 hash^=ZC[castle];castle&=CR[f]&CR[t];hash^=ZC[castle];
 if(ep)hash^=ZE[ep];ep=(fl&4&&(b[t-1]===(P|(side^1)<<3)||b[t+1]===(P|(side^1)<<3)))?(f+t)>>1:0;if(ep)hash^=ZE[ep];
 hC[hp++]=cap;half=((p&7)===P||cap)?0:half+1;side^=1;hash^=ZS;HH[hn++]=hash}
function unmake(){
 hp--;hn--;const m=hM[hp],cap=hC[hp],c=hCa[hp],e=hE[hp],h=hHa[hp],hs=hHs[hp],p=hP[hp];side^=1;
 const f=m&127,t=(m>>7)&127,fl=m>>17;
 b[f]=p;if(fl&1){b[t]=0;b[t+(side?-10:10)]=cap}else b[t]=cap;
 if(fl&2){let rf,rt;if(t===97){rf=98;rt=96}else if(t===93){rf=91;rt=94}else if(t===27){rf=28;rt=26}else{rf=21;rt=24}b[rf]=b[rt];b[rt]=0}
 if((p&7)===K)ks[side]=f;castle=c;ep=e;half=h;hash=hs}
function makeNull(){hM[hp]=0;hCa[hp]=castle;hE[hp]=ep;hHa[hp]=half;hHs[hp]=hash;hp++;if(ep)hash^=ZE[ep];ep=0;side^=1;hash^=ZS;HH[hn++]=hash}
function unmakeNull(){hp--;hn--;side^=1;castle=hCa[hp];ep=hE[hp];half=hHa[hp];hash=hHs[hp]}
function inCheck(){return attacked(ks[side],side^1)}
function legal(){return gen(false).filter(m=>{make(m);const ok=!attacked(ks[side^1],side);unmake();return ok})}
function uci(m){const pr=(m>>14)&7;return name(m&127)+name((m>>7)&127)+(pr?' nbrq'[pr-1]:'')}
function fromUci(u){return legal().find(m=>uci(m)===u)||0}
// ---- evaluation ----
const T=[[],
[0,0,0,0,0,0,0,0,50,50,50,50,50,50,50,50,10,10,20,30,30,20,10,10,5,5,10,25,25,10,5,5,0,0,0,20,20,0,0,0,5,-5,-10,0,0,-10,-5,5,5,10,10,-20,-20,10,10,5,0,0,0,0,0,0,0,0],
[-50,-40,-30,-30,-30,-30,-40,-50,-40,-20,0,0,0,0,-20,-40,-30,0,10,15,15,10,0,-30,-30,5,15,20,20,15,5,-30,-30,0,15,20,20,15,0,-30,-30,5,10,15,15,10,5,-30,-40,-20,0,5,5,0,-20,-40,-50,-40,-30,-30,-30,-30,-40,-50],
[-20,-10,-10,-10,-10,-10,-10,-20,-10,0,0,0,0,0,0,-10,-10,0,5,10,10,5,0,-10,-10,5,5,10,10,5,5,-10,-10,0,10,10,10,10,0,-10,-10,10,10,10,10,10,10,-10,-10,5,0,0,0,0,5,-10,-20,-10,-10,-10,-10,-10,-10,-20],
[0,0,0,0,0,0,0,0,5,10,10,10,10,10,10,5,-5,0,0,0,0,0,0,-5,-5,0,0,0,0,0,0,-5,-5,0,0,0,0,0,0,-5,-5,0,0,0,0,0,0,-5,-5,0,0,0,0,0,0,-5,0,0,0,5,5,0,0,0],
[-20,-10,-10,-5,-5,-10,-10,-20,-10,0,0,0,0,0,0,-10,-10,0,5,5,5,5,0,-10,-5,0,5,5,5,5,0,-5,0,0,5,5,5,5,0,-5,-10,5,5,5,5,5,0,-10,-10,0,5,0,0,0,0,-10,-20,-10,-10,-5,-5,-10,-10,-20],
[-30,-40,-40,-50,-50,-40,-40,-30,-30,-40,-40,-50,-50,-40,-40,-30,-30,-40,-40,-50,-50,-40,-40,-30,-30,-40,-40,-50,-50,-40,-40,-30,-20,-30,-30,-40,-40,-30,-30,-20,-10,-20,-20,-20,-20,-20,-20,-10,20,20,0,0,0,0,20,20,20,30,10,0,0,10,30,20]];
const KE=[-50,-40,-30,-20,-20,-30,-40,-50,-30,-20,-10,0,0,-10,-20,-30,-30,-10,20,30,30,20,-10,-30,-30,-10,30,40,40,30,-10,-30,-30,-10,30,40,40,30,-10,-30,-30,-10,20,30,30,20,-10,-30,-30,-30,0,0,0,0,-30,-30,-50,-30,-30,-30,-30,-30,-30,-50];
const PASS=[0,10,15,25,45,75,120,0];const mg=[0,0],kmg=[0,0],keg=[0,0],bish=[0,0],sc=[0,0],pf=[new Int8Array(10),new Int8Array(10)],pmin=[new Int8Array(10),new Int8Array(10)],pmax=[new Int8Array(10),new Int8Array(10)];
function evaluate(){
 mg[0]=mg[1]=kmg[0]=kmg[1]=keg[0]=keg[1]=bish[0]=bish[1]=0;let ph=0;
 pf[0].fill(0);pf[1].fill(0);pmin[0].fill(9);pmin[1].fill(9);pmax[0].fill(-1);pmax[1].fill(-1);
 for(let s=21;s<99;s++){const p=b[s];if(!p||p===OFF)continue;const t=p&7,c=p>>3,f=fileOf(s),r=rowOf(s),i=c?(7-r)*8+f:r*8+f;
  if(t===K){kmg[c]=T[6][i];keg[c]=KE[i];continue}
  mg[c]+=VAL[t]+T[t][i];if(t!==P)ph+=VAL[t];if(t===B)bish[c]++;
  if(t===P){pf[c][f+1]++;const rr=c?7-r:r;if(rr<pmin[c][f+1])pmin[c][f+1]=rr;if(rr>pmax[c][f+1])pmax[c][f+1]=rr}}
 const w=Math.min(ph,6400)/6400;
 for(let c=0;c<2;c++){let v=mg[c]+Math.round(kmg[c]*w+keg[c]*(1-w));if(bish[c]>=2)v+=30;
  const o=c^1;
  for(let f=1;f<=8;f++){if(pf[c][f]>1)v-=15*(pf[c][f]-1);if(pf[c][f]&&!pf[c][f-1]&&!pf[c][f+1])v-=12;
   if(pf[c][f]){const rr=pmin[c][f];// most advanced (rows from own promo side)
    let passed=true;for(let g=f-1;g<=f+1;g++){if(pf[o][g]&&(7-pmax[o][g])<rr){passed=false;break}}
    if(passed){const adv=7-rr;v+=Math.round(PASS[adv]*(0.5+(1-w)))}}}
  sc[c]=v}
 let e=sc[0]-sc[1];
 if(w<0.35){const diff=mg[0]-mg[1];if(Math.abs(diff)>250){const strong=diff>0?0:1,wk=ks[strong^1],sk=ks[strong];
  const cd=Math.max(3-fileOf(wk),fileOf(wk)-4)+Math.max(3-rowOf(wk),rowOf(wk)-4);
  const kd=Math.abs(fileOf(wk)-fileOf(sk))+Math.abs(rowOf(wk)-rowOf(sk));
  const bonus=cd*12+(14-kd)*5;e+=strong?-bonus:bonus}}
 return side?-e:e}
// ---- search ----
const TS=1<<20,tk=new Int32Array(TS),tm=new Int32Array(TS),tsc=new Int16Array(TS),td=new Int8Array(TS),tf=new Int8Array(TS);
const killers=[],hist=new Int32Array(16*120);
let nodes=0,stop=false,deadline=0,rootBest=0;
function rep(){const n=hn-1,h=HH[n];for(let i=n-4;i>=0&&i>=n-half;i-=2)if(HH[i]===h)return true;return false}
function score(m,ttm,ply){if(m===ttm)return 1e7;const t=(m>>7)&127,fl=m>>17,pr=(m>>14)&7;const v=b[t];
 if(v||fl&1)return 1e6+VAL[v?v&7:1]*10-VAL[b[m&127]&7]/100;if(pr===Q)return 9e5;
 const k=killers[ply];if(k){if(k[0]===m)return 8e5;if(k[1]===m)return 7e5}return hist[b[m&127]*120+t]}
function order(ms,ttm,ply){const sc=ms.map(m=>score(m,ttm,ply));const idx=ms.map((_,i)=>i).sort((a,c)=>sc[c]-sc[a]);return idx.map(i=>ms[i])}
function qs(a,be,ply){
 if((++nodes&2047)===0&&Date.now()>deadline)stop=true;if(stop)return 0;
 const st=evaluate();if(st>=be)return be;if(st>a)a=st;if(ply>60)return a;
 const ms=order(gen(true),0,ply);
 for(const m of ms){const v=b[(m>>7)&127];
  if(v&&st+VAL[v&7]+200<a&&!((m>>14)&7))continue;
  make(m);if(attacked(ks[side^1],side)){unmake();continue}
  const s=-qs(-be,-a,ply+1);unmake();if(stop)return 0;if(s>=be)return be;if(s>a)a=s}
 return a}
function hasPieces(){for(let s=21;s<99;s++){const p=b[s];if(p&&p!==OFF&&(p>>3)===side){const t=p&7;if(t!==P&&t!==K)return true}}return false}
function search(d,a,be,ply,canNull){
 if((++nodes&2047)===0&&Date.now()>deadline)stop=true;if(stop)return 0;
 if(ply>0&&(half>=100||rep()))return 0;
 const chk=attacked(ks[side],side^1);if(chk)d++;
 if(d<=0)return qs(a,be,ply);
 if(ply>0){a=Math.max(a,-MATE+ply);be=Math.min(be,MATE-ply-1);if(a>=be)return a}
 const ix=hash&(TS-1);let ttm=0;
 if(tk[ix]===hash){ttm=tm[ix];if(ply>0&&td[ix]>=d){let s=tsc[ix];if(s>MATE-500)s-=ply;else if(s<-MATE+500)s+=ply;
  const fl=tf[ix];if(fl===0)return s;if(fl===1&&s>=be)return s;if(fl===2&&s<=a)return s}}
 const pv=be-a>1;
 if(!pv&&!chk&&ply>0&&d<=3){const ev=evaluate();if(ev-120*d>=be)return ev-120*d}
 if(canNull&&!pv&&!chk&&d>=3&&ply>0&&hasPieces()&&evaluate()>=be){
  makeNull();const s=-search(d-1-(d>6?3:2),-be,-be+1,ply+1,false);unmakeNull();if(stop)return 0;if(s>=be)return be}
 const ms=order(gen(false),ttm,ply);
 let best=-MATE,bm=0,n=0;const a0=a;
 for(const m of ms){
  const cap=b[(m>>7)&127]||(m>>17)&1,pr=(m>>14)&7;
  make(m);if(attacked(ks[side^1],side)){unmake();continue}n++;
  let s;
  if(n===1)s=-search(d-1,-be,-a,ply+1,true);
  else{const gc=attacked(ks[side],side^1);
   const r=(d>=3&&n>3&&!cap&&!pr&&!chk&&!gc)?(n>8?2:1):0;
   s=-search(d-1-r,-a-1,-a,ply+1,true);
   if(s>a&&!stop&&(r||s<be))s=-search(d-1,-be,-a,ply+1,true)}
  unmake();if(stop)return 0;
  if(s>best){best=s;bm=m;if(ply===0)rootBest=m;
   if(s>a){a=s;if(s>=be){if(!cap){const k=killers[ply]||(killers[ply]=[0,0]);if(k[0]!==m){k[1]=k[0];k[0]=m}hist[b[m&127]*120+((m>>7)&127)]+=d*d}break}}}}
 if(!n)return chk?-MATE+ply:0;
 let s=best;if(s>MATE-500)s+=ply;else if(s<-MATE+500)s-=ply;
 tk[ix]=hash;tm[ix]=bm;tsc[ix]=s;td[ix]=d;tf[ix]=best<=a0?2:best>=be?1:0;
 return best}
function think(ms){
 deadline=Date.now()+ms;stop=false;nodes=0;killers.length=0;hist.fill(0);
 const lm=legal();if(!lm.length)return null;let best=lm[0],bs=0,depth=0;const t0=Date.now();
 for(let d=1;d<64;d++){rootBest=0;const s=search(d,-MATE,MATE,0,true);
  if(rootBest&&(!stop||d>1&&rootBest)){if(!stop||true){best=rootBest;bs=stop?bs:s}}
  if(stop)break;depth=d;bs=s;
  if(Math.abs(s)>MATE-200&&d>3)break;
  if(Date.now()-t0>ms*0.45)break}
 return {move:best,uci:uci(best),score:bs,depth,nodes}}
function san(m){const f=m&127,t=(m>>7)&127,pr=(m>>14)&7,fl=m>>17,p=b[f],ty=p&7;let s;
 if(fl&2)s=t%10===7?'O-O':'O-O-O';
 else{const cap=b[t]||(fl&1);
  if(ty===P)s=(cap?name(f)[0]+'x':'')+name(t)+(pr?'='+'NBRQ'[pr-2]:'');
  else{s='NBRQK'[ty-2];const o=legal().filter(x=>x!==m&&((x>>7)&127)===t&&b[x&127]===p);
   if(o.length){const sf=o.some(x=>fileOf(x&127)===fileOf(f)),sr=o.some(x=>rowOf(x&127)===rowOf(f));s+=!sf?name(f)[0]:!sr?name(f)[1]:name(f)}
   s+=(cap?'x':'')+name(t)}}
 make(m);const c=inCheck(),mt=c&&legal().length===0;unmake();return s+(mt?'#':c?'+':'')}
function quick(u){const f=parse(u.slice(0,2)),t=parse(u.slice(2,4));for(const m of gen(false))if((m&127)===f&&((m>>7)&127)===t)return m;return 0}
function perft(d){if(!d)return 1;let n=0;for(const m of gen(false)){make(m);if(!attacked(ks[side^1],side))n+=perft(d-1);unmake()}return n}
function pieceAt(f,r){const p=b[sq(f,r)];return p?('pnbrqk'[(p&7)-1]).replace(/./,c=>p>>3?c:c.toUpperCase()):''}
function counts(){const c={};for(let s=21;s<99;s++){const p=b[s];if(p&&p!==OFF){const k=p&7|(p>>3)<<3;c[k]=(c[k]||0)+1}}return c}
return {attacked,quick,san,setFen,make,unmake,legal,uci,fromUci,think,perft,pieceAt,inCheck,counts,evaluate,
 get side(){return side},get half(){return half},get hash(){return hash},get hh(){return Array.from(HH.subarray(0,hn))},kingSq:()=>[ks[0],ks[1]],
 sqName:name,sqFR:s=>[fileOf(s),7-rowOf(s)],sqOf:(f,r)=>sq(f,r)}
}
