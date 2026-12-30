const test = require("node:test");
const assert = require("node:assert/strict");
const datasets = require("./datasets.js");
const engine = require("./engine.js");

test("study-marks produces deterministic 800/200 split with valid ranges", () => {
  const a = datasets.buildStudyMarksDataset();
  const b = datasets.buildStudyMarksDataset();
  assert.equal(a.train.length, 800);
  assert.equal(a.test.length, 200);
  assert.deepEqual(a.train[0], b.train[0]);
  assert.deepEqual(a.test[199], b.test[199]);

  for (const row of [...a.train, ...a.test]) {
    assert.equal(row.x.length, 2);
    assert.ok(row.x[0] >= 0 && row.x[0] <= 1);
    assert.ok(row.x[1] >= 0 && row.x[1] <= 1);
    assert.ok(row.targetRaw >= 5 && row.targetRaw <= 99);
  }
});

test("mnist-digits decodes stratified 800 train (80/digit) and 200 test (20/digit)", async () => {
  const ds = await datasets.loadDatasetAsync("mnist-digits");
  assert.equal(ds.train.length, 800);
  assert.equal(ds.test.length, 200);

  const trainCounts = new Array(10).fill(0);
  const testCounts = new Array(10).fill(0);
  for (const row of ds.train) {
    assert.equal(row.x.length, 784);
    trainCounts[row.y] += 1;
  }
  for (const row of ds.test) {
    assert.equal(row.x.length, 784);
    testCounts[row.y] += 1;
  }
  assert.deepEqual(trainCounts, new Array(10).fill(80));
  assert.deepEqual(testCounts, new Array(10).fill(20));
});

function checkGradients({ task, activation, hiddenSizes, weightDecay = 0 }) {
  const inputSize = task === "regression" ? 2 : 4;
  const outputSize = task === "regression" ? 1 : 3;
  const net = engine.createNetwork({
    inputSize,
    hiddenSizes,
    outputSize,
    activation,
    task,
    seed: 13,
  });
  const batch =
    task === "regression"
      ? [
          { x: [0.3, 0.7], y: 0.65 },
          { x: [0.8, 0.25], y: 0.42 },
          { x: [0.55, 0.85], y: 0.88 },
        ]
      : [
          { x: [0.2, 0.3, 0.1, 0], y: 0 },
          { x: [0.7, 0.5, 0.6, 1], y: 1 },
          { x: [0.9, 0.8, 0.9, 1], y: 2 },
        ];

  const analytical = engine.computeBatchGradients(net, batch, { weightDecay });
  const eps = 2e-3;
  let maxError = 0;

  for (let l = 0; l < net.layers.length; l++) {
    const layer = net.layers[l];
    for (let i = 0; i < layer.W.length; i++) {
      const original = layer.W[i];
      layer.W[i] = original + eps;
      const lossPlus = engine.computeBatchGradients(net, batch, { weightDecay }).loss;
      layer.W[i] = original - eps;
      const lossMinus = engine.computeBatchGradients(net, batch, { weightDecay }).loss;
      layer.W[i] = original;
      const numeric = (lossPlus - lossMinus) / (2 * eps);
      maxError = Math.max(maxError, Math.abs(numeric - analytical.dW[l][i]));
    }
    for (let i = 0; i < layer.b.length; i++) {
      const original = layer.b[i];
      layer.b[i] = original + eps;
      const lossPlus = engine.computeBatchGradients(net, batch, { weightDecay }).loss;
      layer.b[i] = original - eps;
      const lossMinus = engine.computeBatchGradients(net, batch, { weightDecay }).loss;
      layer.b[i] = original;
      const numeric = (lossPlus - lossMinus) / (2 * eps);
      maxError = Math.max(maxError, Math.abs(numeric - analytical.db[l][i]));
    }
  }
  return maxError;
}

test("analytical gradients match finite differences (including weight decay)", () => {
  const configs = [
    { task: "regression", activation: "sigmoid", hiddenSizes: [], weightDecay: 0 },
    { task: "regression", activation: "sigmoid", hiddenSizes: [4], weightDecay: 0.01 },
    { task: "regression", activation: "relu", hiddenSizes: [4], weightDecay: 0 },
    { task: "classification", activation: "sigmoid", hiddenSizes: [4, 3], weightDecay: 0.005 },
    { task: "classification", activation: "relu", hiddenSizes: [4, 3], weightDecay: 0 },
  ];
  for (const cfg of configs) {
    const maxErr = checkGradients(cfg);
    assert.ok(maxErr < 5e-4, `Gradient mismatch for ${JSON.stringify(cfg)}: ${maxErr}`);
  }
});

test("study-marks [4] beats linear [] and mnist-digits [8] clears 80% test accuracy", async () => {
  const study = datasets.getDatasetById("study-marks");
  function fit(ds, hiddenSizes, epochs, lr, weightDecay) {
    const net = engine.createNetwork({
      inputSize: ds.inputSize,
      hiddenSizes,
      outputSize: ds.outputSize,
      activation: "sigmoid",
      task: ds.task,
      seed: 7,
    });
    const rng = engine.createRng(99);
    for (let e = 0; e < epochs; e++) {
      engine.trainEpoch(net, ds.train, { lr, batchSize: 16, optimizer: "adam", weightDecay, rng });
    }
    return { net, testEval: engine.evaluate(net, ds.test) };
  }

  const studyLin = fit(study, [], 30, 0.05, 0);
  const studyH1 = fit(study, [4], 30, 0.05, 0);
  assert.ok(studyLin.testEval.metric > 12, `Expected linear MAE > 12, got ${studyLin.testEval.metric}`);
  assert.ok(studyH1.testEval.metric < 7, `Expected [4] MAE < 7, got ${studyH1.testEval.metric}`);

  const mnist = await datasets.loadDatasetAsync("mnist-digits");
  const mnistH1 = fit(mnist, [8], 20, 0.015, 0.0005);
  assert.ok(
    mnistH1.testEval.metric >= 80,
    `Expected MNIST [8] test acc >= 80%, got ${mnistH1.testEval.metric.toFixed(1)}%`
  );
});

test("inspectNeuron arithmetic matches forward pass on both tabular and image models", async () => {
  const study = datasets.getDatasetById("study-marks");
  const net = engine.createNetwork({
    inputSize: 2,
    hiddenSizes: [4],
    outputSize: 1,
    activation: "sigmoid",
    task: "regression",
    seed: 7,
  });
  const fwd = engine.forward(net, study.test[0].x);
  const h1 = engine.inspectNeuron(net, fwd, 1, 0);
  assert.ok(Math.abs(h1.terms.reduce((a, t) => a + t.product, 0) - h1.weightedSum) < 1e-6);
  assert.ok(Math.abs(h1.weightedSum + h1.bias - h1.z) < 1e-6);
  assert.ok(Math.abs(h1.output - fwd.acts[1][0]) < 1e-6);

  const mnist = await datasets.loadDatasetAsync("mnist-digits");
  const dNet = engine.createNetwork({
    inputSize: 784,
    hiddenSizes: [8],
    outputSize: 10,
    activation: "sigmoid",
    task: "classification",
    seed: 7,
  });
  const dFwd = engine.forward(dNet, mnist.test[0].x);
  const dh1 = engine.inspectNeuron(dNet, dFwd, 1, 0);
  assert.equal(dh1.rawWeights.length, 784);
  assert.equal(dh1.rawInputs.length, 784);
  assert.ok(Math.abs(dh1.weightedSum + dh1.bias - dh1.z) < 1e-5);
  assert.ok(Math.abs(dh1.output - dFwd.acts[1][0]) < 1e-6);
});
