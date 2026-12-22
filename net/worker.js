// Runs the big network away from the page so the game never stutters
importScripts('net.js');
(async()=>{try{
 const V='fischer-net-904d2d393c',url='net.bin?v=904d2d393c';let bin=null,c=null;
 try{c=await caches.open(V);for(const k of await caches.keys())if(k.startsWith('fischer-net-')&&k!==V)caches.delete(k);const h=await c.match(url);if(h)bin=await h.arrayBuffer()}catch(e){}
 if(!bin){const r=await fetch(url);if(!r.ok)throw 0;const total=22840340,rd=r.body.getReader(),out=new Uint8Array(total);let n=0,last=-1;
  for(;;){const {done,value}=await rd.read();if(done)break;if(n+value.length>total)throw 0;out.set(value,n);n+=value.length;const p=Math.min(99,Math.floor(n/total*100));if(p!==last){last=p;postMessage({p})}}
  if(n!==total)throw 0;bin=out.buffer;try{await c.put(url,new Response(bin.slice(0)))}catch(e){}}
 const run=await loadNet(await(await fetch('net.wasm?v=904d2d393c')).arrayBuffer(),bin);bin=null;
 onmessage=m=>{const s=run(m.data.t,2750);postMessage({id:m.data.id,s:s.slice()})};postMessage({ready:1})
}catch(e){postMessage({bad:1})}})();
