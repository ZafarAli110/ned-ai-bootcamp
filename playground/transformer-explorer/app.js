const { model, words, forward, backward, update, change, data, batch, range } =
  Transformer;
const app = document.getElementById("app"),
  modal = document.getElementById("modal");
const fmt = (n) =>
  n !== 0 && Math.abs(n) < 0.0001 ? n.toExponential(3) : String(+n.toFixed(5));
const pct = (n) => (100 * n).toFixed(1) + "%";
const btn = (label, action, active = false, cls = "") =>
  `<button class="${cls} ${active ? "active" : ""}" data-act="${action}">${label}</button>`;
const select = (label, key, options, value) =>
  `<label>${label}<select data-set="${key}">${options.map((option) => `<option ${String(option) === String(value) ? "selected" : ""}>${option}</option>`).join("")}</select></label>`;
const tabs = (names, key, selected) =>
  `<div class="row tabs">${names.map((name) => btn(name, key + ":" + name, name === selected, "tiny")).join("")}</div>`;
const color = (n, scale = 1, base = "var(--brand)") =>
  "color-mix(in srgb, " +
  (n < 0 ? "var(--warm)" : base) +
  " " +
  (5 + Math.min(1, Math.abs(n) / scale) * 31) +
  "%, var(--paper))";
const names = (ids) => ids.map((i) => words[i]);
const count = () => Object.values(m.w).flat(2).length;
const info = {
  Tokens: [
    "Words become numbers",
    "Each word on this order ticket is one token. Its ID selects a row of learned numbers called an embedding. Both copies of Ali use the same row.",
    "X = word_table[ids]",
  ],
  Position: [
    "Where does each word sit?",
    "A separate table stores one row for each position, starting at zero. Turn positions off in Settings and compare the two copies of a name.",
    "P = positions[:len(ids)]",
  ],
  "Embedding sum": [
    "Combine identity and position",
    "Add matching cells. A repeated name now has different numbers at different positions.",
    "X = X + P",
  ],
  Query: [
    "What should I look for?",
    "A query is a list of numbers used to compare this token with others. Multiply its input row by each column of learned weights, then add the products.",
    "Q = X @ Wq",
  ],
  Key: [
    "What can match a query?",
    "A key describes a token for matching. Every token uses the same key weights in this block. In cross-attention the keys come from the encoder.",
    "K = source @ Wk",
  ],
  Value: [
    "What information can travel?",
    "A value carries the numbers that will be mixed together. Keys decide matches with queries. Values supply the content.",
    "V = source @ Wv",
  ],
  "Dot products": [
    "Compare a query with each key",
    "A head uses its own slice of each row. Multiply matching numbers from the query and key, then add. This sum is their dot product.",
    "scores = Q_head @ K_head.T",
  ],
  "Scaled scores": [
    "Keep large scores in check",
    "Divide each match by the square root of the number of entries per head. This helps stop a single score dominating too easily.",
    "scaled = scores / math.sqrt(head_width)",
  ],
  Attention: [
    "Who looks where?",
    "Each row asks how much information to take from each column. Softmax turns the visible scores into shares that add to 100%. Select a cell to trace its calculation.",
    "weights = torch.softmax(masked_scores, dim=-1)",
  ],
  "Weighted values": [
    "Mix the information",
    "Multiply each value by its attention share and add down the column. This produces a new row for each query.",
    "mixed = weights @ V_head",
  ],
  "Join heads": [
    "Put the views together",
    "Heads compare different groups of numbers in parallel. Join their results side by side. Disabled heads contribute zeros.",
    "joined = torch.cat(head_outputs, dim=-1)",
  ],
  Projection: [
    "Let the heads interact",
    "A learned table mixes the joined columns back into one row per token.",
    "output = joined @ Wo",
  ],
  Residual: [
    "Keep a direct path",
    "Add the input of this smaller block to its result. During backpropagation both paths contribute to the input gradient.",
    "X = X + output",
  ],
  Normalize: [
    "Rescale each token",
    "Subtract the row average. Divide by the square root of the average squared difference plus 0.00001. This model uses no learned scale or offset.",
    "X = F.layer_norm(X, (X.shape[-1],))",
  ],
  Expand: [
    "Make room for more patterns",
    "Each row passes through the same small neural network. Its first multiplication doubles the number of columns.",
    "wide = X @ W_expand",
  ],
  ReLU: [
    "Keep positive numbers",
    "The activation rule called ReLU replaces negative numbers with zero. We use a slope of zero at zero.",
    "active = torch.relu(wide)",
  ],
  Compress: [
    "Return to the original width",
    "Mix the activated numbers into a row that fits the direct path.",
    "output = active @ W_compress",
  ],
  Scores: [
    "Score each possible word",
    "Multiply the last row by a table with one column for each word. These raw scores are called logits.",
    "logits = X[-1] @ W_output",
  ],
  Probabilities: [
    "Which word comes next?",
    "Softmax divides each exponential by their sum. A common shift prevents overflow without changing the shares.",
    "p = torch.softmax(logits, dim=-1)",
  ],
  Loss: [
    "How surprising was the answer?",
    "Loss measures the penalty for the prediction. Take the negative natural logarithm of the chance assigned to the correct word. A chance of 1 gives zero loss.",
    "loss = -torch.log(p[target])",
  ],
};
function guided() {
  const a = model();
  a.w.Word = [
    [1, 1, 0, 1],
    [0, 1, 1, 0],
    [1, 0, 0, 1],
    [2, 1, 1, 0],
    [0, 0, 1, 2],
    [1, 0, 2, 1],
    [0, 2, 1, 1],
  ];
  a.w.Position = a.w.Position.map((_, i) => [0, 0, i % 2, (i + 1) % 2]);
  for (const key of ["WQ", "WK", "WV"])
    a.w["D1 Self " + key] = range(4, (i) => range(4, (j) => Number(i === j)));
  return a;
}
let mapOpen = false,
  m = guided(),
  mode = "Guided",
  view = "Explore",
  example = data.train[0],
  graphs,
  graph,
  stage = 0,
  row = 4,
  col = 1,
  head = 0,
  phase = "Forward",
  playing = null,
  speed = 1000,
  optimizer = "SGD",
  rate = 0.05,
  size = 1,
  history = [],
  last = null,
  training = false,
  trace = [],
  param = "D1 Self WQ",
  pi = 0,
  pj = 0,
  sample = 0,
  notice = "",
  sub = "Numbers",
  ticket = 0;
let tickets = [];
let generated = [],
  method = "Greedy",
  temperature = 1,
  topK = 7,
  topP = 1,
  useCache = true,
  cache = null;
