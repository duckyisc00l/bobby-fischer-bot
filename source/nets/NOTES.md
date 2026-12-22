# The second network in the browser

**Build** (buildsite.py): `sys.path.insert(0, 'port'); from cut import build`, then
`v = build('site/net', [dict(name='maia', file='w/maia3.bin', wasm=['w/nets.wasm']), dict(name='big', file='w/big4.bin', wasm=['w/big-r.wasm', 'w/big.wasm'])])`.
It cuts the weights into parts of 12 MB, reads `big4.bin.levels.json`, fills in worker.js and removes parts of earlier builds. Delete the old `net.bin`, `net.js`, `net.wasm` by hand.

**Page**: inline planes.js and page.js (after eng.js). In think2.js, `startNet` becomes
`brain = startNets('net/worker.js?v=' + v, b => ld.textContent = b.loading ? … b.loading.p + '%' … : '')`, and in `bigHuman` `const { m, l } = await brain.ask(t, leelaPlanes(mv, E3))`
(waits 6 s at most; `brain.ask(t, null)` asks Maia alone). `m` and `l` have the same move numbering; `null` means no answer.

**Messages**, if you talk to worker.js yourself. To it: `{id, t, p}`, id from 1 up; without `p` only Maia answers. From it:

| message | meaning |
|---|---|
| `{p: 0..99, name}` | downloading; with `stored: 1` the part was already on this device |
| `{ready: 1, only: 'maia'}` | Maia answers, the big one is on its way |
| `{ready: 1}` | both answer |
| `{ready: 1, only: 'maia', lost: 'big', net, why}` | the big one is not coming this time; `net: 1` if the download is to blame, otherwise the device (memory, `worker.js?small`) |
| `{bad: 1, net, why}` | nothing can answer |
| `{id, m}`, then `{id, l}` | Maia's answer first, the big one's when it is done; an answer is complete once `l` has come |
| `{id, m, l: null}` | complete, without the big one |

**Trees**: `python3 export_trees.py out.json model0.txt model1.txt …`, then `treeScore(JSON, rows)`; for models with one score per row, without categories.

**Tested** (test_planes.py, test_node.js, test_worker.py, test_memory.py, test_bun.py, test_trees.py; run test_node.js before the worker tests)
- planes.js = Python reference on 6,150 positions of 945 games (825 of them Fischer's), and on all 120 inputs in w/bt.bin.
- Chromium, real 98.3 MB network: 6 of 6 positions exactly as in Node, second visit without any request for weights. 14 scenarios in all (first and later visits, interruptions, missing files, no or full storage, no memory, a new version, a killed page); every check passed.
- Safari's JavaScript engine (through bun): same answers with both kernels, peak 164 MB for 116 MB of weights.
- trees.js: largest difference from LightGBM 0.00000008.

**Good to know**
- Memory of the page process in Chromium: 165 MB at most while loading, 147 MB afterwards. The site as it is today takes 250 to 270 MB without the big network.
- Not tested: a real iPhone or Safari itself.
- The reference calls a position repeated when only the pieces are the same; Leela also wants the same castling and en passant rights. This differs in 1 of 67,338 Fischer positions.
- page.js leaves the big network out for three days if two visits were killed while loading it, and for the rest of a visit if it was too slow twice.
- The page keeps the board shut until both networks are ready (`gate` in think3.js) and calls `brain.again()` by itself after a broken download.
