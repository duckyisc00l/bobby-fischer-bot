// Runs the networks away from the page, so that the game never stutters. The small one is loaded first and answers alone
// while the big one is still on its way. NOTES.md lists the messages.
importScripts('nets.js?v=bf7992e566');
// Filled in by cut.py, the small network first: [{name, v: version, wasm: [kernel, ...], levels, parts: [file, ...], sizes: [bytes, ...]}, ...]
const NETS = [{"name":"maia","v":"175ed8966f","wasm":["nets-697262f1e9.wasm"],"parts":["maia-175ed8966f-0.bin","maia-175ed8966f-1.bin"],"sizes":[12000000,10842416]},{"name":"big","v":"ed2262cbb1","wasm":["big-r-d63ac798fa.wasm","big-27124e8e57.wasm"],"parts":["big-ed2262cbb1-0.bin","big-ed2262cbb1-1.bin","big-ed2262cbb1-2.bin","big-ed2262cbb1-3.bin","big-ed2262cbb1-4.bin","big-ed2262cbb1-5.bin","big-ed2262cbb1-6.bin","big-ed2262cbb1-7.bin","big-ed2262cbb1-8.bin","big-ed2262cbb1-9.bin"],"sizes":[12000000,12000000,12000000,12000000,12000000,12000000,12000000,12000000,12000000,5740800],"levels":{"4":[-127,-96,-75,-58,-44,-31,-18,-6,6,18,31,44,58,75,96,127],"5":[-127,-104,-89,-77,-67,-59,-51,-45,-38,-33,-27,-22,-17,-12,-7,-2,2,7,12,17,22,27,33,38,45,51,59,67,77,89,104,127]}}];
const PAUSES = [1000, 4000];   // a part that fails is tried again after these waits (ms), then given up
const STALL = 30000;           // nothing arriving for this long is a failure too
const sleep = ms => new Promise(go => setTimeout(go, ms)), storeOf = net => 'fischer-net-' + net.name + '-' + net.v;
let small = null, big = null;

onmessage = ({ data: { id, t, p } }) => {
  const m = small && t ? small(t) : null;
  if (!big || !p) return postMessage({ id, m, l: null });   // l is there, so this answer is complete
  postMessage({ id, m });                                    // no l yet: the big one is slower, its answer follows
  let l = null; try { l = big(p) } catch (e) { big = null }  // if it breaks down, Maia goes on alone
  postMessage({ id, l });
};

const tries = async job => { for (const ms of PAUSES) try { return await job() } catch (e) { await sleep(ms) } return job() };
// undefined when the browser's storage doesn't answer in time: it must never hold up the game
const soon = (job, ms = 5000) => Promise.race([job, sleep(ms)]);
// Frees a used chunk at once instead of leaving it to the garbage collector: in Safari's engine they pile up until they
// take as much memory as the network itself.
const drop = b => { try { b.transfer ? b.transfer(0) : structuredClone(0, { transfer: [b] }) } catch (e) {} };

// Writes the body of a response into its place chunk by chunk. Any other length than expected means it is broken.
async function pour(response, into, seen = () => {}) {
  if (!response.ok) throw Error('HTTP ' + response.status);
  const reader = response.body.getReader(); let n = 0;
  for (;;) {
    const { done, value } = await reader.read();
    if (done) break;
    if (n + value.length > into.length) throw Error('too long');
    into.set(value, n); n += value.length; drop(value.buffer); seen(n);
  }
  if (n < into.length) throw Error('cut short');
}
const byNetwork = e => { throw Object.assign(Error(String(e)), { net: 1 }) };   // to be told apart from a device that can't hold the network
const download = (url, into, seen, cache) => tries(async () => {
  const stop = new AbortController(); let clock;
  const alive = n => { clearTimeout(clock); clock = setTimeout(() => stop.abort(), STALL); seen(n) };
  try { alive(0); await pour(await fetch(url, { signal: stop.signal, cache }), into, alive) } finally { clearTimeout(clock); stop.abort() }
}).catch(byNetwork);
async function stored(cache, url, into) {
  try { const hit = await soon(cache.match(url)); if (hit) { await pour(hit, into); return true } } catch (e) {}   // a damaged copy: fetch it again
  return false;
}
// The first kernel in the list that this browser can run: the fastest needs "relaxed SIMD", which not every browser has
async function kernel(net) {
  let why;
  for (const f of net.wasm) try {
    return await WebAssembly.compile(await tries(async () => {
      const r = await fetch(f); if (!r.ok) throw Error('HTTP ' + r.status); return r.arrayBuffer();
    }).catch(byNetwork));
  } catch (e) { why = e }
  throw why;
}

// Loads one network: its parts go one after another straight into its WebAssembly memory. A part that is complete is
// also stored, so that an interrupted download goes on from there on the next visit. Storing needs a copy of the part
// for a moment; there is never more than one of those.
let storage = false, saving = null, full = false;
async function load(net) {
  const n = openNet(await kernel(net), net); let at = 0, shown = -1, cache = null;
  try { cache = storage && await soon(caches.open(storeOf(net))) } catch (e) {}
  for (let i = 0; i < net.parts.length; i++) {
    const url = net.parts[i], from = at, into = n.into.subarray(at, at += net.sizes[i]);
    if (cache && await stored(cache, url, into)) { postMessage({ p: shown = Math.min(99, Math.floor(at / n.into.length * 100)), name: net.name, stored: 1 }); continue }
    await download(url, into, got => {
      const p = Math.min(99, Math.floor((from + got) / n.into.length * 100)); if (p > shown) postMessage({ p: shown = p, name: net.name });
    }, cache && !full ? 'no-store' : 'default');   // the browser's own cache need not keep it as well
    await saving;
    if (cache && !full) saving = soon(cache.put(url, new Response(into)), 60000).catch(() => { full = true });
  }
  return n.start();
}
async function tidy() {   // older versions only take up space. True if the storage works
  for (const k of await caches.keys()) if (k.startsWith('fischer-net-') && !NETS.some(n => storeOf(n) === k)) await caches.delete(k);
  return true;
}

(async () => {
  try {
    storage = await soon(tidy().catch(() => false));
    small = await load(NETS[0]);
    if (NETS[1]) try {
      postMessage({ ready: 1, only: NETS[0].name });
      if (/[?&]small\b/.test(location.search)) throw Error('left out');   // started as worker.js?small
      big = await load(NETS[1]);
    } catch (e) { return postMessage({ ready: 1, only: NETS[0].name, lost: NETS[1].name, net: e.net, why: String(e) }) }
    postMessage({ ready: 1 });
  } catch (e) { postMessage({ bad: 1, net: e.net, why: String(e) }) }
})();
