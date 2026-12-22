// loads net.wasm + net.bin and scores moves with Maia-3
async function loadNet(wasm,bin){
 const x=(await WebAssembly.instantiate(wasm,{})).instance.exports,nf=new Int32Array(bin.slice(0,4))[0],nq=bin.byteLength-4-nf*4;
 const pf=x.alloc(nf*4),pq=x.alloc(nq);if(!pf||!pq)throw Error('memory');new Float32Array(x.memory.buffer,pf,nf).set(new Float32Array(bin.slice(4,4+nf*4)));new Int8Array(x.memory.buffer,pq,nq).set(new Int8Array(bin,4+nf*4));
 if(!x.init(pq,pf,512,16,128,32,128,8))throw Error('memory');const pt=x.alloc(64*96);
 return (tok,elo)=>{new Uint8Array(x.memory.buffer,pt,6144).set(tok);x.run(pt,elo);return new Float32Array(x.memory.buffer,x.scores(),4352)}}
