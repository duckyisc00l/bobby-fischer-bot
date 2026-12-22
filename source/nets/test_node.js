// What the networks must answer: runs each kernel the plain way (like w/testn.js and w/testbig.js), keeps the answers in tmp/ for the
// browser tests, and checks that nets.js gives exactly the same numbers. usage: node test_node.js [maia leela big-r big]
// Also runs in bun, which has Safari's JavaScript engine, and then compares with Node's answers.
const fs = require('fs'), W = '/home/claude/w/', T = __dirname + '/tmp/', bun = !!process.versions.bun, want = process.argv.slice(2);
const openNet = new Function(fs.readFileSync(__dirname + '/nets.js', 'utf8') + ';return openNet')(), mb = b => (b / 1048576).toFixed(1); fs.mkdirSync(T, { recursive: true });
const CASES = {   // name in the kernel, weights, kernel, inputs, size of one input, how many positions
  maia: ['maia', 'maia3.bin', 'nets.wasm', 't.bin', 6144, 80], leela: ['leela', 'leela.bin', 'nets.wasm', 'lt.bin', 7168, 80],
  'big-r': ['big', 'big4.bin', 'big-r.wasm', 'bt.bin', 7168, 6], big: ['big', 'big4.bin', 'big.wasm', 'bt.bin', 7168, 6]
};
for (const c of want.length ? want : Object.keys(CASES)) {
  const [name, file, wasm, inp, size, count] = CASES[c], N = bun ? Math.min(count, 4) : count, b = fs.readFileSync(W + file), I = fs.readFileSync(W + inp), all = new Float32Array(N * 4352), out = T + c + '.out';
  const levels = fs.existsSync(W + file + '.levels.json') ? JSON.parse(fs.readFileSync(W + file + '.levels.json')) : {}, mod = new WebAssembly.Module(fs.readFileSync(W + wasm));
  { const x = new WebAssembly.Instance(mod, {}).exports; if (x.room) x.room(); const p = x.alloc(b.length); new Uint8Array(x.memory.buffer, p, b.length).set(b);
    for (const k in levels) new Int8Array(x.memory.buffer, x.levels(+k), levels[k].length).set(levels[k]); const f = b.readInt32LE(0); if (name === 'big') x.init_big(p); else x['init_' + name](p + 16 + 4 * f, p + 16); const pt = x.alloc(size);
    for (let i = 0; i < N; i++) { new Uint8Array(x.memory.buffer, pt, size).set(I.subarray(i * size, (i + 1) * size)); x['run_' + name](pt, 2750); all.set(new Float32Array(x.memory.buffer, x.scores(), 4352), i * 4352) } }
  if (!bun) fs.writeFileSync(out, all);
  const net = openNet(mod, { name, sizes: [b.length], levels }), before = net.memory.buffer; net.into.set(b); const t0 = performance.now(), run = net.start(), t1 = performance.now(); let same = 0, more = '';
  for (let i = 0; i < N; i++) same += Buffer.compare(Buffer.from(run(I.subarray(i * size, (i + 1) * size)).buffer), Buffer.from(all.buffer, i * 17408, 17408)) === 0;
  const ms = (performance.now() - t1) / N, far = (f, what) => { if (!fs.existsSync(f)) return ''; const q = fs.readFileSync(f), n = Math.min(N, q.length / 17408), v = new Float32Array(q.buffer.slice(q.byteOffset, q.byteOffset + n * 17408)); let d = 0; for (let i = 0; i < v.length; i++) d = Math.max(d, Math.abs(v[i] - all[i])); return `, largest difference from ${what} ${d.toPrecision(2)} (${n} positions)` };
  if (bun) more = far(out, 'Node'); else if (c === 'big') more = far(T + 'big-r.out', 'the relaxed kernel') + far(W + 'bo.bin', 'w/bo.bin'); else if (c === 'big-r') more = far(W + 'bo.bin', 'w/bo.bin');
  console.log(`${c}: nets.js gives exactly the plain answers ${same} of ${N}${more} | memory ${mb(net.memory.buffer.byteLength)} MB for a file of ${mb(b.length)}, grown again later: ${net.memory.buffer !== before} | first run ${(t1 - t0).toFixed(0)} ms, then ${ms.toFixed(0)}`);
}
