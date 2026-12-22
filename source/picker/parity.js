// the page's code must choose exactly what the scored Python version chooses
const fs=require('fs');const src=['eng.js','feat.js','feat4.js','port/trees.js'].map(f=>fs.readFileSync(f,'utf8')).join('\n')+fs.readFileSync('think3.js','utf8').match(/function pickFischer[^\n]*/)[0];
const {makeEngine,pickFischer}=new Function(src+';return {makeEngine,pickFischer}')();
const A='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_',sq=c=>{const i=A.indexOf(c);return 'abcdefgh'[i&7]+((i>>3)+1)},START='rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1';
const G=JSON.parse(fs.readFileSync('games2.json')).map(x=>x.split('|')),W=JSON.parse(fs.readFileSync('style5.json')),M=JSON.parse(fs.readFileSync('big.json')),E=makeEngine(),need=JSON.parse(fs.readFileSync('pick_check.json')),want=new Map(need.map(x=>[x[0]+':'+x[1],x])),T=new Map(),P=new Map();
for(const l of fs.readFileSync('study.jsonl','utf8').split('\n'))if(l){const d=JSON.parse(l);T.set(d[0]+':'+d[1],d)}for(const l of fs.readFileSync('probs.jsonl','utf8').split('\n'))if(l){const d=JSON.parse(l);const k=d[0]+':'+d[1];if(want.has(k))P.set(k,d)}
const MEM=new Map();G.forEach((g,gi)=>{E.setFen(START);for(let i=0;i<g[4].length;i+=2){const m=E.quick(sq(g[4][i])+sq(g[4][i+1]));if((i/2)%2===(g[3]==='b'?1:0)){const k=E.side+':'+E.hash;if(!MEM.has(k))MEM.set(k,[]);MEM.get(k).push(gi)}E.make(m)}});
let ok=0,n=0,t=0;for(const [k,w] of want){const [g,p]=w,d=T.get(k),q=P.get(k);E.setFen(START);const mv=[],seen=[];for(let i=0;i<p*2;i+=2){const m=E.quick(sq(G[g][4][i])+sq(G[g][4][i+1]));mv.push(E.uci(m));seen.push(E.hash);E.make(m)}
 const b=T.get(g+':'+(p-2)),D=b&&b[6].length?Math.max(...b[6].map(x=>x[1])):null,steer=m=>{let n=0;E.make(m);for(const r of E.legal()){E.make(r);const e=MEM.get(E.side+':'+E.hash);if(e)for(const x of e)if(x!==g)n++;E.unmake()}E.unmake();return n};
 const t0=performance.now(),u=pickFischer(E,{g:d[3],h:d[4],b:d[5],L:d[6],d:D},{b:q[2],m:q[3]},M,W,mv,seen,steer);t+=performance.now()-t0;n++;ok+=u===w[2];if(u!==w[2]&&n-ok<4)console.log('differs',k,u,w[2])}
console.log('same choice',ok,'of',n,'time each %s ms'.replace('%s',(t/n).toFixed(1)));
