// Maia 1900 (CSSLab, GPL v3): a small network trained to predict human moves. Runs in plain JavaScript.
function makeMaia(W8,H32){
 let wp=0,hp=0;const get=(o,n)=>{const w=new Float32Array(o*n),s=H32.subarray(hp,hp+o),b=H32.slice(hp+o,hp+2*o);hp+=2*o;for(let i=0;i<o;i++)for(let j=0;j<n;j++)w[i*n+j]=W8[wp++]*s[i];return{w,b,o}};
 const inp=get(64,112*9),blocks=[];for(let i=0;i<6;i++)blocks.push([get(64,576),get(64,576),get(8,64),get(128,8)]);const p1=get(64,576),p2=get(80,576);
 const pad=new Float32Array(112*100);
 function conv(x,ci,l,relu,out){
  const co=l.o,w=l.w;pad.fill(0,0,ci*100);
  for(let c=0;c<ci;c++)for(let r=0;r<8;r++){const a=c*100+(r+1)*10+1,q=c*64+r*8;for(let f=0;f<8;f++)pad[a+f]=x[q+f]}
  for(let o=0;o<co;o++){const O=o*64,b=l.b[o];for(let i=0;i<64;i++)out[O+i]=b;
   for(let c=0;c<ci;c++){const k=(o*ci+c)*9,a=w[k],d=w[k+1],e=w[k+2],g=w[k+3],h=w[k+4],m=w[k+5],n=w[k+6],p=w[k+7],q=w[k+8],P=c*100;
    for(let r=0;r<8;r++){let t=P+r*10,z=O+r*8;for(let f=0;f<8;f++,t++,z++)out[z]+=a*pad[t]+d*pad[t+1]+e*pad[t+2]+g*pad[t+10]+h*pad[t+11]+m*pad[t+12]+n*pad[t+20]+p*pad[t+21]+q*pad[t+22]}}
   if(relu)for(let i=O;i<O+64;i++)if(out[i]<0)out[i]=0}
  return out}
 const B=[0,1,2].map(()=>new Float32Array(80*64));
 function run(x){
  let cur=conv(x,112,inp,true,B[0]);const t1=B[1],t2=B[2],av=new Float32Array(64),h=new Float32Array(8);
  for(const [c1,c2,s1,s2] of blocks){conv(cur,64,c1,true,t1);conv(t1,64,c2,false,t2);
   for(let c=0;c<64;c++){let s=0;for(let i=0;i<64;i++)s+=t2[c*64+i];av[c]=s/64}
   for(let i=0;i<8;i++){let s=s1.b[i];for(let c=0;c<64;c++)s+=s1.w[i*64+c]*av[c];h[i]=s>0?s:0}
   for(let c=0;c<64;c++){let g=s2.b[c],b=s2.b[c+64];for(let i=0;i<8;i++){g+=s2.w[c*8+i]*h[i];b+=s2.w[(c+64)*8+i]*h[i]}g=1/(1+Math.exp(-g));
    for(let i=c*64;i<c*64+64;i++){const v=cur[i]+t2[i]*g+b;cur[i]=v>0?v:0}}}
  conv(cur,64,p1,true,t1);return conv(t1,64,p2,false,t2)}
 const Q=[[0,1],[1,1],[1,0],[1,-1],[0,-1],[-1,-1],[-1,0],[-1,1]],N=[[1,2],[2,1],[2,-1],[1,-2],[-1,-2],[-2,-1],[-2,1],[-1,2]];
 // moves: the game so far, from the normal start. Returns {uci: chance a strong club player picks it}
 return function(E2,moves){
  E2.setFen('rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1');const snap=()=>{const b=[];for(let r=0;r<8;r++)for(let f=0;f<8;f++)b.push(E2.pieceAt(f,r));return b};
  const S=[snap()],hs=[E2.hash];let touched={};for(const u of moves){E2.make(E2.quick(u)||E2.fromUci(u));touched[u.slice(0,2)]=touched[u.slice(2,4)]=1;S.push(snap());hs.push(E2.hash)}
  const us=E2.side,x=new Float32Array(112*64),n=S.length;
  for(let h=0;h<8&&h<n;h++){if(n-1-h===0&&h>0&&false)break;const b=S[n-1-h];
   for(let s=0;s<64;s++){const c=b[us?s^56:s];if(!c)continue;const bl=c===c.toLowerCase()?1:0;x[(h*13+(bl===us?0:6)+'pnbrqk'.indexOf(c.toLowerCase()))*64+s]=1}
   if(hs.indexOf(hs[n-1-h])<n-1-h)x.fill(1,(h*13+12)*64,(h*13+13)*64)}
  const R=us?'8':'1',T=us?'1':'8',can=(r,f)=>!touched['e'+r]&&!touched[f+r],fill=(p,v)=>x.fill(v,p*64,p*64+64);
  if(can(R,'a'))fill(104,1);if(can(R,'h'))fill(105,1);if(can(T,'a'))fill(106,1);if(can(T,'h'))fill(107,1);if(us)fill(108,1);fill(109,E2.half);fill(111,1);
  const o=run(x),res={};let sum=0;
  for(const m of E2.legal()){const u=E2.uci(m),[f1,r1]=E2.sqFR(m&127),[f2,r2]=E2.sqFR((m>>7)&127),Y=us?-1:1,dx=f2-f1,dy=(r2-r1)*Y,s=(us?7-r1:r1)*8+f1;let p;
   const ks=(m>>17)&2;const pr=(m>>14)&7;
   if(pr&&pr!==2)p=64+(dx+1)*3+(pr===4?0:pr===3?1:2);
   else{const k=N.findIndex(d=>d[0]===dx&&d[1]===dy);if(k>=0)p=56+k;else{const st=Math.max(Math.abs(dx),Math.abs(dy));p=Q.findIndex(d=>d[0]===Math.sign(dx)&&d[1]===Math.sign(dy))*7+st-1;if(ks)p+=makeMaia.castle===0?0:(dx>0?1:2)}}
   sum+=res[u]=Math.exp(o[p*64+s])}
  for(const u in res)res[u]/=sum;return res}
}
