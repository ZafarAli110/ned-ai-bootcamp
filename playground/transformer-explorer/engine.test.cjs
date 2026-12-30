const test = require("node:test");
const assert = require("node:assert/strict");
const {
  model,
  forward,
  backward,
  update,
  batch,
  data,
} = require("./engine.js");
const close = (a, b, tolerance = 1e-8) =>
  assert.ok(Math.abs(a - b) < tolerance, a + " vs " + b);
test("No duplicated tickets across splits, both questions for every pair", () => {
  const all = Object.values(data).flat();
  assert.equal(new Set(all.map((e) => e.ids.join())).size, 144);
  assert.equal(all.length, 144);
});
test("Every share is normalized and causal masking is exact", () => {
  for (const type of ["Encoder", "Decoder", "Both"]) {
    const g = forward(model({ type, layers: 2 }), data.train[0]);
    for (const s of g.stages.filter((s) => s.title === "Attention"))
      for (const head of s.heads) {
        head.weights.forEach((row, i) => {
          close(
            row.reduce((total, n) => total + n.v, 0),
            1,
          );
          if (s.causal) for (const n of row.slice(i + 1)) assert.equal(n.v, 0);
        });
      }
  }
});
test("Finite differences agree with gradients for every two-stream table", () => {
  const m = model({ type: "Both", pre: true }),
    e = data.train[1],
    g = backward(forward(m, e));
  for (const [key, rows] of Object.entries(m.w)) {
    const old = rows[0][0],
      eps = 1e-6;
    rows[0][0] = old + eps;
    const high = forward(m, e).loss.v;
    rows[0][0] = old - eps;
    const low = forward(m, e).loss.v;
    rows[0][0] = old;
    close(g.params[key][0][0].g, (high - low) / (2 * eps), 1e-6);
  }
});
test("Cached and recomputed next-token scores match at every position", () => {
  for (const pre of [true, false]) {
    const m = model({ layers: 2, pre }),
      ids = data.train[0].ids.slice();
    let kv = forward(m, { ids }).kv;
    while (ids.length < 12) {
      ids.push(ids.length % 7);
      const g = forward(m, { ids }, kv),
        full = forward(m, { ids });
      kv = g.kv;
      g.logits.forEach((n, i) => close(n.v, full.logits[i].v));
    }
  }
});
test("Frozen rows never move. Mini-batch SGD uses mean gradients", () => {
  const m = model({ freeze: true }),
    old = structuredClone(m.w);
  const graphs = batch(m, 4).map((e) => backward(forward(m, e)));
  update(m, graphs, 0.05, "SGD");
  assert.deepEqual(m.w.Word, old.Word);
  close(
    m.w.Output[0][0],
    old.Output[0][0] -
      (0.05 * graphs.reduce((sum, g) => sum + g.params.Output[0][0].g, 0)) / 4,
  );
});
test("An unstable update leaves the entire model and optimizer untouched", () => {
  const m = model(),
    saved = structuredClone(m);
  const g = backward(forward(m, data.train[0]));
  assert.equal(update(m, [g], 1e9, "Adam"), false);
  assert.deepEqual(m, saved);
});
