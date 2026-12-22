// looks for a position where a pre-moved promotion is legal whatever Black does
const fs=require('fs');const makeEngine=new Function(fs.readFileSync('eng.js','utf8')+';return makeEngine')();const E=makeEngine();let s=11;const r=n=>{s=(s*16807)%2147483647;return s%n};
for(let g=0;g<40000;g++){E.setFen('rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1');const mv=[];for(let i=0;i<60;i++){const L=E.legal();if(!L.length)break;let m=L[r(L.length)];if(E.side===0){const p=L.filter(x=>/^[a-h][3456]/.test(E.uci(x))&&/[P]/.test(E.pieceAt(...E.sqFR(x&127))||''));if(p.length&&r(3))m=p[r(p.length)]}
  if(E.side===0&&i>8){for(const q of L.filter(x=>((x>>14)&7)===0).slice(0,12)){E.make(q);const B=E.legal();let ok=null;if(B.length>2)for(let f=0;f<8&&!ok;f++)if(E.pieceAt(f,6)==='P')for(const df of [0,-1,1]){const from='abcdefgh'[f]+7,to='abcdefgh'[f+df]+8;if(f+df<0||f+df>7)continue;if(B.every(b=>{E.make(b);const y=E.legal().some(x=>E.uci(x)===from+to+'q');E.unmake();return y})){ok=[from,to];break}}const u=E.uci(q);E.unmake();if(ok){console.log(JSON.stringify({moves:mv,quiet:u,pre:ok}));process.exit()}}}
  mv.push(E.uci(m));E.make(m)}}
console.log('none');
