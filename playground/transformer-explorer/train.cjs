const {
  model,
  forward,
  backward,
  update,
  data,
  batch,
} = require("./engine.js");
const m = model({ width: 16, layers: 2, pre: true });
for (let i = 0; i <= 400; i++) {
  if (i % 100 === 0)
    console.log(
      i,
      ...Object.values(data)
        .slice(0, 2)
        .map(
          (set) =>
            set.reduce((s, e) => s + forward(m, e).loss.v, 0) / set.length,
        ),
    );
  if (i === 400) break;
  update(
    m,
    batch(m, 8).map((e) => backward(forward(m, e))),
    0.003,
    "Adam",
  );
}
m.state = {};
m.t = 0;
require("fs").writeFileSync(
  "trained.js",
  "const trained=" + JSON.stringify(m) + "\n",
);