const current = () => graph.stages[stage];
const matrix = (s) => (s.matrices ? s.matrices[head] : s.rows);
function compute(examples = [example]) {
  tickets = examples;
  graphs = examples.map((e) => forward(m, e));
  sample = 0;
  graph = graphs[0];
  phase = "Forward";
  trace = [];
  last = null;
  stage = Math.min(stage, graph.stages.length - 1);
  if (!m.w[param]) param = Object.keys(m.w).find((k) => k.endsWith("WQ"));
  pi = Math.min(pi, m.w[param].length - 1);
  pj = Math.min(pj, m.w[param][0].length - 1);
  generated = [];
  cache = null;
}
function jump(index) {
  stage = index;
  trace = [];
  const s = current();
  row = s.rows.length - 1;
  col = s.title === "Attention" ? 1 : 0;
  if (s.key) {
    param = s.key;
    pi = 0;
    pj = 0;
  }
}
function reset(next) {
  m = next;
  history = [];
  head = 0;
  notice = "";
  compute();
  jump(graph.stages.findIndex((s) => s.title === "Attention"));
}
reset(m);
function bars(values, labels = words) {
  return (
    '<div class="bars">' +
    values
      .map((v, i) => ({ v, label: labels[i] }))
      .sort((a, b) => b.v - a.v)
      .map(
        ({ v, label }) =>
          `<div class="bar"><div>${label}</div><div><span style="width:${v * 100}%"></span></div><b>${pct(v)}</b></div>`,
      )
      .join("") +
    "</div>"
  );
}
function table(
  rows,
  labels = [],
  columns = [],
  action = "cell",
  percent = false,
  grad = false,
) {
  const number = (n) => (typeof n === "number" ? n : grad ? n.g : n.v);
  const max = percent
    ? 1
    : Math.max(0.000001, ...rows.flat().map((n) => Math.abs(number(n))));
  return `<div class="tablewrap"><table style="min-width:${(rows[0].length + 1) * 55}px"><thead><tr><th>${percent ? "↓ From" : ""}</th>${rows[0].map((_, i) => "<th>" + (columns[i] ?? i) + "</th>").join("")}</tr></thead><tbody>${rows
    .map(
      (r, i) =>
        "<tr><th>" +
        (labels[i] ?? i) +
        "</th>" +
        r
          .map((n, j) => {
            const v = number(n),
              masked = percent && current().heads[head].masked[i][j] === null;
            const selected =
              action === "param"
                ? pi === i && pj === j
                : row === i && col === j;
            return `<td><button title="${masked ? "Hidden future token" : v}" class="cell ${selected ? "sel" : ""}" data-act="${action}:${i}:${j}" style="background:${masked ? "var(--soft)" : color(v, max, "var(--positive)")}">${masked ? "×" : percent ? pct(v) : Math.abs(v) > 999 ? "…" : +v.toFixed(3)}</button></td>`;
          })
          .join("") +
        "</tr>",
    )
    .join("")}</tbody></table></div>`;
}
function rail() {
  let previous = "";
  return (
    '<aside class="card rail">' +
    btn(mapOpen ? "Cell view" : "Full model ↗", "map", mapOpen, "main") +
    '<div class="eyebrow">Model path</div>' +
    graph.stages
      .map((s, i) => {
        const group = s.block !== previous;
        previous = s.block;
        const block = s.block
          .replace("D1 ", "Decoder 1 · ")
          .replace("E1 ", "Encoder 1 · ");
        const open = s.block === current().block;
        const mini =
          '<span class="mini">' +
          matrix(s)
            .flat()
            .slice(0, 10)
            .map(
              (n) =>
                '<span style="background:' +
                color(phase === "Backward" ? n.g : n.v, 0.6) +
                '"></span>',
            )
            .join("") +
          "</span>";
        return (
          (group
            ? btn(block + (open ? " ▾" : " ›"), "step:" + i, false, "group")
            : "") +
          (open
            ? btn(
                "<b>" +
                  String(i + 1).padStart(2, "0") +
                  "</b>" +
                  s.title +
                  mini,
                "step:" + i,
                i === stage,
              )
            : "")
        );
      })
      .join("") +
    "</aside>"
  );
}
function diagram(s) {
  const weights = s.heads[head].weights[row],
    len = weights.length,
    center = (i) => ((i + 0.5) * 600) / len;
  const cross = s.block.includes("Cross"),
    start = cross ? 300 : center(row);
  return `<div class="diagram"><svg viewBox="0 0 600 144" role="img" aria-label="Information shares for ${words[s.ids[row]]}">${weights
    .map((n, j) => {
      if (!n.v) return "";
      const x = center(j),
        height = 18 + Math.abs(x - start) * 0.25;
      const path =
        j === row && !cross
          ? `M${x} 134 c-54 -50 54 -50 0 0`
          : `M${x} 134 Q${(x + start) / 2} ${134 - height * 1.75} ${start} 134`;
      return `<path d="${path}" fill="none" stroke="var(--brand)" opacity="${0.24 + 0.65 * n.v}" stroke-width="${1 + 10 * n.v}"/><path class="flow" d="${path}" fill="none" stroke="var(--brand)" stroke-width="${j === col ? 3 : 1}" style="animation-direction:${phase === "Backward" ? "reverse" : "normal"}"/><circle cx="${x}" cy="134" r="5" fill="var(--brand)"/>`;
    })
    .join("")}<circle cx="${start}" cy="134" r="8" fill="var(--warm)"/></svg>
<div class="tokens">${s.sourceIds.map((id, j) => btn(words[id] + "<small>" + pct(weights[j].v) + "</small>", cross ? "cell:0:" + j : "query:" + j, !cross && j === row)).join("")}</div></div>`;
}
function canvas() {
  const s = current(),
    att = s.title === "Attention",
    scores = s.field && s.field !== "mixed";
  const labels = names(s.ids),
    cols = scores
      ? names(s.sourceIds)
      : ["Scores", "Probabilities"].includes(s.title)
        ? words
        : [];
  const grad = phase === "Backward";
  return `<section class="card">
<div class="pad divider"><div class="spread"><span class="eyebrow">${s.block} · ${stage + 1} of ${graph.stages.length}</span>${
    s.heads
      ? tabs(
          range(m.c.heads, (i) => "Head " + (i + 1)),
          "head",
          "Head " + (head + 1),
        )
      : ""
  }</div>
<h1>${info[s.title][0]}</h1><p class="muted">${info[s.title][1]}</p>
${s.heads ? '<div class="spread"><b>Query · ' + words[s.ids[row]] + " [" + row + "]</b><small>" + (s.causal ? "× Future hidden" : s.block.includes("Cross") ? "Encoder supplies keys" : "All positions visible") + "</small></div>" : ""}</div>
${s.heads ? diagram(s) : ""}
<div class="pad"><div class="spread"><h3>${grad ? "Gradients · " : ""}${s.title}</h3><span class="badge">${matrix(s).length} × ${matrix(s)[0].length}</span></div>
${table(matrix(s), labels, cols, "cell", att && !grad, grad)}
<small>${att && !grad ? "Rows ask, columns contribute. Select a word above to change the query." : "Select any cell. Blue indicates positive values, orange indicates negative values. Values are rounded."}</small>
${s.title === "Probabilities" ? bars(graph.probabilities.map((n) => n.v)) : ""}
${att ? headsPanel(s) : ""}
${s.title === "Tokens" ? "<p>Word IDs · " + s.ids.join(" · ") + "</p>" : ""}
${s.key ? "<details><summary>Learned table · " + s.key + "</summary>" + table(m.w[s.key], [], [], "param") + "</details>" : ""}
</div></section>`;
}
function traceBox(root, g = graph) {
  const n = trace.length ? g.tape[trace.at(-1)] : root;
  const parents = g.tape.flatMap((next) =>
    next.args.flatMap((arg, j) => (arg === n ? [{ next, j }] : [])),
  );
  const terms = n.args.map((a) => fmt(a.v));
  const expression =
    terms.length > 1
      ? terms.join(" " + n.op + " ")
      : n.op + "(" + terms.join("") + ")";
  const formula = {
    "+": "1 for every term",
    "×": "the other factor",
    "÷": "1 / denominator, then −numerator / denominator²",
    "−": "1, then −1",
    "√": "1 / (2 × result)",
    exp: "the result itself",
    ln: "1 / input",
    "−ln": "−1 / input",
    ReLU: "1 for positive input, otherwise 0",
  };
  return `<div class="stack"><div class="spread"><b>${n.name || "Operation"} · #${n.id}</b>${trace.length ? btn("‹ Back", "pop", false, "tiny") : ""}</div>
<div class="code">${n.args.length ? expression + " = " : n.op + " · "}<strong>${fmt(n.v)}</strong></div>
${n.args.length ? '<small>Follow an input to see where it came from.</small><div class="row">' + n.args.map((a, i) => btn("#" + a.id + " · " + fmt(a.v), "node:" + a.id, false, "tiny")).join("") + "</div>" : ""}
${
  phase !== "Forward"
    ? `<div class="box stack"><b>Gradient · ${fmt(n.g)}</b><div>Each use sends back its gradient times the local slope. Add these contributions.</div>
${n === g.loss ? "Loss starts at 1 because changing loss by one changes itself by one." : parents.length ? '<div class="scroll">' + parents.map(({ next, j }) => `<div>${btn("#" + next.id + " " + next.op, "node:" + next.id, false, "tiny")} <code>${fmt(next.g)} × ${fmt(next.partials[j])} = ${fmt(next.g * next.partials[j])}</code></div>`).join("") + "</div>" : "No path to the loss."}
${n.args.length ? "<small>Local slopes · " + formula[n.op] + '</small><div class="code">' + n.partials.map((v, i) => "to #" + n.args[i].id + " → " + fmt(n.g) + " × " + fmt(v) + " = " + fmt(n.g * v)).join("\n") + "</div>" : ""}</div>`
    : ""
}
</div>`;
}
function attentionMath(s) {
  const a = s.heads[head],
    scaled = a.scaled[row][col],
    raw = a.raw[row][col],
    weight = a.weights[row][col];
  const visible = a.masked[row].filter(Boolean);
  const shift = Math.max(...visible.map((n) => n.v));
  const terms = visible.map((n) => Math.exp(n.v - shift));
  return `<div class="stack"><h3>${words[s.ids[row]]} [${row}] → ${words[s.sourceIds[col]]} [${col}]</h3>
<div class="code"><strong>1 · Compare query and key</strong>
${raw.args.map((n) => n.args.map((a) => fmt(a.v)).join(" × ") + " = " + fmt(n.v)).join("\n")}
Sum = ${fmt(raw.v)}

<strong>2 · Scale by head width</strong>
${fmt(raw.v)} ÷ √${raw.args.length} = ${fmt(scaled.v)}

<strong>3 · Mask and softmax</strong>
${
  !a.masked[row][col]
    ? "This key is in the future. Its share is exactly zero."
    : `Subtract the largest visible score (${fmt(shift)}) before raising e to each power.
exp(${fmt(scaled.v)} − ${fmt(shift)}) = ${fmt(Math.exp(scaled.v - shift))}
Total = ${terms.map(fmt).join(" + ")}
Share = ${fmt(Math.exp(scaled.v - shift))} ÷ ${fmt(terms.reduce((a, b) => a + b))} = <strong>${pct(weight.v)}</strong>`
}</div>
${btn("See weighted values →", "mix", false, "tiny")}</div>`;
}
function inspector() {
  const s = current(),
    n = matrix(s)[row][col];
  return `<aside class="stack inspector"><section class="card pad stack phase">
<div class="spread"><h2>Cell inspector</h2><span class="badge">[${row}, ${col}]</span></div>
${tabs(["Numbers", "Trace", "Python"], "sub", sub)}
${sub === "Python" ? "<p>PyTorch step · @ multiplies rows by columns. See the complete runnable example below.</p><pre># " + info[s.title][0] + "\n" + info[s.title][2] + '</pre><a href="verify.py">Open verify.py</a>' : sub === "Numbers" && s.title === "Attention" ? attentionMath(s) : (sub === "Numbers" ? originPanel(s) : "") + traceBox(n)}
${sub === "Numbers" && s.title === "Attention" ? btn("Inspect calculation tree", "sub:Trace") : ""}
</section><section class="card pad stack"><div class="spread"><h3>Prediction</h3><span class="badge">Loss ${fmt(graph.loss.v)}</span></div>${bars(graph.probabilities.map((n) => n.v))}</section></aside>`;
}
function ticketBar() {
  const ids = example.ids;
  return `<section class="card controls spread"><div><div class="eyebrow">Café orders · synthetic data</div><strong>${words[ids[0]]} ordered ${words[ids[1]]}. ${words[ids[2]]} ordered ${words[ids[3]]}. What did ${words[ids[4]]} order?</strong></div><div class="row">${graphs.length > 1 ? tickets.map((_, i) => btn("Ticket " + (i + 1), "sample:" + i, sample === i, "tiny")).join("") : ""}${btn("Swap customer", "swap")}${btn("Edit ticket", "edit")}${btn("New ticket", "new")}</div></section>`;
}
function player() {
  return `<div class="row">${btn("↤ Start", "start")}${btn("‹", "prev")}${btn(playing ? "Ⅱ Pause" : "▶ Play", "play", false, "main")}${btn("›", "next")}${select("", "speed", ["0.5×", "1×", "2×", "4×"], 1000 / speed + "×")}${btn(phase === "Forward" ? "Backpropagate ↑" : "Forward ↓", "phase")}</div>`;
}
function controls() {
  return `<div class="card pad stack"><div class="spread"><h2>Training bench</h2><span class="badge">Step ${m.t}</span></div>
<div class="row">${select("Optimizer", "optimizer", ["SGD", "Adam"], optimizer)}${select("Learning rate", "rate", [0.001, 0.003, 0.01, 0.05, 0.1, 0.5], rate)}${select("Auto batch", "size", [1, 4, 8], size)}</div>
<p>Forward predicts the food. Backpropagation finds the slope of loss for each weight. Update subtracts a step along that slope. Manual steps use the displayed training ticket.</p>
<div class="row">${btn("1 · Forward", "forward", phase === "Forward")}${btn("2 · Backpropagate", "back", phase === "Backward")}${btn("3 · Update", "update", false, "main")}</div>
<div class="row">${btn(training ? "Ⅱ Stop" : "▶ Train 100 steps", "train", training)}${btn("Inspect batch", "batch")}${btn("Fresh weights", "fresh")}${btn("Load trained", "trained")}</div>
<small>Inspect batch loads the next reproducible batch. Select each ticket to follow its calculations before Update. A fresh start keeps your architecture. Load trained restores the 400-step decoder with fresh Adam state.</small>
${last ? '<div class="box result">Same ticket loss · ' + fmt(last.loss) + " → " + fmt(graph.loss.v) + "<br>" + last.param + " [" + last.i + ", " + last.j + "] · " + fmt(last.old) + " → " + fmt(last.value) + "</div>" : ""}
</div>`;
}
function plot() {
  const max = Math.max(
    0.01,
    ...history.flatMap((r) => [r.train, r.validation]),
  );
  return `<div class="card pad stack"><h2>Mean loss over updates</h2>
<div class="spread"><b class="accent">Training ${fmt(history.at(-1)?.train ?? 0)}</b><b style="color:var(--warm)">Validation ${fmt(history.at(-1)?.validation ?? 0)}</b></div>
<svg class="spark" viewBox="0 0 430 155"><path d="M35 10V130H420 M35 70H420" stroke="var(--line)" fill="none"/>
${["train", "validation"].map((key, j) => '<polyline fill="none" stroke="' + (j ? "var(--warm)" : "var(--brand)") + '" stroke-width="3" points="' + history.map((r) => 35 + (380 * (r.t - history[0].t)) / Math.max(1, m.t - history[0].t) + "," + (130 - (118 * r[key]) / max)).join(" ") + '"/>').join("")}
${["train", "validation"].map((key, j) => '<circle cx="' + (history.length > 1 ? 415 : 35) + '" cy="' + (130 - (118 * history.at(-1)[key]) / max) + '" r="4" fill="' + (j ? "var(--warm)" : "var(--brand)") + '"/>').join("")}
<g fill="var(--muted)" font-size="11"><text y="15">${max.toFixed(1)}</text><text y="130">0</text><text x="35" y="148">${history[0]?.t}</text><text x="355" y="148">Step ${m.t}</text></g></svg>
<small>Fixed sample of eight tickets per split. A uniform guess across seven words gives loss ${fmt(Math.log(7))}. Validation tickets never update weights.</small></div>`;
}
function parameter() {
  const p = graph.params[param][pi][pj],
    gradients = graphs.map((g) => g.params[param][pi][pj].g);
  const meanGradient =
    gradients.reduce((total, g) => total + g, 0) / graphs.length;
  const v = change(m, param, pi, pj, meanGradient, rate, optimizer);
  return `<section class="card pad stack"><div class="spread">${select("Weight table", "param", Object.keys(m.w), param)}${btn("Edit value", "weight")}</div>
${
  last && phase === "Forward"
    ? '<div class="box result"><b>Weight changes · ' +
      param +
      '</b><div class="code">' +
      fmt(last.before[param][pi][pj]) +
      " → " +
      fmt(p.v) +
      " (change " +
      fmt(p.v - last.before[param][pi][pj]) +
      ")</div><small>Blue increased, orange decreased. Select any cell to compare.</small>" +
      table(
        m.w[param].map((r, i) => r.map((v, j) => v - last.before[param][i][j])),
        [],
        [],
        "param",
      ) +
      "</div>"
    : table(graph.params[param], [], [], "param", false, phase === "Backward")
}
<h3>${param} [${pi}, ${pj}] · ${phase === "Backward" ? "gradient" : "weight"}</h3>
${graphs.length > 1 ? '<div class="box">Table shows ticket ' + (sample + 1) + '. The optimizer averages all tickets.<div class="code">(' + gradients.map(fmt).join(" + ") + ") ÷ " + graphs.length + " = " + fmt(meanGradient) + "</div></div>" : ""}
${
  phase === "Backward"
    ? `<div class="code">${
        v.frozen
          ? "Frozen · no update"
          : (optimizer === "Adam"
              ? `Adam averages slopes and squared slopes.
m = 0.9 × ${fmt(v.a)} + 0.1 × ${fmt(meanGradient)} = ${fmt(v.first)}
v = 0.999 × ${fmt(v.b)} + 0.001 × ${fmt(meanGradient)}² = ${fmt(v.second)}
Correct the small starting averages at t = ${v.t}
m̂ = m / (1 − 0.9ᵗ) = ${fmt(v.mean)}
v̂ = v / (1 − 0.999ᵗ) = ${fmt(v.variance)}
Step = ${rate} × m̂ / (√v̂ + 0.00000001)`
              : "SGD step = " + rate + " × " + fmt(meanGradient)) +
            "\nNew weight = " +
            fmt(p.v) +
            " − (" +
            fmt(v.delta) +
            ") = " +
            fmt(v.value)
      }</div>`
    : ""
}
${traceBox(p)}</section>`;
}
function measure() {
  const point = { t: m.t };
  for (const key of ["train", "validation"])
    point[key] =
      range(8, (i) => forward(m, data[key][i]).loss.v).reduce((a, b) => a + b) /
      8;
  history.push(point);
}
function trainPage() {
  if (!history.length) measure();
  return (
    '<div class="two"><div class="stack">' +
    controls() +
    plot() +
    '<div class="card pad stack"><h3>Current prediction · loss ' +
    fmt(graph.loss.v) +
    "</h3>" +
    bars(graph.probabilities.map((n) => n.v)) +
    "</div></div>" +
    parameter() +
    "</div>"
  );
}
function distribution() {
  const ids = example.ids.concat(generated);
  const result = forward(m, { ids }, cache);
  const scores = result.logits.map((n) => n.v / temperature),
    max = Math.max(...scores);
  const masses = scores.map((v) => Math.exp(v - max));
  const sorted = masses
    .map((v, i) => ({ i, v }))
    .sort((a, b) => b.v - a.v)
    .slice(0, topK);
  const total = sorted.reduce((a, b) => a + b.v, 0);
  let keep = 0;
  const chances = words.map(() => 0);
  for (const { i, v } of sorted) {
    chances[i] = v;
    keep += v;
    if (keep >= topP * total) break;
  }
  return { result, chances: chances.map((v) => v / keep) };
}
function generatePage() {
  const { result, chances } = distribution();
  return `<div class="two"><div class="stack"><section class="card pad stack">
<h2>Complete the ticket</h2>
<div class="row">${example.ids
    .concat(generated)
    .map(
      (id, i) =>
        '<span class="' +
        (i < 5 ? "box" : "badge") +
        '">' +
        words[id] +
        "</span>",
    )
    .join("")}</div>
<p>The training task asks for one missing food per ticket. Further words are an experiment outside its training task.</p>
<div class="row">${select("Decoding", "method", ["Greedy", "Sample"], method)}${select("Temperature", "temperature", [0.2, 0.5, 1, 1.5, 2], temperature)}${select("Top k", "topK", [1, 2, 3, 4, 5, 6, 7], topK)}${select("Top p", "topP", [0.5, 0.8, 0.9, 0.95, 1], topP)}</div>
<small>Divide scores by temperature. Keep the k highest, then the smallest group reaching p of their total chance. Greedy picks the highest. Sample draws using the remaining shares.</small>
${bars(chances)}
<div class="row">${btn(generated.length === 7 ? "Context full" : "Append word →", "append", false, "main")}${btn("Restart", "restart")}${btn("KV cache " + (useCache ? "on" : "off"), "cache", useCache)}</div>
<div class="box">Context · ${5 + generated.length} of 12 positions<br>Reused keys and values · ${cache ? 5 + generated.length - 1 : 0} positions per block<div class="row">${example.ids
    .concat(generated)
    .map(
      (_, i) =>
        '<span class="badge" style="color:' +
        (cache && i < generated.length + 4 ? "var(--mint)" : "var(--brand)") +
        '">' +
        (cache && i < generated.length + 4 ? "saved" : "new") +
        "</span>",
    )
    .join("")}</div></div>
<details><summary>Raw model probabilities</summary>${bars(result.probabilities.map((n) => n.v))}</details></section></div>
<section class="card pad stack"><span class="badge">Recorded offline · Pythia 14M</span><h2>One word, two contexts</h2><p>Predict the next piece after “machine” in each prompt. The real Week 4 model uses pieces of words. Here are its five highest probabilities, without rescaling.</p>${pythia.map((e) => '<div class="box stack"><b>' + e.prompt + '</b><div class="code">IDs · ' + e.ids.join(" ") + "</div>" + bars(e.probabilities, e.tokens) + "</div>").join("")}<small>These fixed examples come from capture.py. The controls affect only the café model.</small></section></div>`;
}
const lessons = [
  [
    "1 · Match by hand",
    "Choose Guided and inspect the last Ali. Which of the first two keys has a larger dot product?",
    "Ali has query [1, 1]. The first Ali scores 2. Pizza scores 3. Compare their scaled scores and percentages. Hand-picked weights show a mechanism, not a learned explanation.",
  ],
  [
    "2 · Future words",
    "Select the first Ali in the decoder. What changes when you disable the mask?",
    "With the mask, the first row sees only itself. Without it, later tokens are visible. This would reveal future answers in full next-token training. Our final food label stays outside the input.",
  ],
  [
    "3 · Two streams",
    "Choose Both in Settings. Find the cross-attention matrix. Why does it have one row and four columns?",
    "The requested name supplies one decoder query. The encoder supplies four keys and four values from the two orders.",
  ],
  [
    "4 · Trace a weight",
    "Run Backpropagate in Train. Select a Query weight. Predict its next value before Update.",
    "For SGD subtract learning rate times gradient. A negative gradient increases the weight. A zero gradient leaves it unchanged under plain SGD.",
  ],
  [
    "5 · Test a hypothesis",
    "Load trained. Swap the customer, then disable a head. Does the correct food lose probability?",
    "Compare on the same ticket before and after one change. A strong attention link alone cannot establish what caused an answer.",
  ],
  [
    "6 · Transfer",
    "Make a new ticket for Noor and Sara. Predict the result, then compare two head counts from fresh weights with seed 42.",
    "Keep width, training steps, examples, learning rate and optimizer fixed. Compare validation loss. Try writing a lookup rule that always solves this structured ticket without training.",
  ],
];
function lab() {
  return `<div class="two"><div class="card pad stack"><h2>Classroom challenges</h2>${btn("Open the four-word Q, K, V exercise", "spotlight", false, "main")}${lessons.map(([title, q, a]) => '<div class="box"><h3>' + title + "</h3><p>" + q + "</p><details><summary>Check your reasoning</summary>" + a + "</details></div>").join("")}</div>
<div class="stack"><div class="card pad stack"><h2>Compare architectures</h2>${[
    "Encoder",
    "Decoder",
    "Both",
  ]
    .map((type) => {
      const other = type === m.c.type ? m : model({ ...m.c, type });
      const attention = forward(other, example).stages.filter(
        (s) => s.title === "Attention",
      );
      return (
        '<div class="box stack">' +
        btn(type, "type:" + type, type === m.c.type) +
        "<div>" +
        {
          Encoder: "All words visible. Classify the ticket using its last row.",
          Decoder: "Read left to right to predict the missing food.",
          Both: "Read the orders first. A decoder asks about one customer.",
        }[type] +
        '</div><div class="row">' +
        attention
          .map(
            (s) =>
              "<div><small>" +
              s.block +
              "</small>" +
              s.heads[0].masked
                .map(
                  (r) =>
                    '<div style="display:flex;gap:2px;margin:2px">' +
                    r
                      .map(
                        (n) =>
                          '<span style="width:11px;height:11px;background:' +
                          (n ? "var(--brand)" : "var(--line)") +
                          '"></span>',
                      )
                      .join("") +
                    "</div>",
                )
                .join("") +
              "</div>",
          )
          .join("") +
        "</div></div>"
      );
    })
    .join(
      "",
    )}<small>Blue cells are visible to each row. Selecting a different architecture starts fresh weights.</small></div>
<div class="card pad stack"><h2>Scale this model</h2><div class="code">${Object.entries(
    m.w,
  )
    .map(
      ([name, rows]) =>
        name +
        " · " +
        rows.length +
        " × " +
        rows[0].length +
        " = " +
        rows.flat().length,
    )
    .join(
      "\n",
    )}</div><b>${count().toLocaleString()} learned entries × 2 bytes = ${count() * 2} bytes at 16 bits</b><p>4 billion → 8 GB<br>70 billion → 140 GB<br>1 trillion → 2 TB</p><small>Weights only. This browser uses higher precision and also stores intermediate calculations and their slopes.</small></div></div></div>`;
}
function render() {
  const scrollPositions = Array.from(
    app.querySelectorAll(".tablewrap"),
    (el) => [el.scrollLeft, el.scrollTop],
  );
  const focus = document.activeElement?.dataset.act;

  const s = current();
  row = Math.min(row, s.rows.length - 1);
  col = Math.min(col, s.rows[0].length - 1);
  app.innerHTML = `<header><div><div class="logo"><svg viewBox="0 0 36 36"><path d="M3 10 18 3 33 10 18 17Z" fill="#82ceff"/><path d="m3 17 15 7 15-7M3 24l15 7 15-7" fill="none" stroke="#6995ff" stroke-width="4"/></svg>Transformer Explorer</div>
<nav>${["Explore", "Train", "Generate", "Lab"].map((name) => btn(name, "view:" + name, view === name)).join("")}</nav>
<div class="row right">${btn("◐ Theme", "theme")}${btn("Settings", "settings")}</div></div></header>
<main class="${phase === "Backward" ? "back" : last ? "update" : ""}">
<div class="spread toolbar"><div class="row">${tabs(["Guided", "Live model"], "mode", mode)}${btn(m.c.type + " ▾", "settings")}<small>${m.c.layers} block${m.c.layers > 1 ? "s" : ""}${m.c.type === "Both" ? " per side" : ""} · ${m.c.heads} heads · ${count().toLocaleString()} parameters</small></div>${view === "Explore" ? player() : ""}</div>
${notice ? '<p role="status" class="box">' + notice + "</p>" : ""}
${view !== "Lab" ? ticketBar() : ""}
${view === "Explore" ? '<div class="grid">' + rail() + '<div class="stack">' + (mapOpen ? overview() : canvas()) + '<div class="card pad spread"><span class="badge">' + phase + "</span>" + btn("‹ Previous", "prev") + btn("Next step ›", "next", false, "main") + btn("Inspect weights", "view:Train") + "</div></div>" + inspector() + "</div>" : view === "Train" ? trainPage() : view === "Lab" ? lab() : m.c.type === "Decoder" && m.c.mask ? generatePage() : '<div class="card pad">Generation needs a left-to-right decoder. ' + btn("Load trained decoder", "trained") + "</div>"}
<p class="muted">${mode === "Guided" ? "Guided starts with hand-picked embeddings and identity Q, K and V tables. Other weights start random." : "Live model · " + m.t + " updates in this session."} The ticket uses five tokens in order. Only the final answer is scored. ${!m.c.position ? "Position rows are bypassed." : ""} ${m.c.off.length ? "Disabled heads · " + m.c.off.map((i) => i + 1).join(", ") : ""}</p></main>`;
  app.querySelectorAll(".tablewrap").forEach((el, i) => {
    if (scrollPositions[i]) el.scrollTo(...scrollPositions[i]);
  });
  if (focus && !playing)
    app
      .querySelector('[data-act="' + focus + '"]')
      ?.focus({ preventScroll: true });
  const map = app.querySelector(".map");
  if (map) {
    const svg = map.querySelector("svg"),
      node = map.querySelector('[data-act="step:' + stage + '"]');
    map.scrollTop =
      node.getBoundingClientRect().top -
      svg.getBoundingClientRect().top -
      map.clientHeight / 2;
  }
  if (innerWidth <= 760) {
    const active = app.querySelector(".rail .active");
    if (active) active.parentNode.scrollLeft = active.offsetLeft - 80;
  }
}
function openDialog(title, body) {
  modal.innerHTML =
    '<div class="spread"><h2>' +
    title +
    "</h2>" +
    btn("Close", "close") +
    '</div><div class="stack" style="margin-top:16px">' +
    body +
    "</div>";
  modal.showModal();
}
function settings() {
  const c = m.c;
  openDialog(
    "Model settings",
    `<p>Width is the number of entries per token. Each head reads an equal slice. Changing architecture, width, depth or seed starts fresh weights. Other switches keep weights.</p>
<div class="two">${select("Architecture", "type", ["Decoder", "Encoder", "Both"], c.type)}${select("Width", "width", [4, 8, 16], c.width)}${select("Heads", "heads", [1, 2, 4], c.heads)}${select("Blocks per side", "layers", [1, 2], c.layers)}${select("Seed", "seed", [7, 42, 123], c.seed)}</div>
${[
  ["position", "Add position rows"],
  ["mask", "Hide future decoder positions"],
  ["pre", "Normalize before each operation"],
  ["freeze", "Freeze word and position tables"],
]
  .map(
    ([key, label]) =>
      '<label><input type="checkbox" id="' +
      key +
      '" ' +
      (c[key] ? "checked" : "") +
      ">" +
      label +
      "</label>",
  )
  .join("")}
<div class="row">${range(4, (i) => '<label><input type="checkbox" id="off' + i + '" ' + (c.off.includes(i) ? "checked" : "") + ">Mute head " + (i + 1) + "</label>").join("")}</div>
<small>Mute zeros the corresponding output slice in all blocks. Only existing heads are affected.</small>
<div class="row">${btn("Apply settings", "apply", false, "main")}${btn("Save checkpoint", "save")}${btn("Restore saved", "restore")}</div><small>One checkpoint in this browser. Saving replaces the previous one.</small>`,
  );
}
function edit() {
  openDialog(
    "Build a training ticket",
    `<p>Select two different customers and foods. Validation and test tickets stay out of training.</p>${example.ids.map((id, i) => select(["Customer 1", "Food 1", "Customer 2", "Food 2", "Asked about"][i], "id" + i, i % 2 ? words.slice(3) : words.slice(0, 3), words[id])).join("")}<p id="error" role="alert"></p>${btn("Use ticket", "ticket", false, "main")}`,
  );
}
let trainerTimer;
function stop() {
  clearTimeout(trainerTimer);
  clearInterval(playing);
  playing = null;
  training = false;
}
function reverse() {
  graphs.forEach(backward);
  phase = "Backward";
  trace = [];
}
function move(direction) {
  if (direction < 0 && stage === 0 && phase === "Forward") return;
  const next = stage + direction * (phase === "Backward" ? -1 : 1);
  if (next >= graph.stages.length) {
    if (phase === "Backward") return;
    reverse();
    jump(stage);
    sub = "Trace";
  } else if (next < 0) {
    stop();
    if (phase === "Backward") view = "Train";
  } else jump(next);
}
function safeUpdate(steps) {
  if (update(m, steps, rate, optimizer)) return true;
  stop();
  notice =
    "Training paused. This step would exceed the demo weight limit of 1,000 or produce a non-finite number. The previous weights are intact. Try a smaller learning rate or fresh weights.";
  return false;
}
function autoTrain(remaining) {
  if (!training) return;
  const examples = batch(m, size);
  const steps = examples.map((e) => backward(forward(m, e)));
  if (!safeUpdate(steps)) {
    compute();
    measure();
    render();
    return;
  }
  if (remaining % 5 === 1 || remaining === 100) {
    compute();
    measure();
    render();
  }
  if (remaining > 1)
    trainerTimer = setTimeout(() => autoTrain(remaining - 1), 0);
  else {
    training = false;
    render();
  }
}
const read = (key) => modal.querySelector('[data-set="' + key + '"]').value;
function action(command) {
  const [key, a, b, d] = command.split(":");
  if ((key === "play" && playing) || (key === "train" && training)) {
    stop();
    computeIfNeeded();
    render();
    return;
  }
  if (training) {
    stop();
    compute();
    measure();
  }
  if (key !== "play") stop();
  notice = "";
  switch (key) {
    case "map":
      mapOpen = !mapOpen;
      break;
    case "detail":
      mapOpen = false;
      break;
    case "view":
      view = a;
      trace = [];
      break;
    case "mode":
      if (mode === a && mode === "Live model") {
        view = "Explore";
        trace = [];
        break;
      }
      mode = a;
      if (mode === "Guided") example = data.train[0];
      mapOpen = false;
      view = "Explore";
      optimizer = mode === "Guided" ? "SGD" : "Adam";
      rate = mode === "Guided" ? 0.05 : 0.003;
      reset(mode === "Guided" ? guided() : structuredClone(trained));
      sub = "Numbers";
      break;
    case "trained":
      mode = "Live model";
      reset(structuredClone(trained));
      optimizer = "Adam";
      rate = 0.003;
      break;
    case "fresh":
      mode = "Live model";
      reset(model(m.c));
      break;
    case "step":
      mapOpen = false;
      jump(+a);
      break;
    case "focusHead":
      head = +a;
      row = +b;
      col = +d;
      trace = [];
      break;
    case "mute":
      m.c.off = m.c.off.includes(+a)
        ? m.c.off.filter((i) => i !== +a)
        : m.c.off.concat(+a);
      history = [];
      compute();
      break;
    case "head":
      head = Number(a.split(" ")[1]) - 1;
      trace = [];
      break;
    case "sub":
      sub = a;
      break;
    case "query":
      row = +a;
      col = 0;
      trace = [];
      break;
    case "cell":
      row = +a;
      col = +b;
      trace = [];
      break;
    case "param":
      pi = +a;
      pj = +b;
      if (view === "Explore") {
        param = current().key;
        view = "Train";
      }
      trace = [];
      break;
    case "node":
      trace.push(+a);
      break;
    case "pop":
      trace.pop();
      break;
    case "prev":
      move(-1);
      break;
    case "next":
      move(1);
      break;
    case "mix": {
      const query = row;
      jump(stage + 1);
      row = query;
      mapOpen = false;
      break;
    }
    case "start":
      compute();
      jump(0);
      mapOpen = true;
      sub = "Numbers";
      break;
    case "play":
      playing = setInterval(() => {
        move(1);
        render();
      }, speed);
      break;
    case "spotlight":
      spotlight();
      return;
    case "phase":
      if (phase === "Forward") {
        reverse();
        sub = "Trace";
      } else {
        compute();
        sub = "Numbers";
      }
      break;
    case "batch": {
      const examples = batch(m, size);
      example = examples[0];
      compute(examples);
      reverse();
      break;
    }
    case "sample":
      sample = +a;
      example = tickets[sample];
      graph = graphs[sample];
      trace = [];
      break;
    case "forward":
      compute();
      break;
    case "back":
      reverse();
      break;
    case "update": {
      if (phase !== "Backward") {
        notice = "First click Backpropagate to calculate gradients.";
        break;
      }
      const old = m.w[param][pi][pj],
        loss = graph.loss.v;
      const before = structuredClone(m.w);
      if (!safeUpdate(graphs)) break;
      compute();
      measure();
      last = {
        before,
        old,
        loss,
        param,
        i: pi,
        j: pj,
        value: m.w[param][pi][pj],
      };
      mode = "Live model";
      break;
    }
    case "train":
      training = true;
      mode = "Live model";
      autoTrain(100);
      return;
    case "swap":
      example = data.train.find(
        (e) =>
          e.ids.slice(0, 4).join() === example.ids.slice(0, 4).join() &&
          e.target !== example.target,
      );
      compute();
      break;
    case "new":
      ticket = (ticket + 17) % data.train.length;
      example = data.train[ticket];
      compute();
      break;
    case "theme":
      document.documentElement.classList.toggle("dark");
      break;
    case "edit":
      edit();
      return;
    case "ticket": {
      const ids = range(5, (i) => words.indexOf(read("id" + i)));
      const found = data.train.find((e) => e.ids.join() === ids.join());
      if (!found) {
        document.getElementById("error").textContent =
          "Use different people and foods, ask about one of them, or change a food if this combination is held out.";
        return;
      }
      example = found;
      compute();
      modal.close();
      break;
    }
    case "settings":
      settings();
      return;
    case "close":
      modal.close();
      break;
    case "type":
      if (a !== m.c.type) {
        reset(model({ ...m.c, type: a }));
        mode = "Live model";
      }
      view = "Explore";
      break;
    case "apply": {
      const c = { ...m.c, type: read("type") };
      for (const k of ["width", "layers", "heads", "seed"]) c[k] = +read(k);
      for (const k of ["mask", "position", "pre", "freeze"])
        c[k] = document.getElementById(k).checked;
      c.off = range(c.heads, (i) => i).filter(
        (i) => document.getElementById("off" + i).checked,
      );
      if (["type", "width", "layers", "seed"].some((k) => c[k] !== m.c[k])) {
        mode = "Live model";
        reset(model(c));
      } else {
        m.c = c;
        reset(m);
      }
      modal.close();
      break;
    }
    case "weight":
      openDialog(
        "Edit " + param + " [" + pi + ", " + pj + "]",
        '<label>New value <input id="value" type="number" step="0.1" min="-5" max="5" value="' +
          m.w[param][pi][pj] +
          '"></label><p>Editing starts a fresh optimizer history.</p>' +
          btn("Apply", "setWeight"),
      );
      return;
    case "setWeight": {
      const v = document.getElementById("value").valueAsNumber;
      if (!Number.isFinite(v) || Math.abs(v) > 5) {
        document.getElementById("value").reportValidity();
        return;
      }
      m.w[param][pi][pj] = v;
      m.state = {};
      m.t = 0;
      history = [];
      compute();
      mode = "Live model";
      modal.close();
      break;
    }
    case "append": {
      if (generated.length >= 7) break;
      const { result, chances } = distribution();
      let id = chances.indexOf(Math.max(...chances));
      if (method === "Sample") {
        let draw = Math.random();
        for (let i = 0; i < words.length; i++) {
          draw -= chances[i];
          if (draw <= 0) {
            id = i;
            break;
          }
        }
      }
      generated.push(id);
      cache = useCache ? result.kv : null;
      break;
    }
    case "restart":
      generated = [];
      cache = null;
      break;
    case "cache":
      useCache = !useCache;
      cache = null;
      break;
    case "save":
    case "restore":
      try {
        if (key === "save") {
          localStorage.setItem("transformer-v1", JSON.stringify(m));
          notice = "Saved on this browser.";
        } else {
          const saved = JSON.parse(localStorage.getItem("transformer-v1"));
          if (saved) {
            reset(saved);
            mode = "Live model";
          } else notice = "No checkpoint saved yet.";
        }
      } catch {
        notice = "Browser storage unavailable.";
      }
      modal.close();
      break;
  }
  render();
}
function computeIfNeeded() {
  if (history.length && history.at(-1).t !== m.t) {
    compute();
    measure();
  }
}
document.addEventListener("click", (e) => {
  const button = e.target.closest("[data-act]");
  if (button) action(button.dataset.act);
});
app.addEventListener("change", (e) => {
  const k = e.target.dataset.set,
    v = e.target.value;
  if (training) {
    compute();
    measure();
  }
  stop();
  if (k === "speed") speed = 1000 / parseFloat(v);
  if (k === "param") {
    param = v;
    pi = pj = 0;
    trace = [];
  }
  if (k === "optimizer") optimizer = v;
  if (k === "rate") rate = +v;
  if (k === "size") size = +v;
  if (k === "method") method = v;
  if (k === "temperature") temperature = +v;
  if (k === "topK") topK = +v;
  if (k === "topP") topP = +v;
  render();
});
document.addEventListener("keydown", (e) => {
  if (e.target.matches("g[data-act]") && ["Enter", " "].includes(e.key)) {
    e.preventDefault();
    action(e.target.dataset.act);
    return;
  }
  if (view !== "Explore" || modal.open || e.target.matches("select,input"))
    return;
  if (e.key === "ArrowRight" || e.key === "ArrowLeft") {
    e.preventDefault();
    action(e.key === "ArrowRight" ? "next" : "prev");
  }
});
if (matchMedia("(prefers-color-scheme: dark)").matches)
  document.documentElement.classList.add("dark");
