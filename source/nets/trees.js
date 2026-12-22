// Scores rows of numbers with the decision trees packed by export_trees.py. For each row: the average of what LightGBM's
// Booster.predict (raw score) gives for the packed models. Missing numbers (NaN, undefined) follow LightGBM's rules.
//   treeScore(model, [[…], […]]) -> [score, score]     model is the JSON file, already parsed
function treeScore(model, rows) {
  const N = model.nodes;
  if (!model.right) {   // once per model: where the right branch of each inner node starts, and where each tree starts
    const right = model.right = new Int32Array(N.length), top = model.top = []; let i = 0;
    const walk = () => { const at = i; i += 2; if (N[at] >= 0) { walk(); right[at] = i; walk() } };
    while (i < N.length) { top.push(i); walk() }
  }
  return rows.map(row => {
    let sum = 0;
    for (let i of model.top) {
      while (N[i] >= 0) {
        const rule = N[i] & 7; let v = +row[N[i] >> 3];
        if (Math.abs(v) <= 1.0000000180025095e-35 || v !== v && !(rule & 4)) v = 0;   // LightGBM takes numbers this small for zero
        const missing = rule & 4 ? v !== v : rule & 2 && v === 0;
        i = (missing ? rule & 1 : v <= N[i + 1]) ? i + 2 : model.right[i];
      }
      sum += N[i + 1];
    }
    return sum * model.step / model.models;
  });
}
