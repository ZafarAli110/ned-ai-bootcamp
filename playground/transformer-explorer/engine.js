// A scalar computation graph. Each edge remembers its local derivative.
// The same numbers drive the classroom inspector and the optimizer.
const Transformer = (() => {
  const words = ["Ali", "Sara", "Noor", "pizza", "rice", "soup", "cake"];
  const range = (n, f) => Array.from({ length: n }, (_, i) => f(i));
  function random(seed) {
    return () =>
      (seed = (Math.imul(1664525, seed) + 1013904223) >>> 0) / 4294967296;
  }
  const defaults = {
    type: "Decoder",
    width: 4,
    heads: 2,
    layers: 1,
    seed: 42,
    position: true,
    mask: true,
    off: [],
    freeze: false,
    pre: false,
  };
  function model(options = {}) {
    const c = { ...defaults, ...options },
      rng = random(c.seed),
      w = {},
      d = c.width;
    function matrix(name, rows, cols) {
      w[name] = range(rows, () =>
        range(cols, () => (rng() * 2 - 1) * Math.sqrt(6 / (rows + cols))),
      );
    }
    matrix("Word", words.length, d);
    matrix("Position", 12, d);
    for (const side of ["Encoder", "Decoder"]) {
      if (c.type !== "Both" && c.type !== side) continue;
      for (let i = 1; i <= c.layers; i++) {
        const id = side[0] + i;
        for (const kind of side === "Decoder" && c.type === "Both"
          ? ["Self", "Cross"]
          : ["Self"]) {
          for (const p of ["Q", "K", "V", "O"])
            matrix(id + " " + kind + " W" + p, d, d);
        }
        matrix(id + " Expand", d, 2 * d);
        matrix(id + " Compress", 2 * d, d);
      }
    }
    matrix("Output", d, words.length);
    return { c, w, t: 0, state: {} };
  }
  // A ticket has two different customers with two different food orders.
  const data = { train: [], validation: [], test: [] };
  for (let a = 0; a < 3; a++)
    for (let b = 0; b < 3; b++)
      for (let x = 3; x < 7; x++)
        for (let y = 3; y < 7; y++) {
          if (a === b || x === y) continue;
          const fold = (a * 3 + b + x * 3 + y) % 8;
          const split =
            fold === 0 ? "test" : fold === 1 ? "validation" : "train";
          for (const who of [a, b])
            data[split].push({
              ids: [a, x, b, y, who],
              target: who === a ? x : y,
            });
        }
  function forward(m, example, cache = null) {
    const { c, w } = m,
      d = c.width,
      h = d / c.heads,
      stages = [],
      tape = [],
      params = {},
      kv = {};
    function node(v, op = "", args = [], partials = []) {
      const n = { v, op, args, partials, g: 0, id: tape.length };
      tape.push(n);
      return n;
    }
    const constant = (v) => node(v, "constant");
    function label(rows, name) {
      rows.forEach((row, i) =>
        row.forEach((n, j) => {
          if (!n.name) n.name = name + " [" + i + ", " + j + "]";
        }),
      );
      return rows;
    }
    for (const [key, rows] of Object.entries(w))
      params[key] = label(
        rows.map((row) => row.map((v) => node(v, "parameter"))),
        key,
      );
    const sum = (args) =>
      node(
        args.reduce((total, n) => total + n.v, 0),
        "+",
        args,
        args.map(() => 1),
      );
    const mul = (a, b) => node(a.v * b.v, "×", [a, b], [b.v, a.v]);
    const sub = (a, b) => node(a.v - b.v, "−", [a, b], [1, -1]);
    const div = (a, b) =>
      node(a.v / b.v, "÷", [a, b], [1 / b.v, -a.v / b.v ** 2]);
    const sqrt = (a) => node(Math.sqrt(a.v), "√", [a], [0.5 / Math.sqrt(a.v)]);
    const exp = (a) => node(Math.exp(a.v), "exp", [a], [Math.exp(a.v)]);
    const dot = (a, b) => sum(a.map((n, i) => mul(n, b[i])));
    const mm = (a, b) =>
      a.map((row) =>
        range(b[0].length, (j) =>
          dot(
            row,
            b.map((r) => r[j]),
          ),
        ),
      );
    const add = (a, b) =>
      a.map((row, i) => row.map((n, j) => sum([n, b[i][j]])));
    function norm(rows) {
      return rows.map((row) => {
        const mean = div(sum(row), constant(d)),
          centered = row.map((n) => sub(n, mean));
        const variance = div(sum(centered.map((n) => mul(n, n))), constant(d));
        const scale = sqrt(sum([variance, constant(1e-5)]));
        return centered.map((n) => div(n, scale));
      });
    }
    function soft(row) {
      // A fixed shift cancels between numerator and denominator, keeping exp safe.
      const shift = constant(Math.max(...row.filter(Boolean).map((n) => n.v)));
      const nums = row.map((n) => (n ? exp(sub(n, shift)) : constant(0))),
        total = sum(nums);
      return nums.map((n, i) => (row[i] ? div(n, total) : n));
    }
    let ids, block;
    function show(title, rows, key = null, meta = {}) {
      label(rows, block + " " + title);
      stages.push({ title, rows, key, block, ids, ...meta });
      return rows;
    }
    function attention(input, source, sourceIds, prefix, causal) {
      const project = (name, rows, tokens) =>
        show(
          name,
          mm(rows, params[prefix + " W" + name[0]]),
          prefix + " W" + name[0],
          { ids: tokens },
        );
      const q = project("Query", input, ids);
      let k = project("Key", source, sourceIds),
        v = project("Value", source, sourceIds);
      if (cache) {
        k = cache[prefix].k.map((r) => r.map(constant)).concat(k);
        v = cache[prefix].v.map((r) => r.map(constant)).concat(v);
      }
      kv[prefix] = {
        k: k.map((r) => r.map((n) => n.v)),
        v: v.map((r) => r.map((n) => n.v)),
      };
      const heads = range(c.heads, (index) => {
        const part = (row) => row.slice(index * h, (index + 1) * h);
        const raw = q.map((row) => k.map((key) => dot(part(row), part(key))));
        const scaled = raw.map((row) =>
          row.map((n) => div(n, constant(Math.sqrt(h)))),
        );
        const masked = scaled.map((row, i) =>
          row.map((n, j) => (causal && j > i + k.length - q.length ? null : n)),
        );
        const weights = masked.map(soft);
        const mixed = mm(weights, v.map(part));
        return { raw, scaled, masked, weights, mixed };
      });
      for (const [title, field] of [
        ["Dot products", "raw"],
        ["Scaled scores", "scaled"],
        ["Attention", "weights"],
        ["Weighted values", "mixed"],
      ]) {
        const matrices = heads.map((head, i) =>
          label(head[field], prefix + " head " + (i + 1) + " " + title),
        );
        show(title, matrices[0], null, {
          matrices,
          heads,
          sourceIds,
          causal,
          field,
        });
      }
      const joined = show(
        "Join heads",
        q.map((_, i) =>
          heads.flatMap((head, index) =>
            head.mixed[i].map((n) => (c.off.includes(index) ? constant(0) : n)),
          ),
        ),
      );
      return show(
        "Projection",
        mm(joined, params[prefix + " WO"]),
        prefix + " WO",
      );
    }
    function stack(side, tokens, memory) {
      ids = tokens;
      block = side + " input";
      const emb = show(
        "Tokens",
        ids.map((i) => params.Word[i]),
        "Word",
      );
      const pos = show(
        "Position",
        ids.map(
          (_, i) => params.Position[i + (cache ? example.ids.length - 1 : 0)],
        ),
        "Position",
      );
      let x = show("Embedding sum", c.position ? add(emb, pos) : emb);
      for (let i = 1; i <= c.layers; i++) {
        const id = side[0] + i;
        function residual(kind, fn) {
          block = id + " " + kind;
          const input = c.pre ? show("Normalize", norm(x)) : x;
          x = show("Residual", add(x, fn(input)));
          if (!c.pre) x = show("Normalize", norm(x));
        }
        residual("Self", (input) =>
          attention(
            input,
            input,
            ids,
            id + " Self",
            side === "Decoder" && c.mask,
          ),
        );
        if (memory)
          residual("Cross", (input) =>
            attention(
              input,
              memory,
              example.ids.slice(0, 4),
              id + " Cross",
              false,
            ),
          );
        residual("Network", (input) => {
          const wide = show(
            "Expand",
            mm(input, params[id + " Expand"]),
            id + " Expand",
          );
          const active = show(
            "ReLU",
            wide.map((row) =>
              row.map((n) =>
                node(Math.max(0, n.v), "ReLU", [n], [Number(n.v > 0)]),
              ),
            ),
          );
          return show(
            "Compress",
            mm(active, params[id + " Compress"]),
            id + " Compress",
          );
        });
      }
      return x;
    }
    const tokens = example.ids;
    let result;
    if (c.type === "Both") {
      const memory = stack("Encoder", tokens.slice(0, 4));
      result = stack("Decoder", tokens.slice(4), memory);
    } else result = stack(c.type, cache ? tokens.slice(-1) : tokens);
    block = "Readout";
    ids = ids.slice(-1);
    const logits = show(
      "Scores",
      mm(result.slice(-1), params.Output),
      "Output",
    )[0];
    const probabilities = show("Probabilities", [soft(logits)])[0];
    const target = example.target;
    // Stable negative log probability, even for very unlikely answers.
    let loss;
    if (target != null) {
      const max = constant(Math.max(...logits.map((n) => n.v)));
      const denom = sum(logits.map((n) => exp(sub(n, max))));
      loss =
        probabilities[target].v > 1e-100
          ? node(
              -Math.log(probabilities[target].v),
              "−ln",
              [probabilities[target]],
              [-1 / probabilities[target].v],
            )
          : sum([
              node(Math.log(denom.v), "ln", [denom], [1 / denom.v]),
              sub(max, logits[target]),
            ]);
      show("Loss", [[loss]]);
    }
    return { tape, params, stages, loss, probabilities, logits, kv };
  }
  function backward(graph) {
    for (const n of graph.tape) n.g = 0;
    graph.loss.g = 1;
    for (let i = graph.tape.length - 1; i >= 0; i--) {
      const n = graph.tape[i];
      n.args.forEach((arg, j) => (arg.g += n.g * n.partials[j]));
    }
    return graph;
  }
  function change(m, key, i, j, g, rate, optimizer) {
    const id = [key, i, j].join(":"),
      old = m.w[key][i][j],
      [a, b, count] = m.state[id] || [0, 0, 0];
    const first = 0.9 * a + 0.1 * g,
      second = 0.999 * b + 0.001 * g * g,
      t = count + 1;
    const mean = first / (1 - 0.9 ** t),
      variance = second / (1 - 0.999 ** t);
    const frozen =
      (m.c.freeze && ["Word", "Position"].includes(key)) ||
      (!m.c.position && key === "Position");
    const delta = frozen
      ? 0
      : rate * (optimizer === "Adam" ? mean / (Math.sqrt(variance) + 1e-8) : g);
    return {
      id,
      old,
      g,
      a,
      b,
      first,
      second,
      t,
      mean,
      variance,
      frozen,
      delta,
      value: old - delta,
    };
  }
  function update(m, graphs, rate, optimizer) {
    // Validate the whole step before changing any entry. A large learning rate
    // can produce an unusable model even if the previous prediction was finite.
    const pending = [];
    for (const [key, rows] of Object.entries(m.w))
      rows.forEach((row, i) =>
        row.forEach((_, j) => {
          const g =
            graphs.reduce((s, graph) => s + graph.params[key][i][j].g, 0) /
            graphs.length;
          const step = change(m, key, i, j, g, rate, optimizer);
          pending.push({ step, row, j });
        }),
      );
    if (
      pending.some(
        ({ step }) =>
          !Number.isFinite(step.value) || Math.abs(step.value) > 1000,
      )
    )
      return false;
    for (const { step, row, j } of pending) {
      if (!step.frozen && optimizer === "Adam")
        m.state[step.id] = [step.first, step.second, step.t];
      row[j] = step.value;
    }
    m.t++;
    return true;
  }
  function batch(m, size) {
    const rng = random(m.c.seed + Math.imul(m.t, 104729));
    return range(size, () => data.train[Math.floor(rng() * data.train.length)]);
  }
  return {
    words,
    model,
    forward,
    backward,
    change,
    update,
    data,
    batch,
    range,
  };
})();
if (typeof module !== "undefined") module.exports = Transformer;