render();

// Draw each actual stage, with parallel branches sharing a row.
function overview() {
  const points = [],
    edges = [],
    groups = [];
  let y = 34,
    previous = null,
    memory = null;
  for (const block of new Set(graph.stages.map((s) => s.block))) {
    const stages = graph.stages.filter((s) => s.block === block);
    if (block === "Decoder input" && m.c.type === "Both") {
      memory = previous;
      previous = null;
    }
    const start = y,
      skip = previous;
    let branches = [];
    for (const s of stages) {
      const name = s.title,
        index = graph.stages.indexOf(s);
      const pos = ["Query", "Key", "Value"].indexOf(name);
      const pair = ["Tokens", "Position"].indexOf(name);
      const x = pos >= 0 ? 110 + pos * 185 : pair >= 0 ? 155 + pair * 280 : 295;
      const point = { x, y, index, s };
      points.push(point);
      if (pos >= 0 || pair >= 0) {
        branches.push(point);
        const source = block.includes("Cross") && pos > 0 ? memory : previous;
        if (source)
          edges.push([source, point, source === memory ? "memory" : ""]);
        if (pos === 2 || pair === 1) y += 50;
        continue;
      }
      if (name === "Dot products" || name === "Embedding sum") {
        edges.push([branches[0], point, ""]);
        if (name === "Dot products" || m.c.position)
          edges.push([branches[1], point, ""]);
      } else if (previous) edges.push([previous, point, ""]);
      if (name === "Weighted values") edges.push([branches[2], point, "value"]);
      if (name === "Residual") edges.push([skip, point, "skip"]);
      previous = point;
      y += 50;
    }
    groups.push({ block, start, end: y - 24 });
    y += 34;
  }
  const reverse = phase === "Backward";
  return `<section class="card pad stack"><div class="spread"><h2>Full computation path</h2>${btn("Inspect selected step", "detail")}</div><small>Choose a stage to inspect it. The long paths carry values, direct additions and encoder information. Each tile samples the actual table.</small>
<div class="map"><svg viewBox="0 0 590 ${y}" role="group" aria-label="Model computation path">
${groups.map((g) => `<rect x="4" y="${g.start - 31}" width="582" height="${g.end - g.start + 22}" rx="12" fill="var(--soft)"/><text x="35" y="${g.start - 13}" fill="var(--muted)" font-size="12">${g.block}</text>`).join("")}
${edges
  .map(([a, b, kind]) => {
    const side = kind === "memory" ? 580 : kind === "skip" ? 21 : 544;
    const path = kind
      ? `M${a.x} ${a.y} H${side} V${b.y} H${b.x}`
      : `M${a.x} ${a.y} L${b.x} ${b.y}`;
    const active = stage === (reverse ? a.index : b.index);
    return `<path d="${path}" stroke="${active ? "var(--brand)" : kind ? "var(--violet)" : "var(--muted)"}" stroke-width="${active ? 3 : 1.5}" fill="none" class="${active ? "flow" : ""}" style="animation-direction:${reverse ? "reverse" : "normal"}"/>`;
  })
  .join("")}
${points
  .map(({ x, y, index, s }) => {
    const active = index === stage,
      numbers = matrix(s).flat().slice(0, 12);
    return `<g transform="translate(${x} ${y})" data-act="step:${index}" role="button" tabindex="0" aria-label="${s.block} ${s.title}" style="cursor:pointer"><rect x="-87" y="-15" width="174" height="31" rx="7" stroke="${active ? "var(--brand)" : "var(--line)"}" fill="${active ? "var(--tint)" : "var(--paper)"}" stroke-width="${active ? 3 : 1}"/><text x="-79" y="5" fill="var(--ink)" font-size="13">${s.title}</text>${numbers.map((n, j) => `<rect x="${40 + (j % 6) * 7}" y="${Math.floor(j / 6) * 8 - 7}" width="6" height="7" fill="${color(reverse ? n.g : n.v, reverse ? 0.01 : 0.6)}"/>`).join("")}</g>`;
  })
  .join("")}</svg></div>
<div class="spread">${btn("‹ Previous", "prev")}<b>${phase} · ${current().title}</b>${btn("Next step ›", "next")}</div>
<div class="row">${player()}</div></section>`;
}

