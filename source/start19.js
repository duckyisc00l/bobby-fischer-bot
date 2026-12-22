// Stockfish 19 (WebAssembly) where allowed, otherwise the older plain-JavaScript Stockfish 10
function startSF(print,up,dead){
 let ok=false;try{new WebAssembly.Module(new Uint8Array([0,97,115,109,1,0,0,0]));ok=true}catch(e){}
 if(ok){const s=atob(WASM19),u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i);let M=null;const say=l=>String(l).split('\n').forEach(print);
  const o={listener:say,instantiateWasm:(imp,cb)=>{WebAssembly.instantiate(u,imp).then(r=>cb(r.instance,r.module)).catch(dead);return {}}};
  SF19(o).then(m=>{M=m||o;const wait=()=>M._isReady&&!M._isReady()?setTimeout(wait,10):up('Stockfish 19');wait()}).catch(dead);
  return c=>{try{const r=M.ccall('command',null,['string'],[c],{async:/^go\b/.test(c)});if(r&&r.catch)r.catch(dead)}catch(e){dead(e)}}}
 const M=makeSF({print,printErr(){},locateFile:f=>f});setTimeout(()=>up('Stockfish 10'),0);return c=>M.ccall('uci_command','number',['string'],[c])}
