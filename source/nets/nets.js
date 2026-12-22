// One network in a WebAssembly memory of its own, so that a network we have to give up on can be thrown away whole.
// For worker.js; works in Node too.
//   n = openNet(module, net)   net is a line of the manifest: {name, sizes, levels}. Takes all the memory the network will ever need, or throws
//   n.into                     the place for its weight file, which is used right there, without a copy
//   run = n.start()            run(input bytes) -> Float32Array(4352)
function openNet(module, { name, sizes, levels = {} }) {
  const x = new WebAssembly.Instance(module, {}).exports, size = name === 'maia' ? 64 * 96 : 64 * 112, bytes = sizes.reduce((a, b) => a + b);
  // Grow once, while the memory is still empty: Safari may do it by copying the whole memory to a bigger place.
  // 6 MB more than the file for the kernel's own work space. Throws a RangeError when the browser says no.
  x.memory.grow(Math.ceil(bytes / 65536) + 96);
  if (x.room && !x.room()) throw Error('no memory');
  const input = x.alloc(size), at = input && x.alloc(bytes);
  if (!at) throw Error('no memory');
  return {
    memory: x.memory, into: new Uint8Array(x.memory.buffer, at, bytes),
    start() {
      const floats = new Int32Array(x.memory.buffer, at, 1)[0];
      for (const bits in levels) new Int8Array(x.memory.buffer, x.levels(+bits), levels[bits].length).set(levels[bits]);
      // big.wasm finds its way from the start of the file; nets.wasm is told where the 8-bit weights and the floats are
      if (!(x.init_big ? x.init_big(at) : x['init_' + name](at + 16 + 4 * floats, at + 16))) throw Error('no memory');
      if (x.qend() !== at + bytes) throw Error('the weights do not fit the kernel');
      const run = data => {
        new Uint8Array(x.memory.buffer, input, size).set(data);
        x['run_' + name](input, 2750);   // the second number is a rating, which only Maia takes
        return new Float32Array(x.memory.buffer, x.scores(), 4352).slice();
      };
      // the first run is the slowest (the browser is still compiling), so have it now
      if (!run(new Uint8Array(size)).every(v => isFinite(v))) throw Error('the network gives nonsense');
      return run;
    }
  };
}
