# Cuts the weight files into parts and fills in worker.js. For buildsite.py:
#   sys.path.insert(0, 'port'); from cut import build
#   version = build('site/net', [dict(name='maia', file='w/maia3.bin', wasm=['w/nets.wasm']),
#                                dict(name='big', file='w/big4.bin', wasm=['w/big-r.wasm', 'w/big.wasm'])])
#   and the page starts new Worker('net/worker.js?v=' + version)
import hashlib, json, os, re
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
def build(out, nets, part=12_000_000):
    """The small network first. wasm: its kernels, the best one first (the browser takes the first it can run); they must export
    init_<name> and run_<name>. The tables for levels() are read from <file>.levels.json if there is one.
    Weights and kernels get their hash in the file name: somebody who is downloading while a new version is published must
    get a "not found", never a mixture of two networks."""
    os.makedirs(out, exist_ok=True); L = []; files = {}; read = lambda f: open(f, 'rb').read(); tag = lambda *b: hashlib.sha256(b''.join(b)).hexdigest()[:10]
    for n in nets:
        b = read(n['file']); v = tag(b, str(part).encode()); net = dict(name=n['name'], v=v, wasm=[], parts=[], sizes=[])
        for w in n['wasm']: k = read(w); f = os.path.basename(w).replace('.wasm', f'-{tag(k)}.wasm'); files[f] = k; net['wasm'].append(f)
        for i in range(0, len(b), part): f = f"{n['name']}-{v}-{i // part}.bin"; files[f] = memoryview(b)[i:i + part]; net['parts'].append(f); net['sizes'].append(len(files[f]))
        if os.path.exists(n['file'] + '.levels.json'): net['levels'] = json.loads(read(n['file'] + '.levels.json'))
        L.append(net)
    for f in os.listdir(out):        # what an earlier build has left here
        if re.fullmatch(r'[\w-]+-[0-9a-f]{10}(-\d+\.bin|\.wasm)', f) and f not in files: os.remove(f'{out}/{f}')
    m = json.dumps(L, separators=(',', ':')).encode(); files['nets.js'] = read(HERE + 'nets.js'); w = read(HERE + 'worker.js'); v = tag(files['nets.js'], w, m)
    files['worker.js'] = w.replace(b'__VER__', v.encode()).replace(b'__NETS__', m)
    for f, b in files.items(): open(f'{out}/{f}', 'wb').write(b)
    return v
