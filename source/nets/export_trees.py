# Packs LightGBM models into one small JSON file for trees.js. Several models are averaged.
# usage: export_trees.py OUT.json MODEL.txt [MODEL.txt ...]      the text files come from Booster.save_model
#
# {"models": how many, "features": how many numbers a row needs, "step": what one unit of a leaf is worth, "nodes": [...]}
# nodes holds the trees one after another, each from the top down, the left branch before the right one, two numbers a node:
#   inner node: feature * 8 + rule, threshold      (rule: 1 = missing goes left, +2 = zero counts as missing, +4 = NaN counts as missing)
#   leaf:       -1, value / step
import json, math, re, sys
def pack(texts, error=1e-6):
    """error: how far rounding the leaves may move a score at most. The thresholds are kept exactly."""
    models = [re.split(r'\nTree=\d+\n', t.replace('\r', '').split('\nend of trees')[0]) for t in texts]; nodes = []; features = set(); step = 10.0 ** math.floor(math.log10(2 * error / max(len(m) - 1 for m in models)))
    for head, *trees in models:
        info = dict(l.split('=', 1) for l in head.split('\n') if '=' in l); features.add(int(info['max_feature_idx']) + 1)
        assert info['num_tree_per_iteration'] == '1' and 'average_output' not in head, 'only models with one score per row, and no random forests'
        for t in trees:
            d = dict(l.split('=', 1) for l in t.split('\n') if '=' in l); get = lambda k, f: [f(x) for x in d.get(k, '').split()]
            assert d.get('num_cat', '0') == '0' and d.get('is_linear', '0') == '0', 'categories and linear trees are not supported'
            f, th, rule, left, right, leaf = get('split_feature', int), get('threshold', float), get('decision_type', int), get('left_child', int), get('right_child', int), get('leaf_value', float)
            todo = [0 if len(leaf) > 1 else -1]
            while todo:
                n = todo.pop()
                if n < 0: nodes += [-1, round(leaf[~n] / step)]
                else: nodes += [f[n] * 8 + (rule[n] >> 1 & 7), th[n]]; todo += [right[n], left[n]]
    assert len(features) == 1, f'the models were trained with different numbers of features: {features}'
    return dict(models=len(models), features=features.pop(), step=step, nodes=nodes)
if __name__ == '__main__':
    m = pack([open(f).read() for f in sys.argv[2:]]); s = json.dumps(m, separators=(',', ':'), allow_nan=False); open(sys.argv[1], 'w').write(s)
    print(sys.argv[1], m['models'], 'models,', m['nodes'][::2].count(-1), 'leaves,', len(s), 'bytes')
