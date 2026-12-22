// deep: Stockfish's best move from the long look. lines: a few alternatives [uci, score, depth]. H: how likely a human is to play each move.
// steer: how many of his real positions could come next, which tips close calls.
// Pick the one most like Fischer, never giving up more than 0.3 of a pawn against the best move.
function chooseFischer(E,deep,lines,W,X,played,H,steer){
 const dm=Math.max(0,...lines.map(x=>x[2])),seen=new Set(),c=[];
 for(const x of lines.slice().sort((a,b)=>b[1]-a[1])){if(x[2]<dm-1||seen.has(x[0]))continue;const m=E.fromUci(x[0]);if(m){seen.add(x[0]);c.push([x[0],x[1],m])}}
 const dp=c.findIndex(x=>x[0]===deep);if(dp<0||Math.abs(c[0][1])>500)return deep;
 const b=c[0][1],to=u=>u?E.sqOf(u.charCodeAt(2)-97,+u[3]-1):-1,n=played.length;let bu=deep,bs=-1e9;
 c.forEach((x,i)=>{const l=b-x[1];if(c[dp][1]-x[1]>30)return;let st=0,L=0;
  for(const [k,v] of moveFeats(E,x[2],l,b,i,to(played[n-1]),to(played[n-2]))){if(k>=8)st+=W[k]*v;else if(k===0)L=v}
  const s=X[0]*st+(i===dp?X[1]:0)+X[2]*L+X[3]*Math.sqrt(L)+(i===0?X[4]:0)+X[5]*Math.log((H?H[x[0]]||0:0)+.003)+(steer?.5*Math.log(1+steer(x[2])):0);if(s>bs){bs=s;bu=x[0]}});
 return bu}
