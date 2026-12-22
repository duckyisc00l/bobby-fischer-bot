// Stockfish 19 lite (the engine the website uses) looks at Fischer's real positions.
// usage: node lab/anno.js SLICE SLICES SECONDS
// For each position: a glance at every legal move, a long look for the best move, then a comparison of the likely candidates.
const fs=require('fs'),path=require('path'),D=__dirname,[slice,slices,limit]=process.argv.slice(2).map(Number);
eval(fs.readFileSync(D+'/eng.js','utf8')+';globalThis.makeEngine=makeEngine');const E=makeEngine(),START='rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1';
const A='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_',sq=c=>{const i=A.indexOf(c);return 'abcdefgh'[i&7]+((i>>3)+1)};
const G=JSON.parse(fs.readFileSync(D+'/games.json')),T=JSON.parse(fs.readFileSync(D+'/positions.json')).filter((_,i)=>i%slices===slice);
const LONG=850000,COMPARE=400000;fs.mkdirSync('out',{recursive:true});const OUT='out/study-'+String(slice).padStart(3,'0')+'.jsonl';
(async()=>{let out=[],wake;
 const sf=await require(path.resolve(process.env.SF||'package/index.js'))('lite-single',l=>{for(const s of String(l).split('\n')){out.push(s);if(s.startsWith('bestmove'))wake&&wake(s.split(' ')[1])}});
 const cmd=c=>sf.processCommand(c),go=c=>new Promise(r=>{wake=r;out=[];cmd(c)});cmd('uci');await new Promise(r=>setTimeout(r,500));
 const lines=()=>{const L=[];for(const s of out){const m=s.match(/ depth (\d+) .*multipv (\d+) score (cp|mate) (-?\d+).* nodes (\d+).* pv (\S+)/);if(m&&!/bound/.test(s))L.push([m[6],m[3]==='mate'?(+m[4]>0?3000:-3000):+m[4],+m[1],+m[2],+m[5]])}return L};
 const last=L=>{const o={};for(const x of L){const q=o[x[0]];if(!q)o[x[0]]=[x[1],x[2],x[1]];else if(x[2]>q[1])o[x[0]]=[x[1],x[2],q[0]];else{q[0]=x[1]}}return o};
 const t0=Date.now();let n=0,buf='';
 for(const [gi,p,real,fav] of T){if(Date.now()-t0>limit*1000)break;const mv=G[gi].split('|')[4],u=[];E.setFen(START);let bad=0;
  for(let i=0;i<p*2;i+=2){const m=E.quick(sq(mv[i])+sq(mv[i+1]));if(!m){bad=1;break}u.push(E.uci(m));E.make(m)}
  if(bad){console.log('bad',gi,p);continue}
  const legal=E.legal().map(m=>E.uci(m));if(!legal.includes(real)){console.log('move not legal',gi,p,real);continue}
  if(legal.length===1){buf+=JSON.stringify([gi,p,real,[[real,0]],[],real,[[real,0,1,0]],0])+'\n';n++;continue}
  cmd('setoption name Clear Hash');cmd('position startpos moves '+u.join(' '));
  cmd('setoption name MultiPV value 256');await go('go depth 6');const gl=Object.entries(last(lines())).map(([m,x])=>[m,x[0]]).sort((a,b)=>b[1]-a[1]);
  cmd('setoption name MultiPV value 1');const best=await go('go nodes '+LONG);const h=[];for(const x of lines())if(x[2]>=4){const q=h[h.length-1];if(q&&q[0]===x[2])h.pop();h.push([x[2],x[0],x[1]])}
  const c=[...new Set([best,...fav,...gl.slice(0,2).map(x=>x[0])])].filter(x=>legal.includes(x));
  cmd('setoption name MultiPV value '+c.length);await go('go nodes '+COMPARE+' searchmoves '+c.join(' '));const L=last(lines());
  buf+=JSON.stringify([gi,p,real,gl,h,best,Object.entries(L).map(([m,x])=>[m,x[0],x[1],x[2]]),c.length])+'\n';n++;if(n%10===0){fs.appendFileSync(OUT,buf);buf=''}}
 fs.appendFileSync(OUT,buf);console.log('slice',slice,'studied',n,'of',T.length,'in',Math.round((Date.now()-t0)/1000)+'s');process.exit()})().catch(e=>{console.log('ERR',e&&e.stack||e);process.exit(1)});
