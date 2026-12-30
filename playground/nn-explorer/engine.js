/*
 * engine.js
 * Transparent Float32Array Multi-Layer Perceptron (MLP) engine for NN Explorer.
 * Supports 0, 1, or 2 hidden layers, Sigmoid and ReLU activations,
 * regression (linear output + MSE) and classification (softmax + cross-entropy),
 * Adam or SGD optimizers, and optional L2 weight decay.
 * Works in the browser (<script>) via window.NNEngine and in Node via require().
 */
(function (root, factory) {
  if (typeof module === "object" && module.exports) {
    module.exports = factory();
  } else {
    root.NNEngine = factory();
  }
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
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

  function activationValue(name, z) {
    if (name === "relu") {
      return z > 0 ? z : 0;
    }
    const clamped = Math.max(-30, Math.min(30, z));
    return 1 / (1 + Math.exp(-clamped));
  }

  function activationDerivative(name, z, activated) {
    if (name === "relu") {
      return z > 0 ? 1 : 0;
    }
    return activated * (1 - activated);
  }

  function createNetwork({
    inputSize,
    hiddenSizes = [4],
    outputSize,
    activation = "sigmoid",
    task = "regression",
    seed = 7,
  }) {
    const cleanHidden = hiddenSizes
      .slice(0, 2)
      .map((count) => Math.max(1, Math.min(16, Math.round(count))));
    const sizes = [inputSize, ...cleanHidden, outputSize];
    const rng = createRng(seed);
    const layers = [];

    for (let layerIdx = 0; layerIdx < sizes.length - 1; layerIdx++) {
      const nIn = sizes[layerIdx];
      const nOut = sizes[layerIdx + 1];
      const isHidden = layerIdx < sizes.length - 2;
      const scale =
        activation === "relu" && isHidden
          ? Math.sqrt(2 / nIn)
          : Math.sqrt(2 / (nIn + nOut));

      const weights = new Float32Array(nOut * nIn);
      const biases = new Float32Array(nOut);
      for (let i = 0; i < weights.length; i++) {
        weights[i] = randomNormal(rng) * scale;
      }

      layers.push({
        nIn,
        nOut,
        W: weights,
        b: biases,
        mW: new Float32Array(weights.length),
        vW: new Float32Array(weights.length),
        mb: new Float32Array(biases.length),
        vb: new Float32Array(biases.length),
      });
    }

    return {
      sizes,
      inputSize,
      hiddenSizes: cleanHidden,
      outputSize,
      activation,
      task,
      layers,
      step: 0,
    };
  }

  function countParameters(net) {
    let weights = 0;
    let biases = 0;
    for (let i = 0; i < net.layers.length; i++) {
      weights += net.layers[i].W.length;
      biases += net.layers[i].b.length;
    }
    return { weights, biases, total: weights + biases };
  }

  function forward(net, x) {
    const acts = [x instanceof Float32Array ? x : Float32Array.from(x)];
    const zs = [null];

    for (let l = 0; l < net.layers.length; l++) {
      const layer = net.layers[l];
      const prev = acts[l];
      const z = new Float32Array(layer.nOut);
      const a = new Float32Array(layer.nOut);
      const isLast = l === net.layers.length - 1;

      for (let j = 0; j < layer.nOut; j++) {
        let sum = layer.b[j];
        const rowOffset = j * layer.nIn;
        for (let i = 0; i < layer.nIn; i++) {
          sum += layer.W[rowOffset + i] * prev[i];
        }
        z[j] = sum;
        a[j] = isLast ? sum : activationValue(net.activation, sum);
      }

      if (isLast && net.task === "classification") {
        let maxLogit = -Infinity;
        for (let j = 0; j < layer.nOut; j++) {
          if (z[j] > maxLogit) maxLogit = z[j];
        }
        let expSum = 0;
        for (let j = 0; j < layer.nOut; j++) {
          a[j] = Math.exp(z[j] - maxLogit);
          expSum += a[j];
        }
        for (let j = 0; j < layer.nOut; j++) {
          a[j] /= expSum;
        }
      }

      zs.push(z);
      acts.push(a);
    }

    return { acts, zs };
  }

  function computeBatchGradients(net, batchRows, { weightDecay = 0 } = {}) {
    const numLayers = net.layers.length;
    const dW = net.layers.map((layer) => new Float32Array(layer.W.length));
    const db = net.layers.map((layer) => new Float32Array(layer.b.length));
    let lossSum = 0;

    for (let rowIdx = 0; rowIdx < batchRows.length; rowIdx++) {
      const row = batchRows[rowIdx];
      const { acts, zs } = forward(net, row.x);
      const output = acts[numLayers];
      let delta = new Float32Array(net.layers[numLayers - 1].nOut);

      if (net.task === "regression") {
        const diff = output[0] - row.y;
        lossSum += diff * diff;
        delta[0] = 2 * diff;
      } else {
        const prob = Math.max(1e-12, output[row.y]);
        lossSum += -Math.log(prob);
        for (let j = 0; j < delta.length; j++) {
          delta[j] = output[j] - (j === row.y ? 1 : 0);
        }
      }

      for (let l = numLayers - 1; l >= 0; l--) {
        const layer = net.layers[l];
        const prevAct = acts[l];

        for (let j = 0; j < layer.nOut; j++) {
          const dj = delta[j];
          db[l][j] += dj;
          const rowOffset = j * layer.nIn;
          for (let i = 0; i < layer.nIn; i++) {
            dW[l][rowOffset + i] += dj * prevAct[i];
          }
        }

        if (l > 0) {
          const prevZ = zs[l];
          const nextDelta = new Float32Array(layer.nIn);
          for (let i = 0; i < layer.nIn; i++) {
            let upstream = 0;
            for (let j = 0; j < layer.nOut; j++) {
              upstream += layer.W[j * layer.nIn + i] * delta[j];
            }
            nextDelta[i] =
              upstream * activationDerivative(net.activation, prevZ[i], prevAct[i]);
          }
          delta = nextDelta;
        }
      }
    }

    const invCount = 1 / batchRows.length;
    for (let l = 0; l < numLayers; l++) {
      const layer = net.layers[l];
      for (let i = 0; i < dW[l].length; i++) {
        dW[l][i] = dW[l][i] * invCount + weightDecay * layer.W[i];
      }
      for (let i = 0; i < db[l].length; i++) {
        db[l][i] *= invCount;
      }
    }

    let regLoss = 0;
    if (weightDecay > 0) {
      let sqSum = 0;
      for (let l = 0; l < numLayers; l++) {
        const W = net.layers[l].W;
        for (let i = 0; i < W.length; i++) sqSum += W[i] * W[i];
      }
      regLoss = 0.5 * weightDecay * sqSum;
    }

    return { loss: lossSum * invCount + regLoss, dW, db };
  }

  function trainBatch(
    net,
    batchRows,
    { lr = 0.03, optimizer = "adam", weightDecay = 0 } = {}
  ) {
    if (!batchRows || batchRows.length === 0) return 0;
    const { loss, dW, db } = computeBatchGradients(net, batchRows, { weightDecay });
    net.step += 1;

    if (optimizer === "adam") {
      const beta1 = 0.9;
      const beta2 = 0.999;
      const epsilon = 1e-8;
      const biasCorr1 = 1 - Math.pow(beta1, net.step);
      const biasCorr2 = 1 - Math.pow(beta2, net.step);

      for (let l = 0; l < net.layers.length; l++) {
        const layer = net.layers[l];
        for (let i = 0; i < layer.W.length; i++) {
          const grad = dW[l][i];
          layer.mW[i] = beta1 * layer.mW[i] + (1 - beta1) * grad;
          layer.vW[i] = beta2 * layer.vW[i] + (1 - beta2) * grad * grad;
          const mHat = layer.mW[i] / biasCorr1;
          const vHat = layer.vW[i] / biasCorr2;
          layer.W[i] -= (lr * mHat) / (Math.sqrt(vHat) + epsilon);
        }
        for (let i = 0; i < layer.b.length; i++) {
          const grad = db[l][i];
          layer.mb[i] = beta1 * layer.mb[i] + (1 - beta1) * grad;
          layer.vb[i] = beta2 * layer.vb[i] + (1 - beta2) * grad * grad;
          const mHat = layer.mb[i] / biasCorr1;
          const vHat = layer.vb[i] / biasCorr2;
          layer.b[i] -= (lr * mHat) / (Math.sqrt(vHat) + epsilon);
        }
      }
    } else {
      for (let l = 0; l < net.layers.length; l++) {
        const layer = net.layers[l];
        for (let i = 0; i < layer.W.length; i++) layer.W[i] -= lr * dW[l][i];
        for (let i = 0; i < layer.b.length; i++) layer.b[i] -= lr * db[l][i];
      }
    }

    return loss;
  }

  function shuffleIndices(length, rng) {
    const indices = new Array(length);
    for (let i = 0; i < length; i++) indices[i] = i;
    for (let i = length - 1; i > 0; i--) {
      const swapIdx = Math.floor(rng() * (i + 1));
      const temp = indices[i];
      indices[i] = indices[swapIdx];
      indices[swapIdx] = temp;
    }
    return indices;
  }

  function trainEpoch(
    net,
    trainRows,
    { lr = 0.03, batchSize = 16, optimizer = "adam", weightDecay = 0, rng = Math.random } = {}
  ) {
    const order = shuffleIndices(trainRows.length, rng);
    let lastLoss = 0;
    for (let start = 0; start < order.length; start += batchSize) {
      const end = Math.min(order.length, start + batchSize);
      const batch = new Array(end - start);
      for (let k = start; k < end; k++) batch[k - start] = trainRows[order[k]];
      lastLoss = trainBatch(net, batch, { lr, optimizer, weightDecay });
    }
    return lastLoss;
  }

  function evaluate(net, rows) {
    if (!rows || rows.length === 0) return { loss: 0, metric: 0 };
    let lossSum = 0;
    let metricSum = 0;
    const lastIdx = net.layers.length;

    for (let r = 0; r < rows.length; r++) {
      const row = rows[r];
      const output = forward(net, row.x).acts[lastIdx];
      if (net.task === "regression") {
        const diff = output[0] - row.y;
        lossSum += diff * diff;
        metricSum += Math.abs(diff) * 100;
      } else {
        lossSum += -Math.log(Math.max(1e-12, output[row.y]));
        let bestClass = 0;
        for (let c = 1; c < output.length; c++) {
          if (output[c] > output[bestClass]) bestClass = c;
        }
        if (bestClass === row.y) metricSum += 1;
      }
    }

    const avgLoss = lossSum / rows.length;
    const avgMetric =
      net.task === "classification"
        ? (metricSum / rows.length) * 100
        : metricSum / rows.length;
    return { loss: avgLoss, metric: avgMetric };
  }

  function inspectNeuron(net, forwardResult, layerIndex, neuronIndex) {
    const paramLayer = net.layers[layerIndex - 1];
    const prevActs = forwardResult.acts[layerIndex - 1];
    const isOutput = layerIndex === net.layers.length;
    const rowOffset = neuronIndex * paramLayer.nIn;
    const rawWeights = paramLayer.W.subarray(rowOffset, rowOffset + paramLayer.nIn);

    const terms = [];
    let weightedSum = 0;
    // Skip allocating 784 objects when inspecting an image H1 neuron; compute sum directly.
    const includeTerms = paramLayer.nIn <= 32;
    for (let i = 0; i < paramLayer.nIn; i++) {
      const inputValue = prevActs[i];
      const weight = rawWeights[i];
      const product = inputValue * weight;
      weightedSum += product;
      if (includeTerms) {
        terms.push({
          inputIndex: i,
          inputValue,
          weight,
          product,
        });
      }
    }

    const bias = paramLayer.b[neuronIndex];
    const z = weightedSum + bias;
    const output = forwardResult.acts[layerIndex][neuronIndex];

    return {
      layerIndex,
      neuronIndex,
      inputCount: paramLayer.nIn,
      rawInputs: prevActs,
      rawWeights,
      terms,
      weightedSum,
      bias,
      z,
      output,
      activation: isOutput
        ? net.task === "classification"
          ? "softmax"
          : "linear"
        : net.activation,
      isOutput,
      task: net.task,
      allOutputLogits: Array.from(forwardResult.zs[net.layers.length]),
      allOutputProbs: Array.from(forwardResult.acts[net.layers.length]),
    };
  }

  return {
    createRng,
    activationValue,
    activationDerivative,
    createNetwork,
    countParameters,
    forward,
    computeBatchGradients,
    trainBatch,
    trainEpoch,
    shuffleIndices,
    evaluate,
    inspectNeuron,
  };
});
