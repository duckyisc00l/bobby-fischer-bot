// builds the lessons for the chooser: node mk4.js STUDY.jsonl PROBS.jsonl OUT
const fs=require('fs');eval(fs.readFileSync('eng.js','utf8')+fs.readFileSync('feat.js','utf8')+fs.readFileSync('feat4.js','utf8')+';globalThis.makeEngine=makeEngine;globalThis.rows4=rows4;globalThis.F4=F4');
const A='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_',sq=c=>{const i=A.indexOf(c);return 'abcdefgh'[i&7]+((i>>3)+1)},START='rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1';
const G=JSON.parse(fs.readFileSync('games2.json')).map(x=>x.split('|')),W=JSON.parse(fs.readFileSync(process.env.STYLE||'style5.json')),E=makeEngine();
const T=new Map();for(const l of fs.readFileSync(process.argv[2],'utf8').split('\n'))if(l){const d=JSON.parse(l);T.set(d[0]+':'+d[1],d)}
const P=new Map();for(const l of fs.readFileSync(process.argv[3],'utf8').split('\n'))if(l){const d=JSON.parse(l);P.set(d[0]+':'+d[1],d)}
// every position where Fischer was to move, with the games it came from
const MEM=new Map(),SEQ=G.map((g,gi)=>{E.setFen(START);const mv=g[4],S=[];for(let i=0;i<mv.length;i+=2){const m=E.quick(sq(mv[i])+sq(mv[i+1]));S.push(E.uci(m));if(T.has(gi+':'+(i/2))||(i/2)%2===(g[3]==='b'?1:0)){const k=E.side+':'+E.hash;if(!MEM.has(k))MEM.set(k,[]);MEM.get(k).push(gi)}E.make(m)}return S});
const byG={};for(const k of T.keys()){const [g,p]=k.split(':').map(Number);(byG[g]=byG[g]||[]).push(p)}
const names=[],cols=[],meta=[];let n=0,skip=0;const chunks=[];
for(const gs in byG){const g=+gs,ps=byG[g].sort((a,b)=>a-b);
 for(const p of ps){const d=T.get(g+':'+p),q=P.get(g+':'+p);if(!q||d[7]===0){skip++;continue}
  E.setFen(START);const mv=SEQ[g].slice(0,p),seen=[];for(const u of mv){seen.push(E.hash);E.make(E.quick(u)||E.fromUci(u))}
  const before=T.get(g+':'+(p-2)),D=before&&before[6].length?Math.max(...before[6].map(x=>x[1])):null;
  const steer=m=>{let n=0;E.make(m);for(const r of E.legal()){E.make(r);const e=MEM.get(E.side+':'+E.hash);if(e)for(const x of e)if(x!==g)n++;E.unmake()}E.unmake();return n};
  const [C,X]=rows4(E,{g:d[3],h:d[4],b:d[5],L:d[6],d:D},{b:q[2],m:q[3]},W,mv,seen,steer);
  meta.push([g,p,C.length,C.indexOf(d[2])]);names.push(C.join(' '));for(const r of X){for(const v of r)if(!Number.isFinite(v))throw Error('bad value '+g+':'+p+' '+F4[r.indexOf(v)]);chunks.push(Buffer.from(Float32Array.from(r).buffer))}n++;if(n%4000===0)console.log(n)}}
fs.writeFileSync(process.argv[4]+'.x',Buffer.concat(chunks));fs.writeFileSync(process.argv[4]+'.json',JSON.stringify({names:F4,meta,cands:names}));console.log('positions',n,'skipped',skip,'signals',F4.length,'lines',chunks.length);
