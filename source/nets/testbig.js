// node testbig.js WEIGHTS.bin WASM  -> writes scores for the test positions, prints speed
const fs=require('fs');const ab=f=>{const b=fs.readFileSync(f);return b.buffer.slice(b.byteOffset,b.byteOffset+b.length)};
(async()=>{const x=(await WebAssembly.instantiate(ab(process.argv[3]||'big.wasm'),{})).instance.exports,b=fs.readFileSync(process.argv[2]),p=x.alloc(b.length);let t0=Date.now();new Uint8Array(x.memory.buffer,p,b.length).set(b);
 const L=JSON.parse(fs.readFileSync(process.argv[2]+'.levels.json'));for(const k in L)new Int8Array(x.memory.buffer,x.levels(+k),L[k].length).set(L[k]);
 console.log('init',x.init_big(p),'reads exactly the file',x.qend()===p+b.length,'memory MB',x.memory.buffer.byteLength>>20,'load ms',Date.now()-t0);
 const T=new Uint8Array(ab('bt.bin')),n=Math.min(+process.argv[4]||1e9,T.length/7168),pt=x.alloc(7168),out=new Float32Array(n*4352),ms=[];
 for(let i=0;i<n;i++){new Uint8Array(x.memory.buffer,pt,7168).set(T.subarray(i*7168,(i+1)*7168));t0=performance.now();x.run_big(pt);ms.push(performance.now()-t0);out.set(new Float32Array(x.memory.buffer,x.scores(),4352),i*4352)}
 fs.writeFileSync('bo.bin',Buffer.from(out.buffer));ms.sort((a,b)=>a-b);console.log('positions',n,'ms each: middle',ms[n>>1].toFixed(0),'slowest',ms[n-1].toFixed(0))})();
