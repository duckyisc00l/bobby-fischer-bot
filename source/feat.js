// describes a candidate move as a list of [feature, value]; board seen from the mover's side
function moveFeats(E,m,loss,best,rank,last,own){
 const c=E.side,x=m&127,t=(m>>7)&127,fl=m>>17,[f1,r1]=E.sqFR(x),[f2,r2]=E.sqFR(t),R1=c?7-r1:r1,R2=c?7-r2:r2;
 const ty=c=>'pnbrqk'.indexOf(c.toLowerCase()),p=ty(E.pieceAt(f1,r1)),cap=fl&1?0:E.pieceAt(f2,r2)?ty(E.pieceAt(f2,r2)):-1;
 const n=E.counts();let ph=0;for(const k in n){const q=k&7;ph+=n[k]*(q===2||q===3?1:q===4?2:q===5?4:0)}
 const g=ph>16?0:ph>8?1:2,F=[],a=(i,v)=>F.push([i,v===undefined?1:v]);
 const L=loss/100/(1+Math.abs(best)/250);
 a(0,Math.min(L,3));a(1,Math.sqrt(Math.min(L,3)));a(2+Math.min(rank,5));
 a(8+p*3+g);a(26+p*7+cap+1);
 const ek=E.kingSq()[c^1],[kf,kr]=E.sqFR(ek),d=(f,r)=>Math.max(Math.abs(f-kf),Math.abs(r-kr));
 a(68+p,(d(f1,r1)-d(f2,r2))/3);a(74+p,(R2-R1)/3);
 if(last===t)a(80);if(own===x)a(81);if(fl&2)a(82);
 const af=E.attacked(x,c^1),at=E.attacked(t,c^1);if(af)a(83+p);if(at)a(89+p);
 E.make(m);if(E.inCheck())a(95);const df=E.attacked(t,c);E.unmake();if(!df&&at)a(96);if(df)a(97);
 a(100+g*384*2+p*64+R2*8+f2);a(100+g*384*2+384+p*64+R1*8+f1);
 return F}
const NF=100+3*768;