function headsPanel(s) {
  return `<details><summary>Compare all heads</summary><small>Each head uses ${m.c.width / m.c.heads} entries per token. Compare the same query across heads. Muting a head zeros its contribution after mixing.</small><div class="two">${s.heads
    .map(
      (h, i) =>
        `<div class="stack box">${btn("Head " + (i + 1), "head:Head " + (i + 1), head === i)}${h.weights.map((r, j) => '<div class="row" style="gap:3px">' + r.map((n, k) => '<button data-act="focusHead:' + i + ":" + j + ":" + k + '" title="' + words[s.ids[j]] + " → " + words[s.sourceIds[k]] + " " + pct(n.v) + '" style="flex:1;padding:0;height:20px;background:' + color(n.v, 1) + '"></button>').join("") + "</div>").join("")}<small>${words[s.ids[row]]} [${row}]</small>${bars(
          h.weights[row].map((n) => n.v),
          names(s.sourceIds).map((name, j) => name + " " + j),
        )}${btn(m.c.off.includes(i) ? "Unmute" : "Mute", "mute:" + i)}</div>`,
    )
    .join("")}</div></details>`;
}
function originPanel(s) {
  const keys = ["Tokens", "Position", "Embedding sum"];
  if (keys.includes(s.title)) {
    const stages = graph.stages.filter((stage) => stage.block === s.block);
    const token = stages[0].rows[row][col],
      position = stages[1].rows[row][col];
    return (
      '<div class="box stack"><b>' +
      words[s.ids[row]] +
      " · word ID " +
      s.ids[row] +
      ", position " +
      row +
      '</b><div class="code">Word ' +
      fmt(token.v) +
      (m.c.position ? " + position " + fmt(position.v) : " (position off)") +
      " = " +
      fmt(stages[2].rows[row][col].v) +
      "</div></div>"
    );
  }
  if (s.title === "Loss" && graph.probabilities[example.target].v <= 1e-100)
    return "<p>The target probability is extremely small. Trace the equivalent calculation using shifted scores to keep the logarithm finite.</p>";
  if (s.title === "Loss")
    return (
      '<div class="box">Correct food · ' +
      words[example.target] +
      '<div class="code">−ln(' +
      fmt(graph.probabilities[example.target].v) +
      ") = " +
      fmt(graph.loss.v) +
      "</div></div>"
    );
  if (
    ![
      "Query",
      "Key",
      "Value",
      "Projection",
      "Expand",
      "Compress",
      "Scores",
      "Weighted values",
    ].includes(s.title)
  )
    return "";
  const terms = matrix(s)[row][col].args;
  return (
    '<div class="box"><b>Row ' +
    row +
    " × column " +
    col +
    '</b><div class="code">' +
    terms
      .map(
        (n) =>
          n.args.map((input) => fmt(input.v)).join(" × ") + " = " + fmt(n.v),
      )
      .join("\n") +
    "\nSum = " +
    fmt(matrix(s)[row][col].v) +
    "</div></div>"
  );
}

