# Checks trees.js and export_trees.py against LightGBM itself, with small lambdarank models trained here on random numbers.
import sys, os, json, subprocess, warnings; sys.dont_write_bytecode = True; warnings.filterwarnings('ignore'); HERE = os.path.dirname(os.path.abspath(__file__)) + '/'; sys.path.insert(0, HERE); T = HERE + 'tmp/'; os.makedirs(T, exist_ok=True)
import numpy as np, lightgbm as lgb
JS = "const fs=require('fs'),[,,m,x,o]=process.argv,f=new Function(fs.readFileSync('%strees.js','utf8')+';return treeScore')(),M=JSON.parse(fs.readFileSync(m)),b=fs.readFileSync(x),v=new Float64Array(b.buffer.slice(b.byteOffset,b.byteOffset+b.length)),n=M.features,R=[];for(let i=0;i<v.length;i+=n)R.push(Array.from(v.subarray(i,i+n)));const t=performance.now(),s=f(M,R);console.log((performance.now()-t).toFixed(1));fs.writeFileSync(o,Float64Array.from(s))" % HERE
bad = 0; rng = np.random.RandomState(4)
def data(n, F, nan):
    X = rng.randn(n, F); X[:, 1] = rng.randint(-2, 4, n); X[:, 2] = (rng.rand(n) < .3) * rng.rand(n); X[:, 3] = np.round(X[:, 3], 1); X[rng.rand(n, F) < .15] = 0
    if nan: X[rng.rand(n, F) < .12] = np.nan
    return X
def compare(name, B, X):
    global bad; files = []
    for i, b in enumerate(B): files.append(f'{T}model{i}.txt'); b.save_model(files[-1])
    out = subprocess.run([sys.executable, '-B', HERE + 'export_trees.py', T + 'trees.json', *files], check=True, capture_output=True, text=True).stdout.split('trees.json ')[1].strip()
    M = json.load(open(T + 'trees.json')); N = M['nodes']; kinds = sorted({N[i] & 7 for i in range(0, len(N), 2) if N[i] >= 0}); th = [(N[i] >> 3, N[i + 1]) for i in range(0, len(N), 2) if N[i] >= 0]
    E = data(len(th[:600]), X.shape[1], False)       # rows right on a threshold, or a hair beside it, and other awkward numbers
    for r, (f, t) in zip(E, th): r[f] = [t, np.nextafter(t, 9e9), np.nextafter(t, -9e9)][rng.randint(3)]
    Z = data(300, X.shape[1], True); Z[rng.rand(*Z.shape) < .5] = 0; Z[rng.rand(*Z.shape) < .2] = -0.; Z[rng.rand(*Z.shape) < .1] = 1e-36; Z[rng.rand(*Z.shape) < .1] = -9e-36; Z[rng.rand(*Z.shape) < .1] = 2e-35; Z[rng.rand(*Z.shape) < .1] = -2e-35; Z[rng.rand(*Z.shape) < .02] = 1e30
    for what, Q in (('ordinary rows', X[:1500]), ('on and beside the thresholds', E), ('zeros, tiny numbers, NaN', Z)):
        if not len(Q): continue
        Q.astype('<f8').tofile(T + 'rows.bin'); ms = subprocess.run(['node', '-e', JS, '-', T + 'trees.json', T + 'rows.bin', T + 'scores.bin'], check=True, capture_output=True, text=True).stdout.strip()
        d = np.abs(np.fromfile(T + 'scores.bin') - np.mean([b.predict(Q, raw_score=True, num_threads=1) for b in B], 0)).max(); bad += not d < 1e-5; print(f'{name}, {what}: {len(Q)} rows, largest difference {d:.1e}, {ms} ms', flush=True)
    print(f'   {out}; missing-value rules in use {kinds}')
def train(X, seed=0, rounds=25, **k):
    n = len(X) // 10 * 10; y = np.zeros(n); s = np.nan_to_num(X[:n, 0]) + np.nan_to_num(X[:n, 1]) * .5 + rng.randn(n); [y.__setitem__(i + int(np.argmax(s[i:i + 10])), 1) for i in range(0, n, 10)]
    p = dict(objective='lambdarank', num_leaves=7, learning_rate=.1, min_data_in_leaf=10, verbose=-1, num_threads=1, seed=seed, feature_fraction=.7); p.update(k); return lgb.train(p, lgb.Dataset(X[:n], y, group=[10] * (n // 10)), rounds)
X, Y = data(1500, 8, False), data(1500, 8, True)
compare('no missing values', [train(X)], X); compare('NaN in the training data', [train(Y), train(Y, 1)], Y); compare('zero counts as missing', [train(X, 2, zero_as_missing=True)], X)
compare('NaN and zero_as_missing', [train(Y, 3, zero_as_missing=True)], Y); compare('missing values switched off', [train(Y, 4, use_missing=False)], Y); compare('four different models averaged', [train(X), train(Y, 1, 60, num_leaves=31), train(X, 2, zero_as_missing=True), train(Y, 4, 10, use_missing=False)], Y)
compare('nothing to split', [train(np.zeros((200, 8)), 0, 3), train(X, 5)], X)
Q = data(3000, 120, False); compare('the size used for Fischer: 3 models, 180 trees of 7 leaves, 120 numbers a row', [train(Q, s, 180, learning_rate=.03, feature_fraction=.35, min_data_in_leaf=60) for s in range(3)], Q)
for f in os.listdir(T):
    if f in ('trees.json', 'rows.bin', 'scores.bin') or f.startswith('model'): os.remove(T + f)
print('ALL WITHIN 1e-5' if not bad else f'FAILED: {bad}'); sys.exit(bad > 0)
