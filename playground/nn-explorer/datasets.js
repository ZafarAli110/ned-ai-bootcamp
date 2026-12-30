/*
 * datasets.js
 * Deterministic 800 train / 200 test datasets for NN Explorer:
 *   1. study-marks  (default, regression, 2 inputs -> Marks 0..100, synthetic)
 *   2. mnist-digits (classification, 28x28 = 784 pixels -> digits 0..9, stratified)
 *
 * Works both in the browser via <script> (window.NNDatasets) and in Node via require().
 */
(function (root, factory) {
  if (typeof module === "object" && module.exports) {
    module.exports = factory(require("./mnist_800.js"), require("node:zlib"));
  } else {
    root.NNDatasets = factory(root.NNMnistPacked, null);
  }
})(typeof globalThis !== "undefined" ? globalThis : this, function (mnistPacked, nodeZlib) {
  "use strict";

  function createRng(seed) {
    let state = seed >>> 0;
    return function nextRandom() {
      state |= 0;
      state = (state + 0x6d2b79f5) | 0;
      let mixed = Math.imul(state ^ (state >>> 15), 1 | state);
      mixed = (mixed + Math.imul(mixed ^ (mixed >>> 7), 61 | mixed)) ^ mixed;
      return ((mixed ^ (mixed >>> 14)) >>> 0) / 4294967296;
    };
  }

  function randomNormal(rng) {
    let first = 0;
    let second = 0;
    while (first === 0) first = rng();
    while (second === 0) second = rng();
    return Math.sqrt(-2 * Math.log(first)) * Math.cos(2 * Math.PI * second);
  }

  function clamp(value, minValue, maxValue) {
    return Math.max(minValue, Math.min(maxValue, value));
  }

  function decodeBase64ToBytes(b64) {
    if (typeof Buffer !== "undefined") {
      return new Uint8Array(Buffer.from(b64, "base64"));
    }
    const binary = atob(b64);
    const bytes = new Uint8Array(binary.length);
    for (let i = 0; i < binary.length; i++) {
      bytes[i] = binary.charCodeAt(i);
    }
    return bytes;
  }

  async function gunzipBytes(gzBytes) {
    if (nodeZlib && typeof nodeZlib.gunzipSync === "function") {
      const out = nodeZlib.gunzipSync(gzBytes);
      return new Uint8Array(out.buffer, out.byteOffset, out.byteLength);
    }
    if (typeof DecompressionStream !== "undefined") {
      const stream = new Blob([gzBytes])
        .stream()
        .pipeThrough(new DecompressionStream("gzip"));
      const arrayBuffer = await new Response(stream).arrayBuffer();
      return new Uint8Array(arrayBuffer);
    }
    throw new Error("This browser does not support DecompressionStream('gzip').");
  }

  /**
   * 1. Study + Sleep -> Marks (illustrative synthetic data, 800 train / 200 test).
   */
  function buildStudyMarksDataset() {
    const rng = createRng(42);
    const rows = [];

    for (let index = 0; index < 1000; index++) {
      const studyHours = Math.round(rng() * 10 * 2) / 2;
      const sleepHours = Math.round((3 + rng() * 7) * 2) / 2;

      const studyTerm = 58 * Math.exp(-Math.pow((studyHours - 6.5) / 3.4, 2));
      const sleepTerm = 28 * Math.exp(-Math.pow((sleepHours - 7.8) / 2.6, 2));
      const synergy =
        12 *
        Math.exp(
          -(
            Math.pow((studyHours - 6.5) / 2.5, 2) +
            Math.pow((sleepHours - 7.8) / 2.0, 2)
          )
        );
      const noise = randomNormal(rng) * 2.8;
      const marks = clamp(6 + studyTerm + sleepTerm + synergy + noise, 5, 99);

      rows.push({
        id: index,
        x: [studyHours / 10, (sleepHours - 3) / 7],
        raw: [studyHours, sleepHours],
        y: marks / 100,
        targetRaw: marks,
        targetLabel: `${marks.toFixed(1)} marks`,
      });
    }

    const train = rows.slice(0, 800);
    const test = rows.slice(800);

    let trainSum = 0;
    for (let i = 0; i < train.length; i++) trainSum += train[i].targetRaw;
    const meanMarks = trainSum / train.length;

    let baselineErrSum = 0;
    for (let i = 0; i < test.length; i++) {
      baselineErrSum += Math.abs(test[i].targetRaw - meanMarks);
    }
    const baselineMetric = baselineErrSum / test.length;

    return {
      id: "study-marks",
      name: "Study + Sleep -> Marks",
      shortName: "Study + Sleep",
      kind: "tabular2d",
      task: "regression",
      isSynthetic: true,
      sourceNote: "Illustrative synthetic data · 800 train / 200 test",
      description:
        "Marks climb with study and sleep, then dip under fatigue or over-studying.",
      inputSize: 2,
      outputSize: 1,
      hiddenRange: [1, 8],
      features: [
        {
          key: "study",
          label: "Study hours",
          shortLabel: "Study",
          unit: "h",
          min: 0,
          max: 10,
          step: 0.5,
          defaultValue: 6.5,
          normalize: (value) => value / 10,
          denormalize: (norm) => norm * 10,
          format: (value) => `${value.toFixed(1)} h`,
        },
        {
          key: "sleep",
          label: "Sleep hours",
          shortLabel: "Sleep",
          unit: "h",
          min: 3,
          max: 10,
          step: 0.5,
          defaultValue: 7.5,
          normalize: (value) => (value - 3) / 7,
          denormalize: (norm) => 3 + norm * 7,
          format: (value) => `${value.toFixed(1)} h`,
        },
      ],
      outputLabels: ["Marks"],
      targetUnit: "marks",
      lossName: "MSE",
      metricName: "MAE",
      metricUnit: " marks",
      baselineLabel: `Baseline (always guess ${meanMarks.toFixed(0)}): ${baselineMetric.toFixed(1)} marks MAE`,
      baselineMetric: Number(baselineMetric.toFixed(2)),
      defaultPreset: {
        hiddenSizes: [4],
        activation: "sigmoid",
        optimizer: "adam",
        lr: 0.05,
        weightDecay: 0,
        batchSize: 16,
        maxEpochs: 30,
        warmStartEpochs: 30,
      },
      train,
      test,
    };
  }

  /**
   * 2. Digits - MNIST (stratified 800 train / 200 test, 28x28 = 784 pixels).
   */
  async function buildMnistDigitsDataset() {
    if (!mnistPacked) {
      throw new Error("mnist_800.js was not loaded.");
    }
    const labels = decodeBase64ToBytes(mnistPacked.labelsB64);
    const gzPixels = decodeBase64ToBytes(mnistPacked.pixelsGzB64);
    const packedPixels = await gunzipBytes(gzPixels);

    const trainCount = mnistPacked.trainCount;
    const testCount = mnistPacked.testCount;
    const totalCount = trainCount + testCount;
    const pixelsPerImage = 28 * 28;
    const rows = new Array(totalCount);

    for (let idx = 0; idx < totalCount; idx++) {
      const vec = new Float32Array(pixelsPerImage);
      const baseByte = (idx * pixelsPerImage) >> 1;
      for (let p = 0; p < pixelsPerImage; p += 2) {
        const byteVal = packedPixels[baseByte + (p >> 1)];
        vec[p] = ((byteVal >> 4) & 0x0f) / 15;
        vec[p + 1] = (byteVal & 0x0f) / 15;
      }
      const label = labels[idx];
      rows[idx] = {
        id: idx,
        x: vec,
        y: label,
        targetRaw: label,
        targetLabel: `Digit ${label}`,
      };
    }

    const train = rows.slice(0, trainCount);
    const test = rows.slice(trainCount);

    return {
      id: "mnist-digits",
      name: "Digits - MNIST (800/200)",
      shortName: "Digits (MNIST)",
      kind: "image28",
      task: "classification",
      isSynthetic: false,
      sourceNote: "MNIST classroom subset · 800 train / 200 test",
      description:
        "Draw a digit (0 to 9) or pick a test image to watch pixel weights light up.",
      inputSize: 784,
      outputSize: 10,
      hiddenRange: [2, 12],
      features: [],
      outputLabels: ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"],
      targetUnit: "digit",
      lossName: "Cross-Entropy",
      metricName: "Accuracy",
      metricUnit: "%",
      baselineLabel: "Random guessing (10 digits): 10.0% accuracy",
      baselineMetric: 10.0,
      defaultPreset: {
        hiddenSizes: [8],
        activation: "sigmoid",
        optimizer: "adam",
        lr: 0.015,
        weightDecay: 0.0005,
        batchSize: 16,
        maxEpochs: 20,
        warmStartEpochs: 20,
      },
      train,
      test,
    };
  }

  const cache = {};

  function getDatasetById(id) {
    if (id === "study-marks" || !id) {
      if (!cache["study-marks"]) {
        cache["study-marks"] = buildStudyMarksDataset();
      }
      return cache["study-marks"];
    }
    return cache[id] || null;
  }

  async function loadDatasetAsync(id) {
    if (id === "mnist-digits") {
      if (!cache["mnist-digits"]) {
        cache["mnist-digits"] = await buildMnistDigitsDataset();
      }
      return cache["mnist-digits"];
    }
    return getDatasetById("study-marks");
  }

  return {
    createRng,
    buildStudyMarksDataset,
    buildMnistDigitsDataset,
    getDatasetById,
    loadDatasetAsync,
  };
});