// A separate hand calculation. These editable vectors are examples, not
// outputs of the ticket model or a pretrained language model.
function spotlight() {
  const pair = (label, values) =>
    '<div class="row">' +
    values
      .map(
        (v, i) =>
          "<label>" +
          label +
          " " +
          (i + 1) +
          '<input type="number" min="-5" max="5" step="0.5" value="' +
          v +
          '"></label>',
      )
      .join("") +
    "</div>";
  openDialog(
    "Pronoun spotlight",
    `<p>The rider dropped the box because it was heavy. Which object might “it” refer to? Keep four words for the arithmetic. These invented numbers illustrate one head. They cannot establish what a language model understands.</p>
<div class="box"><b>Query for “it”</b>${pair("Q", [2, 1])}</div>
<div class="two">${["rider", "dropped", "box", "it"]
      .map(
        (word, i) =>
          '<div class="box"><b>' +
          word +
          "</b>" +
          pair(
            "K",
            [
              [1, 0],
              [0, 1],
              [2, 1],
              [1, 1],
            ][i],
          ) +
          pair(
            "V",
            [
              [1, 0],
              [1, 1],
              [0, 2],
              [0, 1],
            ][i],
          ) +
          "</div>",
      )
      .join("")}</div>
<p>Change a key to alter the shares. Change a value and predict which result moves while the shares stay fixed.</p><div id="shares" class="stack"></div>`,
  );
  function calculate() {
    const [x, y, ...numbers] = Array.from(
      modal.querySelectorAll("input"),
      (input) => input.valueAsNumber,
    );
    const output = document.getElementById("shares");
    if (
      ![x, y, ...numbers].every((n) => Number.isFinite(n) && Math.abs(n) <= 5)
    ) {
      output.textContent = "Use numbers from −5 to 5.";
      return;
    }
    const scores = range(4, (i) => x * numbers[i * 4] + y * numbers[4 * i + 1]);
    const masses = scores.map((score) => Math.exp(score / Math.sqrt(2)));
    const total = masses.reduce((a, b) => a + b);
    const weights = masses.map((v) => v / total);
    output.innerHTML =
      bars(weights, ["rider", "dropped", "box", "it"]) +
      '<div class="code">' +
      scores
        .map(
          (score, i) =>
            x +
            " × " +
            numbers[i * 4] +
            " + " +
            y +
            " × " +
            numbers[i * 4 + 1] +
            " = " +
            score +
            " → exp(" +
            score +
            " ÷ √2) = " +
            fmt(masses[i]),
        )
        .join("\n") +
      "\nDivide each by the total " +
      fmt(total) +
      '</div><b>Weighted value</b><div class="code">' +
      range(
        2,
        (j) =>
          weights
            .map((v, i) => fmt(v) + " × " + numbers[i * 4 + 2 + j])
            .join(" + ") +
          " = " +
          fmt(
            weights.reduce((sum, v, i) => sum + v * numbers[i * 4 + 2 + j], 0),
          ),
      ).join("\n") +
      "</div>";
  }
  modal
    .querySelectorAll("input")
    .forEach((input) => input.addEventListener("input", calculate));
  calculate();
}
