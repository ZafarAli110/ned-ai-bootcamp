const { model, data, forward, backward, update } = require("./engine.js");
const cases = [];
for (const type of ["Decoder", "Encoder", "Both"])
  for (const optimizer of ["SGD", "Adam"]) {
    const m = model({ type, layers: 2, pre: optimizer === "Adam" });
    const steps = [];
    cases.push({
      config: m.c,
      optimizer,
      weights: structuredClone(m.w),
      steps,
    });
    for (const example of data.train.slice(0, 2)) {
      const g = backward(forward(m, example));
      const gradients = {};
      for (const [key, rows] of Object.entries(g.params))
        gradients[key] = rows.map((row) => row.map((n) => n.g));
      update(m, [g], 0.003, optimizer);
      steps.push({
        ...example,
        gradients,
        loss: g.loss.v,
        probabilities: g.probabilities.map((n) => n.v),
        updated: structuredClone(m.w),
      });
    }
  }
console.log(JSON.stringify(cases));
