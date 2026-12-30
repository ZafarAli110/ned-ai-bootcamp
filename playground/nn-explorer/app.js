/*
 * app.js
 * Clean, calm, watchable Neural Network Playground supporting:
 *   1. Study + Sleep -> Marks (2 -> 4 -> 1 default, smooth curved Bezier edges)
 *   2. Digits - MNIST (800 train / 200 test, drawable 28x28 canvas, 28x28 weight tiles)
 * Works cleanly offline via file:// and local HTTP.
 */
(function () {
  "use strict";

  const SVG_NS = "http://www.w3.org/2000/svg";
  const SCHEME_KEY = "ned-nn-explorer-scheme";

  const dom = {
    metaScheme: document.querySelector('meta[name="color-scheme"]'),
    themeToggle: document.getElementById("theme-toggle"),
    modeTrainBtn: document.getElementById("mode-train-btn"),
    modeTestBtn: document.getElementById("mode-test-btn"),
    datasetSelect: document.getElementById("dataset-select"),
    activationSelect: document.getElementById("activation-select"),
    layersDec: document.getElementById("layers-dec"),
    layersInc: document.getElementById("layers-inc"),
    layersCount: document.getElementById("layers-count"),
    btnReset: document.getElementById("btn-reset"),
    btnPretrained: document.getElementById("btn-pretrained"),
    paramBadge: document.getElementById("param-badge"),

    inputTag: document.getElementById("input-tag"),
    studyInputView: document.getElementById("study-input-view"),
    surfaceCanvas: document.getElementById("surface-canvas"),
    trainSampleBanner: document.getElementById("train-sample-banner"),
    trainSampleLabel: document.getElementById("train-sample-label"),
    trainSampleValue: document.getElementById("train-sample-value"),
    slidersContainer: document.getElementById("sliders-container"),

    mnistInputView: document.getElementById("mnist-input-view"),
    mnistViewLabel: document.getElementById("mnist-view-label"),
    btnClearPad: document.getElementById("btn-clear-pad"),
    drawCanvas: document.getElementById("draw-canvas"),
    mnistTrueLabel: document.getElementById("mnist-true-label"),
    drawTip: document.getElementById("draw-tip"),
    sourceNote: document.getElementById("source-note"),

    layerControlsBar: document.getElementById("layer-controls-bar"),
    graphStage: document.getElementById("graph-stage"),
    nnSvg: document.getElementById("nn-svg"),
    tilesLayer: document.getElementById("tiles-layer"),
    viewWeightsBtn: document.getElementById("view-weights-btn"),
    viewSignalsBtn: document.getElementById("view-signals-btn"),
    toggleWeights: document.getElementById("toggle-weights"),
    toggleBiases: document.getElementById("toggle-biases"),

    sidebarTest: document.getElementById("sidebar-test"),
    sidebarTrain: document.getElementById("sidebar-train"),
    testPanelTitle: document.getElementById("test-panel-title"),
    testCountBadge: document.getElementById("test-count-badge"),
    testMetricLabel: document.getElementById("test-metric-label"),
    testMetricValue: document.getElementById("test-metric-value"),
    testBaselineLabel: document.getElementById("test-baseline-label"),
    testFilters: document.getElementById("test-filters"),
    testList: document.getElementById("test-list"),
    testImageGrid: document.getElementById("test-image-grid"),

    trainStatusBadge: document.getElementById("train-status-badge"),
    btnPlay: document.getElementById("btn-play"),
    btnStepBatch: document.getElementById("btn-step-batch"),
    btnStepEpoch: document.getElementById("btn-step-epoch"),
    epochsSelect: document.getElementById("epochs-select"),
    speedSelect: document.getElementById("speed-select"),
    lrSelect: document.getElementById("lr-select"),
    batchSelect: document.getElementById("batch-select"),
    trainEpochText: document.getElementById("train-epoch-text"),
    trainPctText: document.getElementById("train-pct-text"),
    trainProgressFill: document.getElementById("train-progress-fill"),
    trainBatchText: document.getElementById("train-batch-text"),
    trainMetricVal: document.getElementById("train-metric-val"),
    trainTestMetricVal: document.getElementById("train-test-metric-val"),
    lossChartTitle: document.getElementById("loss-chart-title"),
    lossChartReadout: document.getElementById("loss-chart-readout"),
    metricChartTitle: document.getElementById("metric-chart-title"),
    metricChartReadout: document.getElementById("metric-chart-readout"),
    lossChart: document.getElementById("loss-chart"),
    metricChart: document.getElementById("metric-chart"),

    tooltip: document.getElementById("hover-tooltip"),
    modal: document.getElementById("neuron-modal"),
    modalTitle: document.getElementById("neuron-modal-title"),
    modalSub: document.getElementById("neuron-modal-sub"),
    modalBody: document.getElementById("neuron-modal-body"),
  };

  const state = {
    datasetId: "study-marks",
    dataset: null,
    mode: "test",
    edgeView: "weights", // "weights" | "signals"
    hiddenSizes: [4],
    activation: "sigmoid",
    optimizer: "adam",
    lr: 0.05,
    weightDecay: 0,
    batchSize: 16,
    maxEpochs: 30,
    speed: "medium",
    showNumbers: false,
    showBiases: false,

    net: null,
    rawInput: [6.5, 7.5], // Study + Sleep
    mnistInput: new Float32Array(784), // 28x28 normalized 0..1
    activeTrueLabel: null,
    selectedTestId: null,
    testFilter: "all",
    lastForward: null,

    isPlaying: false,
    isDone: false,
    epoch: 0,
    batchIdx: 0,
    epochOrder: [],
    rng: null,
    history: [],

    hoveredNode: null,
    rafId: null,
    lastSlowTick: 0,
    draggingSurface: false,
    drawingPad: false,
    lastDrawPt: null,
  };

  const tileCanvases = new Map();
  let mnistInputCanvas = null;
  let mnistThumbButtons = [];

  // --- Theme ---
  function getRenderedScheme() {
    const content = dom.metaScheme.content;
    if (content === "light" || content === "dark") return content;
    return window.matchMedia("(prefers-color-scheme: light)").matches ? "light" : "dark";
  }

  function applySchemeChoice(choice) {
    dom.metaScheme.content = choice;
    try {
      if (choice === "dark light") {
        localStorage.removeItem(SCHEME_KEY);
      } else {
        localStorage.setItem(SCHEME_KEY, choice);
      }
    } catch (_) {}
    renderNetworkGraph();
    paintAllCanvases();
    renderCharts();
  }

  function initThemeToggle() {
    dom.themeToggle.addEventListener("click", () => {
      const system = window.matchMedia("(prefers-color-scheme: light)").matches ? "light" : "dark";
      const target = getRenderedScheme() === "dark" ? "light" : "dark";
      applySchemeChoice(target === system ? "dark light" : target);
    });
    const media = window.matchMedia("(prefers-color-scheme: light)");
    if (media.addEventListener) {
      media.addEventListener("change", () => {
        if (dom.metaScheme.content === "dark light") {
          renderNetworkGraph();
          paintAllCanvases();
          renderCharts();
        }
      });
    }
  }

  // Fallback light-dismiss for <dialog closedby="any">
  if (!("closedBy" in HTMLDialogElement.prototype)) {
    const outside = (event, dialog) => {
      const rect = dialog.getBoundingClientRect();
      return (
        event.clientX < rect.left ||
        event.clientX > rect.right ||
        event.clientY < rect.top ||
        event.clientY > rect.bottom
      );
    };
    let pressedOutside = false;
    dom.modal.addEventListener("pointerdown", (e) => {
      pressedOutside = outside(e, dom.modal);
    });
    dom.modal.addEventListener("pointerup", (e) => {
      if (pressedOutside && outside(e, dom.modal)) dom.modal.close();
    });
  }

  // --- Color Helpers (zero collision!) ---
  function cssColor(name) {
    return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  }

  function lerpRgb(c1, c2, t) {
    const k = Math.max(0, Math.min(1, t));
    return [
      Math.round(c1[0] + (c2[0] - c1[0]) * k),
      Math.round(c1[1] + (c2[1] - c1[1]) * k),
      Math.round(c1[2] + (c2[2] - c1[2]) * k),
    ];
  }

  // Weights & Signals: Blue (+) / Red (-)
  function divergingWeightRgb(value, maxAbs) {
    const isDark = getRenderedScheme() === "dark";
    const norm = Math.max(-1, Math.min(1, value / (maxAbs || 1)));
    const mid = isDark ? [34, 34, 42] : [235, 237, 242];
    const target = norm >= 0 ? [59, 130, 246] : [239, 68, 68];
    return lerpRgb(mid, target, Math.abs(norm));
  }

  // Study + Sleep Marks (0..100): Slate -> Amber -> Emerald (distinct from weights!)
  function marksRgb(marksNorm) {
    const isDark = getRenderedScheme() === "dark";
    const low = isDark ? [30, 41, 59] : [51, 65, 85];
    const mid = [217, 119, 6]; // Amber
    const high = [16, 185, 129]; // Emerald
    if (marksNorm <= 0.5) return lerpRgb(low, mid, marksNorm * 2);
    return lerpRgb(mid, high, (marksNorm - 0.5) * 2);
  }

  // Study hidden-neuron activation heatmap: dark/neutral -> bright teal
  function activationTileRgb(actNorm) {
    const isDark = getRenderedScheme() === "dark";
    const low = isDark ? [24, 24, 30] : [230, 233, 238];
    const high = isDark ? [45, 212, 191] : [15, 118, 110];
    return lerpRgb(low, high, Math.max(0, Math.min(1, actNorm)));
  }

  function createSvgEl(tag, attrs = {}) {
    const el = document.createElementNS(SVG_NS, tag);
    for (const [key, value] of Object.entries(attrs)) {
      el.setAttribute(key, String(value));
    }
    return el;
  }

  function getInputVector() {
    if (state.dataset.kind === "image28") {
      return state.mnistInput;
    }
    return state.dataset.features.map((f, i) => f.normalize(state.rawInput[i]));
  }

  function formatMetric(value) {
    if (state.dataset.task === "classification") return `${value.toFixed(1)}%`;
    return `${value.toFixed(1)} marks`;
  }

  function totalBatchesPerEpoch() {
    return Math.ceil(state.dataset.train.length / state.batchSize);
  }

  // --- Dataset Loading ---
  async function loadDataset(id, { warmStart = true } = {}) {
    stopTraining();
    dom.datasetSelect.disabled = true;
    try {
      const ds = await window.NNDatasets.loadDatasetAsync(id);
      state.datasetId = ds.id;
      state.dataset = ds;
      const preset = ds.defaultPreset;
      state.hiddenSizes = [...preset.hiddenSizes];
      state.activation = preset.activation;
      state.optimizer = preset.optimizer;
      state.lr = preset.lr;
      state.weightDecay = preset.weightDecay || 0;
      state.batchSize = preset.batchSize;
      state.maxEpochs = preset.maxEpochs;
      state.testFilter = "all";
      state.selectedTestId = null;
      state.activeTrueLabel = null;

      dom.datasetSelect.value = ds.id;
      dom.activationSelect.value = state.activation;
      dom.epochsSelect.value = String(state.maxEpochs);
      dom.lrSelect.value = String(state.lr);
      dom.batchSelect.value = String(state.batchSize);
      dom.sourceNote.textContent = ds.sourceNote;

      const isImage = ds.kind === "image28";
      dom.studyInputView.hidden = isImage;
      dom.mnistInputView.hidden = !isImage;
      dom.testList.hidden = isImage;
      dom.testImageGrid.hidden = !isImage;
      dom.testPanelTitle.textContent = isImage ? "Test images" : "Test samples";
      dom.testMetricLabel.textContent = `Test ${ds.metricName}`;
      dom.testBaselineLabel.textContent = ds.baselineLabel;
      dom.lossChartTitle.textContent = `Loss (${ds.lossName})`;
      dom.metricChartTitle.textContent = isImage ? "Accuracy (%)" : "MAE (marks)";

      if (isImage) {
        // Default to first test digit so the graph is immediately alive.
        const first = ds.test[0];
        state.mnistInput.set(first.x);
        state.selectedTestId = first.id;
        state.activeTrueLabel = first.y;
        paintDrawCanvasFromInput();
        buildMnistThumbGridOnce();
      } else {
        state.rawInput = ds.features.map((f) => f.defaultValue);
        buildSliders();
      }

      buildTestFilterPills();
      rebuildNetwork({ warmStart });
    } finally {
      dom.datasetSelect.disabled = false;
    }
  }

  function rebuildNetwork({ warmStart = false } = {}) {
    stopTraining();
    state.isDone = false;
    state.net = window.NNEngine.createNetwork({
      inputSize: state.dataset.inputSize,
      hiddenSizes: state.hiddenSizes,
      outputSize: state.dataset.outputSize,
      activation: state.activation,
      task: state.dataset.task,
      seed: 7,
    });
    state.rng = window.NNEngine.createRng(99);
    state.epoch = 0;
    state.batchIdx = 0;
    state.history = [];
    recordHistoryPoint();

    if (warmStart) {
      const targetEpochs = state.dataset.defaultPreset.warmStartEpochs || state.maxEpochs;
      for (let e = 0; e < targetEpochs; e++) {
        window.NNEngine.trainEpoch(state.net, state.dataset.train, {
          lr: state.lr,
          batchSize: state.batchSize,
          optimizer: state.optimizer,
          weightDecay: state.weightDecay,
          rng: state.rng,
        });
        state.epoch += 1;
        recordHistoryPoint();
      }
      state.isDone = state.epoch >= state.maxEpochs;
    }

    state.batchIdx = 0;
    state.epochOrder = window.NNEngine.shuffleIndices(
      state.dataset.train.length,
      state.rng
    );

    syncConfigUi();
    updateForwardPass();
    renderLayerControls();
    renderNetworkGraph();
    paintAllCanvases();
    refreshTransportUi();
    renderTrainSidebar();
    renderTestSidebar();
  }

  function recordHistoryPoint() {
    const trainEval = window.NNEngine.evaluate(state.net, state.dataset.train);
    const testEval = window.NNEngine.evaluate(state.net, state.dataset.test);
    state.history.push({
      epoch: state.epoch,
      trainLoss: trainEval.loss,
      testLoss: testEval.loss,
      trainMetric: trainEval.metric,
      testMetric: testEval.metric,
    });
  }

  function updateForwardPass() {
    state.lastForward = window.NNEngine.forward(state.net, getInputVector());
  }

  function syncConfigUi() {
    const params = window.NNEngine.countParameters(state.net);
    dom.paramBadge.textContent = `${params.total.toLocaleString()} params (${params.weights.toLocaleString()}w + ${params.biases.toLocaleString()}b)`;
    dom.layersCount.textContent = String(state.hiddenSizes.length);
    dom.layersDec.disabled = state.hiddenSizes.length <= 0;
    dom.layersInc.disabled = state.hiddenSizes.length >= 2;
    dom.inputTag.textContent = state.mode === "train" ? "Training row" : "Interactive";
    dom.trainSampleBanner.hidden = state.mode !== "train" || state.dataset.kind === "image28";
    dom.mnistTrueLabel.hidden = !(
      state.dataset.kind === "image28" && state.activeTrueLabel !== null
    );
    if (state.activeTrueLabel !== null && state.dataset.kind === "image28") {
      dom.mnistTrueLabel.textContent = `Label ${state.activeTrueLabel}`;
    }
    dom.mnistViewLabel.textContent =
      state.mode === "train" ? "Current training image" : "Draw a digit (0-9)";
    dom.drawTip.hidden = state.mode === "train";
    dom.btnClearPad.hidden = state.mode === "train";
  }

  // --- Sliders (Study + Sleep, clean raw units only) ---
  function buildSliders() {
    dom.slidersContainer.innerHTML = "";
    state.dataset.features.forEach((feat, idx) => {
      const row = document.createElement("div");
      row.className = "slider-row";
      const top = document.createElement("div");
      top.className = "slider-top";
      const name = document.createElement("label");
      name.className = "slider-name";
      name.htmlFor = `feat-input-${feat.key}`;
      name.textContent = feat.label;
      const val = document.createElement("span");
      val.className = "slider-val";
      val.id = `feat-val-${feat.key}`;
      val.textContent = feat.format(state.rawInput[idx]);
      top.append(name, val);

      const slider = document.createElement("input");
      slider.type = "range";
      slider.id = `feat-input-${feat.key}`;
      slider.min = String(feat.min);
      slider.max = String(feat.max);
      slider.step = String(feat.step);
      slider.value = String(state.rawInput[idx]);
      slider.addEventListener("input", () => {
        state.rawInput[idx] = Number(slider.value);
        state.activeTrueLabel = null;
        state.selectedTestId = null;
        onInputChanged();
      });

      row.append(top, slider);
      dom.slidersContainer.appendChild(row);
    });
  }

  function syncSlidersFromState() {
    if (state.dataset.kind !== "tabular2d") return;
    state.dataset.features.forEach((feat, idx) => {
      const el = document.getElementById(`feat-input-${feat.key}`);
      const valEl = document.getElementById(`feat-val-${feat.key}`);
      if (el) el.value = String(state.rawInput[idx]);
      if (valEl) valEl.textContent = feat.format(state.rawInput[idx]);
    });
  }

  function onInputChanged() {
    syncConfigUi();
    syncSlidersFromState();
    updateForwardPass();
    renderNetworkGraph();
    paintAllCanvases();
    highlightSelectedTestItem();
  }

  // --- Study + Sleep 2D Surface ---
  function paintSurfaceCanvas() {
    if (!state.dataset || state.dataset.kind !== "tabular2d") return;
    const canvas = dom.surfaceCanvas;
    const ctx = canvas.getContext("2d");
    const w = canvas.width;
    const h = canvas.height;
    const gridW = 52;
    const gridH = 44;
    const off = document.createElement("canvas");
    off.width = gridW;
    off.height = gridH;
    const octx = off.getContext("2d");
    const img = octx.createImageData(gridW, gridH);

    for (let gy = 0; gy < gridH; gy++) {
      const yNorm = 1 - gy / (gridH - 1);
      for (let gx = 0; gx < gridW; gx++) {
        const xNorm = gx / (gridW - 1);
        const pred = window.NNEngine.forward(state.net, [xNorm, yNorm]).acts[
          state.net.layers.length
        ][0];
        const [r, g, b] = marksRgb(pred);
        const idx = (gy * gridW + gx) * 4;
        img.data[idx] = r;
        img.data[idx + 1] = g;
        img.data[idx + 2] = b;
        img.data[idx + 3] = 255;
      }
    }
    octx.putImageData(img, 0, 0);
    ctx.imageSmoothingEnabled = true;
    ctx.drawImage(off, 0, 0, w, h);

    // Subtle test points
    const pts = state.mode === "train" ? state.dataset.train.slice(0, 120) : state.dataset.test;
    for (let i = 0; i < pts.length; i++) {
      const row = pts[i];
      const [r, g, b] = marksRgb(row.y);
      ctx.beginPath();
      ctx.arc(row.x[0] * w, (1 - row.x[1]) * h, 2.7, 0, Math.PI * 2);
      ctx.fillStyle = `rgb(${r},${g},${b})`;
      ctx.fill();
      ctx.strokeStyle = "rgba(0,0,0,0.45)";
      ctx.lineWidth = 0.7;
      ctx.stroke();
    }

    // Current crosshair
    const norm = getInputVector();
    const cx = norm[0] * w;
    const cy = (1 - norm[1]) * h;
    ctx.beginPath();
    ctx.arc(cx, cy, 7, 0, Math.PI * 2);
    ctx.strokeStyle = "#ffffff";
    ctx.lineWidth = 2.6;
    ctx.stroke();
    ctx.beginPath();
    ctx.arc(cx, cy, 7, 0, Math.PI * 2);
    ctx.strokeStyle = "#09090b";
    ctx.lineWidth = 1.2;
    ctx.stroke();
  }

  function handleSurfacePointer(event) {
    if (state.dataset.kind !== "tabular2d") return;
    const rect = dom.surfaceCanvas.getBoundingClientRect();
    const xNorm = Math.max(0, Math.min(1, (event.clientX - rect.left) / rect.width));
    const yNorm = Math.max(0, Math.min(1, 1 - (event.clientY - rect.top) / rect.height));
    const [studyF, sleepF] = state.dataset.features;
    const snap = (v, f) => Math.max(f.min, Math.min(f.max, Math.round(v / f.step) * f.step));
    state.rawInput[0] = snap(studyF.denormalize(xNorm), studyF);
    state.rawInput[1] = snap(sleepF.denormalize(yNorm), sleepF);
    state.activeTrueLabel = null;
    state.selectedTestId = null;
    onInputChanged();
  }

  // --- MNIST Drawing Pad (224x224 -> 28x28 area-averaged) ---
  function paintGrayscale28(canvas, vec784) {
    const ctx = canvas.getContext("2d");
    const off = document.createElement("canvas");
    off.width = 28;
    off.height = 28;
    const octx = off.getContext("2d");
    const img = octx.createImageData(28, 28);
    for (let i = 0; i < 784; i++) {
      const v = Math.round(Math.max(0, Math.min(1, vec784[i])) * 255);
      const p = i * 4;
      img.data[p] = v;
      img.data[p + 1] = v;
      img.data[p + 2] = v;
      img.data[p + 3] = 255;
    }
    octx.putImageData(img, 0, 0);
    ctx.imageSmoothingEnabled = false;
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.drawImage(off, 0, 0, canvas.width, canvas.height);
  }

  function paintDrawCanvasFromInput() {
    paintGrayscale28(dom.drawCanvas, state.mnistInput);
  }

  function clearDrawPad() {
    state.mnistInput.fill(0);
    state.activeTrueLabel = null;
    state.selectedTestId = null;
    paintDrawCanvasFromInput();
    onInputChanged();
  }

  function drawBrushStroke(fromPt, toPt) {
    const ctx = dom.drawCanvas.getContext("2d");
    ctx.save();
    ctx.lineCap = "round";
    ctx.lineJoin = "round";
    ctx.lineWidth = 18;
    ctx.strokeStyle = "#ffffff";
    ctx.beginPath();
    ctx.moveTo(fromPt.x, fromPt.y);
    ctx.lineTo(toPt.x, toPt.y);
    ctx.stroke();
    ctx.restore();

    // Area-average each 8x8 block down to a crisp 28x28 vector
    const imgData = ctx.getImageData(0, 0, 224, 224).data;
    for (let gy = 0; gy < 28; gy++) {
      for (let gx = 0; gx < 28; gx++) {
        let sum = 0;
        for (let py = 0; py < 8; py++) {
          const rowOff = ((gy * 8 + py) * 224 + gx * 8) * 4;
          for (let px = 0; px < 8; px++) {
            sum += imgData[rowOff + px * 4];
          }
        }
        state.mnistInput[gy * 28 + gx] = sum / (64 * 255);
      }
    }
    state.activeTrueLabel = null;
    state.selectedTestId = null;
    syncConfigUi();
    updateForwardPass();
    renderNetworkGraph();
    if (mnistInputCanvas) paintGrayscale28(mnistInputCanvas, state.mnistInput);
    highlightSelectedTestItem();
  }

  // --- Hidden Neuron Visual Tiles ---
  function paintWeightMap28(canvas, weights784) {
    const ctx = canvas.getContext("2d");
    const off = document.createElement("canvas");
    off.width = 28;
    off.height = 28;
    const octx = off.getContext("2d");
    const img = octx.createImageData(28, 28);
    let maxAbs = 0.05;
    for (let i = 0; i < 784; i++) {
      const a = Math.abs(weights784[i]);
      if (a > maxAbs) maxAbs = a;
    }
    for (let i = 0; i < 784; i++) {
      const [r, g, b] = divergingWeightRgb(weights784[i], maxAbs);
      const p = i * 4;
      img.data[p] = r;
      img.data[p + 1] = g;
      img.data[p + 2] = b;
      img.data[p + 3] = 255;
    }
    octx.putImageData(img, 0, 0);
    ctx.imageSmoothingEnabled = false;
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.drawImage(off, 0, 0, canvas.width, canvas.height);
  }

  function paintHiddenTile(canvas, layerIdx, neuronIdx, showDot = false) {
    if (state.dataset.kind === "image28") {
      if (layerIdx === 1) {
        const layer = state.net.layers[0];
        const wSlice = layer.W.subarray(neuronIdx * 784, (neuronIdx + 1) * 784);
        paintWeightMap28(canvas, wSlice);
      }
      return;
    }

    // Study + Sleep 2D activation tile (teal scale, distinct from blue/red weights!)
    const ctx = canvas.getContext("2d");
    const w = canvas.width;
    const h = canvas.height;
    const grid = 14;
    const off = document.createElement("canvas");
    off.width = grid;
    off.height = grid;
    const octx = off.getContext("2d");
    const img = octx.createImageData(grid, grid);

    for (let gy = 0; gy < grid; gy++) {
      const yNorm = 1 - gy / (grid - 1);
      for (let gx = 0; gx < grid; gx++) {
        const xNorm = gx / (grid - 1);
        const act = window.NNEngine.forward(state.net, [xNorm, yNorm]).acts[layerIdx][
          neuronIdx
        ];
        const norm = state.activation === "relu" ? Math.min(1, act / 1.5) : act;
        const [r, g, b] = activationTileRgb(norm);
        const idx = (gy * grid + gx) * 4;
        img.data[idx] = r;
        img.data[idx + 1] = g;
        img.data[idx + 2] = b;
        img.data[idx + 3] = 255;
      }
    }
    octx.putImageData(img, 0, 0);
    ctx.imageSmoothingEnabled = true;
    ctx.drawImage(off, 0, 0, w, h);

    if (showDot) {
      const norm = getInputVector();
      const px = norm[0] * w;
      const py = (1 - norm[1]) * h;
      ctx.beginPath();
      ctx.arc(px, py, Math.max(2.5, w * 0.055), 0, Math.PI * 2);
      ctx.fillStyle = "#ffffff";
      ctx.fill();
      ctx.strokeStyle = "#09090b";
      ctx.lineWidth = 1.2;
      ctx.stroke();
    }
  }

  function paintAllCanvases() {
    if (!state.dataset || !state.net) return;
    if (state.dataset.kind === "tabular2d") {
      paintSurfaceCanvas();
    } else {
      paintDrawCanvasFromInput();
      if (mnistInputCanvas) paintGrayscale28(mnistInputCanvas, state.mnistInput);
    }
    tileCanvases.forEach((entry) => {
      paintHiddenTile(entry.canvas, entry.layer, entry.neuron, state.dataset.kind === "tabular2d");
    });
  }

  // Plain-English caption for Study + Sleep hidden neurons
  function describeStudyNeuron(layerIdx, neuronIdx) {
    let bestAct = -Infinity;
    let bestX = 0.5;
    let bestY = 0.5;
    for (let gy = 0; gy < 9; gy++) {
      const y = gy / 8;
      for (let gx = 0; gx < 9; gx++) {
        const x = gx / 8;
        const a = window.NNEngine.forward(state.net, [x, y]).acts[layerIdx][neuronIdx];
        if (a > bestAct) {
          bestAct = a;
          bestX = x;
          bestY = y;
        }
      }
    }
    const studyH = state.dataset.features[0].denormalize(bestX).toFixed(1);
    const sleepH = state.dataset.features[1].denormalize(bestY).toFixed(1);
    return `Fires highest near Study ${studyH} h, Sleep ${sleepH} h`;
  }

  // --- Layer Steppers ---
  function renderLayerControls() {
    dom.layerControlsBar.innerHTML = "";
    if (state.hiddenSizes.length === 0) {
      const note = document.createElement("span");
      note.className = "layer-chip";
      note.textContent = "0 hidden layers (direct linear connection)";
      dom.layerControlsBar.appendChild(note);
      return;
    }
    const [minN, maxN] = state.dataset.hiddenRange;
    state.hiddenSizes.forEach((count, hIdx) => {
      const chip = document.createElement("div");
      chip.className = "layer-chip";
      const label = document.createElement("span");
      label.textContent = `Hidden ${hIdx + 1}`;
      const stepper = document.createElement("div");
      stepper.className = "stepper";

      const dec = document.createElement("button");
      dec.type = "button";
      dec.className = "step-btn";
      dec.textContent = "−";
      dec.disabled = count <= minN;
      dec.setAttribute("aria-label", `Remove neuron from hidden layer ${hIdx + 1}`);
      dec.addEventListener("click", () => {
        state.hiddenSizes[hIdx] = Math.max(minN, state.hiddenSizes[hIdx] - 1);
        rebuildNetwork({ warmStart: false });
      });

      const val = document.createElement("span");
      val.className = "step-val";
      val.textContent = String(count);

      const inc = document.createElement("button");
      inc.type = "button";
      inc.className = "step-btn";
      inc.textContent = "+";
      inc.disabled = count >= maxN;
      inc.setAttribute("aria-label", `Add neuron to hidden layer ${hIdx + 1}`);
      inc.addEventListener("click", () => {
        state.hiddenSizes[hIdx] = Math.min(maxN, state.hiddenSizes[hIdx] + 1);
        rebuildNetwork({ warmStart: false });
      });

      stepper.append(dec, val, inc);
      chip.append(label, stepper);
      dom.layerControlsBar.appendChild(chip);
    });
  }

  // --- Network SVG Graph (Smooth Curved Bezier Paths) ---
  function computePositions(width, height) {
    const isImage = state.dataset.kind === "image28";
    const visualSizes = isImage ? [1, ...state.net.hiddenSizes, state.net.outputSize] : state.net.sizes;
    const totalCols = visualSizes.length;
    const leftPad = isImage ? 64 : 112;
    const rightPad = isImage ? 104 : 148;
    const topPad = 32;
    const bottomPad = 20;
    const usableW = Math.max(260, width - leftPad - rightPad);
    const usableH = Math.max(260, height - topPad - bottomPad);

    const cols = [];
    for (let c = 0; c < totalCols; c++) {
      const count = visualSizes[c];
      const x = leftPad + (c / (totalCols - 1)) * usableW;
      const col = [];
      for (let j = 0; j < count; j++) {
        col.push({ x, y: topPad + ((j + 0.5) / count) * usableH });
      }
      cols.push(col);
    }
    return cols;
  }

  function renderNetworkGraph() {
    if (!state.net || !state.lastForward) return;
    const rect = dom.graphStage.getBoundingClientRect();
    const width = Math.max(560, Math.round(rect.width || 680));
    const height = Math.round(rect.height || 492);
    dom.nnSvg.setAttribute("viewBox", `0 0 ${width} ${height}`);
    dom.nnSvg.innerHTML = "";
    dom.tilesLayer.innerHTML = "";
    tileCanvases.clear();
    mnistInputCanvas = null;

    const isImage = state.dataset.kind === "image28";
    const isDark = getRenderedScheme() === "dark";
    const positions = computePositions(width, height);
    const totalLayers = positions.length;
    const fwd = state.lastForward;
    const hovered = state.hoveredNode;

    // Column titles
    for (let c = 0; c < totalLayers; c++) {
      const txt = createSvgEl("text", {
        x: positions[c][0].x,
        y: 16,
        "text-anchor": "middle",
        class: "node-sub",
      });
      txt.textContent =
        c === 0 ? (isImage ? "28x28" : "Inputs") : c === totalLayers - 1 ? "Output" : `Hidden ${c}`;
      dom.nnSvg.appendChild(txt);
    }

    // Scale edge thickness by weights or live signals
    let maxMag = 0.6;
    for (let l = 0; l < state.net.layers.length; l++) {
      const layer = state.net.layers[l];
      if (isImage && l === 0) continue; // image -> H1 shown as 28x28 heatmaps
      const prevA = fwd.acts[l];
      for (let dst = 0; dst < layer.nOut; dst++) {
        for (let src = 0; src < layer.nIn; src++) {
          const w = layer.W[dst * layer.nIn + src];
          const val = state.edgeView === "signals" ? w * prevA[src] : w;
          const a = Math.abs(val);
          if (a > maxMag) maxMag = a;
        }
      }
    }

    // Winner output index for classification highlighting
    let winnerIdx = -1;
    if (state.dataset.task === "classification") {
      const out = fwd.acts[totalLayers - 1];
      winnerIdx = 0;
      for (let i = 1; i < out.length; i++) if (out[i] > out[winnerIdx]) winnerIdx = i;
    }

    // 1. Curved Bezier Edges
    const edgeGroup = createSvgEl("g");
    const pillGroup = createSvgEl("g");
    const placedBoxes = [];
    const pillW = 32;
    const pillH = 13;
    const candidateTs = [0.5, 0.34, 0.66, 0.25, 0.75];

    function placePill(x1, y1, cx1, cy1, cx2, cy2, x2, y2, label, force) {
      let chosen = null;
      for (const t of candidateTs) {
        const u = 1 - t;
        const px = u*u*u*x1 + 3*u*u*t*cx1 + 3*u*t*t*cx2 + t*t*t*x2;
        const py = u*u*u*y1 + 3*u*u*t*cy1 + 3*u*t*t*cy2 + t*t*t*y2;
        const box = { l: px - pillW/2 - 1, r: px + pillW/2 + 1, t: py - pillH/2 - 1, b: py + pillH/2 + 1 };
        const clash = placedBoxes.some((o) => !(box.r < o.l || box.l > o.r || box.b < o.t || box.t > o.b));
        if (!clash) {
          chosen = { px, py, box };
          break;
        }
      }
      if (!chosen && force) {
        const px = (x1 + x2) / 2;
        const py = (y1 + y2) / 2;
        chosen = { px, py, box: null };
      }
      if (!chosen) return;
      if (chosen.box) placedBoxes.push(chosen.box);
      pillGroup.appendChild(createSvgEl("rect", {
        x: chosen.px - pillW/2, y: chosen.py - pillH/2, width: pillW, height: pillH, rx: 3.5, class: "edge-pill-bg",
      }));
      const txt = createSvgEl("text", { x: chosen.px, y: chosen.py, class: "edge-pill-text" });
      txt.textContent = label;
      pillGroup.appendChild(txt);
    }

    for (let l = 0; l < state.net.layers.length; l++) {
      const layer = state.net.layers[l];
      if (isImage && l === 0) {
        // Soft curved summary connectors from the 28x28 input box to each H1 tile
        const p1 = positions[0][0];
        for (let dst = 0; dst < layer.nOut; dst++) {
          const p2 = positions[1][dst];
          const xStart = p1.x + 30;
          const xEnd = p2.x - (state.hiddenSizes.length > 0 ? 58 : 18);
          const dx = (xEnd - xStart) * 0.45;
          const hit = hovered && hovered.layer === 1 && hovered.neuron === dst;
          edgeGroup.appendChild(createSvgEl("path", {
            d: `M ${xStart} ${p1.y} C ${xStart + dx} ${p1.y}, ${xEnd - dx} ${p2.y}, ${xEnd} ${p2.y}`,
            stroke: cssColor("--muted"),
            "stroke-width": hit ? "2" : "1.1",
            "stroke-opacity": hovered ? (hit ? "0.7" : "0.08") : "0.28",
            class: "edge-path",
          }));
        }
        continue;
      }

      const prevA = fwd.acts[l];
      const hasTileOnDst = l + 1 < totalLayers - 1 && !isImage;
      for (let dst = 0; dst < layer.nOut; dst++) {
        const p2 = positions[l + 1][dst];
        for (let src = 0; src < layer.nIn; src++) {
          const p1 = positions[l][src];
          const w = layer.W[dst * layer.nIn + src];
          const val = state.edgeView === "signals" ? w * prevA[src] : w;
          const [r, g, b] = divergingWeightRgb(val, maxMag);
          const mag = Math.min(1, Math.abs(val) / maxMag);
          const isHit =
            hovered &&
            ((hovered.layer === l && hovered.neuron === src) ||
              (hovered.layer === l + 1 && hovered.neuron === dst));
          const opacity = hovered
            ? isHit ? 0.96 : 0.06
            : state.edgeView === "signals"
              ? 0.14 + mag * 0.82
              : 0.25 + mag * 0.7;
          const strokeWidth = isHit ? 1.8 + mag * 3.8 : 0.9 + mag * 3.2;
          const xEnd = hasTileOnDst ? p2.x - 62 : p2.x;
          const dx = (xEnd - p1.x) * 0.45;
          const cx1 = p1.x + dx;
          const cx2 = xEnd - dx;

          const path = createSvgEl("path", {
            d: `M ${p1.x} ${p1.y} C ${cx1} ${p1.y}, ${cx2} ${p2.y}, ${xEnd} ${p2.y}`,
            stroke: `rgb(${r},${g},${b})`,
            "stroke-width": strokeWidth.toFixed(2),
            "stroke-opacity": opacity.toFixed(2),
            class: "edge-path",
          });
          path.dataset.l = String(l);
          path.dataset.src = String(src);
          path.dataset.dst = String(dst);
          edgeGroup.appendChild(path);

          if (state.showNumbers && (!hovered || isHit)) {
            placePill(p1.x, p1.y, cx1, p1.y, cx2, p2.y, xEnd, p2.y, val.toFixed(2), Boolean(hovered));
          }
        }
      }
    }
    dom.nnSvg.appendChild(edgeGroup);
    if (state.showNumbers) dom.nnSvg.appendChild(pillGroup);

    // 2. Input Node(s)
    if (isImage) {
      const p = positions[0][0];
      const inp = document.createElement("canvas");
      inp.className = "input-thumb-canvas";
      inp.width = 56;
      inp.height = 56;
      inp.style.width = "56px";
      inp.style.height = "56px";
      inp.style.left = `${(p.x / width) * 100}%`;
      inp.style.top = `${(p.y / height) * 100}%`;
      paintGrayscale28(inp, state.mnistInput);
      dom.tilesLayer.appendChild(inp);
      mnistInputCanvas = inp;
    } else {
      state.dataset.features.forEach((feat, j) => {
        const { x, y } = positions[0][j];
        const radius = 22;
        const g = createSvgEl("g");
        g.appendChild(createSvgEl("circle", {
          cx: x, cy: y, r: radius,
          fill: isDark ? "#18181c" : "#f4f4f5",
          stroke: cssColor("--border"),
          "stroke-width": 1.6,
        }));
        const vTxt = createSvgEl("text", { x, y, class: "node-bias-text", fill: cssColor("--ink") });
        vTxt.textContent = feat.format(state.rawInput[j]).replace(" h", "h");
        const lbl = createSvgEl("text", { x: x - radius - 10, y: y + 4, "text-anchor": "end", class: "node-label" });
        lbl.textContent = feat.shortLabel;
        g.append(vTxt, lbl);
        dom.nnSvg.appendChild(g);
      });
    }

    // 3. Hidden & Output Nodes
    for (let l = 1; l < totalLayers; l++) {
      const count = positions[l].length;
      const isOutput = l === totalLayers - 1;
      const radius = isOutput ? (isImage ? 14 : 24) : isImage ? (count >= 10 ? 12 : 14) : count >= 7 ? 15 : 18;

      for (let j = 0; j < count; j++) {
        const { x, y } = positions[l][j];
        const act = fwd.acts[l][j];
        const z = fwd.zs[l][j];
        const bias = state.net.layers[l - 1].b[j];
        const actNorm = Math.max(0, Math.min(1, act));
        const shade = Math.round(isDark ? 20 + actNorm * 230 : 250 - actNorm * 205);
        const fill = `rgb(${shade},${shade},${shade})`;
        const txtInk = isDark ? (actNorm > 0.55 ? "#09090b" : "#f4f4f5") : actNorm > 0.55 ? "#f4f4f5" : "#09090b";

        const isTrueClass = isOutput && isImage && state.activeTrueLabel !== null && state.activeTrueLabel === j;
        const g = createSvgEl("g", {
          class: "neuron-group",
          tabindex: "0",
          role: "button",
          "aria-label": isOutput
            ? `Output ${state.dataset.outputLabels[j]}, click to inspect math`
            : `Hidden ${l} neuron ${j + 1}, click to inspect math`,
        });

        g.appendChild(createSvgEl("circle", {
          cx: x, cy: y, r: radius,
          fill,
          stroke: isTrueClass
            ? cssColor("--true-ring")
            : hovered && hovered.layer === l && hovered.neuron === j
              ? cssColor("--accent")
              : cssColor("--border"),
          "stroke-width": isTrueClass || (hovered && hovered.layer === l && hovered.neuron === j) ? 3 : 1.5,
          class: "neuron-circle",
        }));

        if (state.showBiases) {
          const bTxt = createSvgEl("text", { x, y, class: "node-bias-text", fill: txtInk });
          bTxt.textContent = bias >= 0 ? `+${bias.toFixed(1)}` : bias.toFixed(1);
          g.appendChild(bTxt);
        } else if (isOutput && isImage) {
          const dTxt = createSvgEl("text", { x, y, class: "node-bias-text", fill: txtInk });
          dTxt.textContent = String(j);
          g.appendChild(dTxt);
        }

        // Output bars / readouts
        if (isOutput && !isImage) {
          const marks = Math.max(0, Math.min(100, act * 100));
          const barX = x + radius + 14;
          const barW = 92;
          const [mr, mg, mb] = marksRgb(actNorm);
          const big = createSvgEl("text", { x: barX, y: y - 10, class: "marks-big-svg" });
          big.textContent = `${marks.toFixed(1)} / 100`;
          const track = createSvgEl("rect", { x: barX, y: y - 1, width: barW, height: 11, rx: 5.5, class: "output-bar-track" });
          const fillBar = createSvgEl("rect", { x: barX, y: y - 1, width: ((marks / 100) * barW).toFixed(1), height: 11, rx: 5.5, fill: `rgb(${mr},${mg},${mb})` });
          const sub = createSvgEl("text", { x: barX, y: y + 24, class: "node-sub" });
          sub.textContent = "Predicted marks";
          g.append(big, track, fillBar, sub);
        } else if (isOutput && isImage) {
          const barX = x + radius + (state.showBiases ? 18 : 8);
          const barW = state.showBiases ? 40 : 46;
          if (state.showBiases) {
            const dl = createSvgEl("text", { x: x + radius + 6, y: y + 3.5, class: "node-label" });
            dl.textContent = String(j);
            g.appendChild(dl);
          }
          const track = createSvgEl("rect", { x: barX, y: y - 4, width: barW, height: 8, rx: 4, class: "output-bar-track" });
          const fillBar = createSvgEl("rect", {
            x: barX, y: y - 4, width: (actNorm * barW).toFixed(1), height: 8, rx: 4,
            class: `output-bar-fill${j === winnerIdx ? " winner" : ""}`,
          });
          const pct = createSvgEl("text", { x: barX + barW + 6, y: y + 3.5, class: "node-sub" });
          pct.textContent = `${(actNorm * 100).toFixed(0)}%`;
          g.append(track, fillBar, pct);
        }

        // Hover / Click interactions
        const showTip = (event) => {
          state.hoveredNode = { layer: l, neuron: j };
          positionTooltip(event, l, j, z, act, bias);
          highlightHoveredEdges();
        };
        const hideTip = () => {
          state.hoveredNode = null;
          dom.tooltip.hidden = true;
          highlightHoveredEdges();
        };
        g.addEventListener("pointerenter", showTip);
        g.addEventListener("pointermove", showTip);
        g.addEventListener("pointerleave", hideTip);
        g.addEventListener("click", () => {
          dom.tooltip.hidden = true;
          openNeuronModal(l, j);
        });
        g.addEventListener("keydown", (e) => {
          if (e.key === "Enter" || e.key === " ") {
            e.preventDefault();
            openNeuronModal(l, j);
          }
        });
        dom.nnSvg.appendChild(g);

        // Attach mini visual tile beside hidden neurons
        if (!isOutput && (!isImage || l === 1)) {
          const tileSize = isImage ? (count >= 10 ? 28 : 34) : count >= 7 ? 32 : 44;
          const tile = document.createElement("canvas");
          tile.className = "neuron-tile";
          tile.width = tileSize;
          tile.height = tileSize;
          tile.style.width = `${tileSize}px`;
          tile.style.height = `${tileSize}px`;
          tile.style.left = `${((x - radius - tileSize / 2 - 6) / width) * 100}%`;
          tile.style.top = `${(y / height) * 100}%`;
          dom.tilesLayer.appendChild(tile);
          paintHiddenTile(tile, l, j, !isImage);
          tileCanvases.set(`${l}-${j}`, { canvas: tile, layer: l, neuron: j });
        }
      }
    }
  }

  function highlightHoveredEdges() {
    if (!state.hoveredNode) {
      renderNetworkGraph();
      return;
    }
    const { layer: hL, neuron: hN } = state.hoveredNode;
    const paths = dom.nnSvg.querySelectorAll(".edge-path[data-l]");
    paths.forEach((p) => {
      const l = Number(p.dataset.l);
      const src = Number(p.dataset.src);
      const dst = Number(p.dataset.dst);
      const hit = (l === hL && src === hN) || (l + 1 === hL && dst === hN);
      p.setAttribute("stroke-opacity", hit ? "0.96" : "0.06");
    });
  }

  function positionTooltip(event, layer, neuron, z, act, bias) {
    const isOutput = layer === state.net.sizes.length - 1;
    const isImage = state.dataset.kind === "image28";
    const title = isOutput
      ? isImage ? `Digit ${neuron}` : "Output: Marks"
      : `Hidden ${layer} · Neuron ${neuron + 1}`;
    const actText = isOutput
      ? isImage ? `${(act * 100).toFixed(1)}%` : `${(act * 100).toFixed(1)} marks`
      : act.toFixed(3);
    const plainLine =
      !isOutput && !isImage
        ? `<div class="tt-plain">${describeStudyNeuron(layer, neuron)}</div>`
        : "";
    dom.tooltip.innerHTML = `
      <div class="tt-title">${title}</div>
      <div class="tt-row"><span>z (sum + b)</span><span>${z.toFixed(3)}</span></div>
      <div class="tt-row"><span>bias b</span><span>${bias.toFixed(3)}</span></div>
      <div class="tt-row"><span>${isOutput ? "prediction" : "activation"}</span><span>${actText}</span></div>
      ${plainLine}
      <div class="tt-hint">Click for full math</div>
    `;
    dom.tooltip.hidden = false;
    const x = Math.min(window.innerWidth - 250, event.clientX + 14);
    const y = Math.min(window.innerHeight - 140, event.clientY + 14);
    dom.tooltip.style.left = `${Math.max(8, x)}px`;
    dom.tooltip.style.top = `${Math.max(8, y)}px`;
  }

  // --- Neuron Math Inspector Modal ---
  function openNeuronModal(layerIndex, neuronIndex) {
    const info = window.NNEngine.inspectNeuron(state.net, state.lastForward, layerIndex, neuronIndex);
    const isImage = state.dataset.kind === "image28";
    const isH1 = layerIndex === 1;
    const isOutput = info.isOutput;

    dom.modalTitle.textContent = isOutput
      ? isImage ? `Output Neuron: Digit ${neuronIndex}` : "Output Neuron: Predicted Marks"
      : `Hidden Layer ${layerIndex} · Neuron ${neuronIndex + 1}`;
    dom.modalSub.textContent = isOutput
      ? isImage
        ? "Weighted sum of incoming hidden values plus bias, passed through Softmax."
        : "Linear output: weighted sum plus bias (x 100 = marks out of 100)."
      : !isImage
        ? describeStudyNeuron(layerIndex, neuronIndex)
        : `Multiplies all 784 pixels by this neuron's weights, adds bias, then applies ${state.activation === "relu" ? "ReLU" : "Sigmoid"}.`;

    // Ben-style 3-grid inspector for MNIST H1 neurons
    if (isImage && isH1 && !isOutput) {
      dom.modalBody.innerHTML = `
        <div class="mnist-triad">
          <div class="mnist-triad-cell">
            <canvas id="triad-pixels" width="140" height="140"></canvas>
            <span class="mnist-triad-lbl">Pixels (0 to 1)</span>
          </div>
          <div class="mnist-triad-op">&times;</div>
          <div class="mnist-triad-cell">
            <canvas id="triad-weights" width="140" height="140"></canvas>
            <span class="mnist-triad-lbl">Weights (&minus; red / + blue)</span>
          </div>
          <div class="mnist-triad-op">=</div>
          <div class="mnist-triad-cell">
            <canvas id="triad-products" width="140" height="140"></canvas>
            <span class="mnist-triad-lbl">Pixel &times; Weight</span>
          </div>
        </div>
        <div class="sum-box">
          <div>Sum of 784 products = <strong>${info.weightedSum.toFixed(3)}</strong></div>
          <div>+ Bias (b) = <strong>${info.bias >= 0 ? "+" : ""}${info.bias.toFixed(3)}</strong></div>
          <div>= Total z = <strong>${info.z.toFixed(3)}</strong></div>
          <div>${state.activation === "relu" ? "ReLU" : "Sigmoid"}(${info.z.toFixed(2)}) = <strong>${info.output.toFixed(3)}</strong></div>
        </div>
        <div class="modal-card">
          <div class="modal-card-title">${state.activation === "relu" ? "ReLU(z) = max(0, z)" : "Sigmoid(z) = 1 / (1 + e^-z)"}</div>
          ${buildActivationCurveSvg(state.activation, info.z, info.output)}
        </div>
      `;
      dom.modal.showModal();
      paintGrayscale28(document.getElementById("triad-pixels"), info.rawInputs);
      paintWeightMap28(document.getElementById("triad-weights"), info.rawWeights);
      const products = new Float32Array(784);
      for (let i = 0; i < 784; i++) products[i] = info.rawInputs[i] * info.rawWeights[i];
      paintWeightMap28(document.getElementById("triad-products"), products);
      return;
    }

    // Standard step-by-step arithmetic table for Study+Sleep or Digits H2/Output
    const rowsHtml = info.terms
      .map((term) => {
        let name = `H${layerIndex - 1} · N${term.inputIndex + 1}`;
        let valText = term.inputValue.toFixed(3);
        if (isH1 && !isImage) {
          const feat = state.dataset.features[term.inputIndex];
          name = `${feat.label} (${feat.format(state.rawInput[term.inputIndex])})`;
        }
        return `
          <tr>
            <td>${name}</td>
            <td class="num">${valText}</td>
            <td class="num">${term.weight >= 0 ? "+" : ""}${term.weight.toFixed(3)}</td>
            <td class="num">${term.product >= 0 ? "+" : ""}${term.product.toFixed(3)}</td>
          </tr>
        `;
      })
      .join("");

    let rightHtml = "";
    if (!isOutput) {
      rightHtml = `
        <div class="modal-card">
          <div class="modal-card-title">${state.activation === "relu" ? "ReLU(z) = max(0, z)" : "Sigmoid(z) = 1 / (1 + e^-z)"}</div>
          ${buildActivationCurveSvg(state.activation, info.z, info.output)}
        </div>
      `;
    } else if (isImage) {
      const bars = info.allOutputProbs
        .map((prob, d) => `
          <div class="softmax-bar-row">
            <span>Digit ${d}</span>
            <div class="softmax-track"><div class="softmax-fill" style="width:${(prob * 100).toFixed(1)}%"></div></div>
            <span style="text-align:right;font-family:var(--mono)">${(prob * 100).toFixed(1)}%</span>
          </div>
        `).join("");
      rightHtml = `<div class="modal-card"><div class="modal-card-title">Softmax class probabilities</div><div class="softmax-bars">${bars}</div></div>`;
    } else {
      rightHtml = `<div class="modal-card"><div class="modal-card-title">Predicted Marks</div><div style="font-family:var(--mono);font-size:28px;font-weight:800;">${(info.output * 100).toFixed(1)} / 100</div></div>`;
    }

    const showStudyTile = !isOutput && !isImage;
    dom.modalBody.innerHTML = `
      <div class="math-table-wrap">
        <table class="math-table">
          <thead><tr><th>Input</th><th class="num">Value</th><th class="num">Weight</th><th class="num">Product</th></tr></thead>
          <tbody>${rowsHtml}</tbody>
        </table>
      </div>
      <div class="sum-box">
        <div>Sum of products = <strong>${info.weightedSum.toFixed(4)}</strong></div>
        <div>+ Bias (b) = <strong>${info.bias >= 0 ? "+" : ""}${info.bias.toFixed(4)}</strong></div>
        <div>= Total z = <strong>${info.z.toFixed(4)}</strong></div>
        <div>Output = <strong>${isOutput ? (isImage ? `${(info.output * 100).toFixed(1)}%` : `${(info.output * 100).toFixed(1)} marks`) : info.output.toFixed(4)}</strong></div>
      </div>
      <div class="${showStudyTile ? "modal-bottom-grid" : ""}">
        ${rightHtml}
        ${showStudyTile ? `<div class="modal-card"><div class="modal-card-title">Activation map (Study &rarr;, Sleep &uarr;)</div><canvas id="modal-tile-canvas" class="modal-tile-canvas" width="200" height="168"></canvas></div>` : ""}
      </div>
    `;
    dom.modal.showModal();
    if (showStudyTile) {
      paintHiddenTile(document.getElementById("modal-tile-canvas"), layerIndex, neuronIndex, true);
    }
  }

  function buildActivationCurveSvg(activation, zVal, aVal) {
    const W = 340, H = 148, pad = 26;
    const xMin = -5, xMax = 5;
    const yMin = activation === "sigmoid" ? -0.15 : -0.5;
    const yMax = activation === "sigmoid" ? 1.15 : 5.0;
    const toX = (x) => pad + ((x - xMin) / (xMax - xMin)) * (W - 2 * pad);
    const toY = (y) => H - pad - ((y - yMin) / (yMax - yMin)) * (H - 2 * pad);
    const pts = [];
    for (let i = 0; i <= 60; i++) {
      const x = xMin + (i / 60) * (xMax - xMin);
      pts.push(`${toX(x).toFixed(1)},${toY(window.NNEngine.activationValue(activation, x)).toFixed(1)}`);
    }
    const cx = toX(Math.max(xMin, Math.min(xMax, zVal)));
    const cy = toY(Math.max(yMin, Math.min(yMax, aVal)));
    return `
      <svg viewBox="0 0 ${W} ${H}" style="width:100%;height:auto;display:block;">
        <line x1="${pad}" y1="${toY(0)}" x2="${W - pad}" y2="${toY(0)}" stroke="var(--border)" stroke-width="1.2" />
        <line x1="${toX(0)}" y1="${pad}" x2="${toX(0)}" y2="${H - pad}" stroke="var(--border)" stroke-width="1.2" />
        <polyline fill="none" stroke="var(--accent)" stroke-width="2.6" points="${pts.join(" ")}" />
        <circle cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" r="5.5" fill="var(--test-line)" stroke="var(--panel)" stroke-width="2" />
        <text x="${W - pad}" y="${toY(0) - 5}" text-anchor="end" fill="var(--muted)" font-size="10">z = ${zVal.toFixed(2)}</text>
        <text x="${toX(0) + 5}" y="${pad + 8}" fill="var(--muted)" font-size="10">a = ${aVal.toFixed(2)}</text>
      </svg>
    `;
  }

  // --- Test Sidebar (List for Study+Sleep, Cached 28x28 Grid for MNIST) ---
  function buildTestFilterPills() {
    dom.testFilters.innerHTML = "";
    const options = state.dataset.kind === "image28"
      ? [{ id: "all", label: "All (200)" }, { id: "errors", label: "Mistakes" }]
      : [{ id: "all", label: "All (200)" }, { id: "errors", label: "Biggest errors" }];
    options.forEach((opt) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = `pill-btn${state.testFilter === opt.id ? " active" : ""}`;
      btn.textContent = opt.label;
      btn.addEventListener("click", () => {
        state.testFilter = opt.id;
        dom.testFilters.querySelectorAll(".pill-btn").forEach((el) => el.classList.toggle("active", el === btn));
        renderTestSidebar();
      });
      dom.testFilters.appendChild(btn);
    });
  }

  function buildMnistThumbGridOnce() {
    dom.testImageGrid.innerHTML = "";
    mnistThumbButtons = [];
    const frag = document.createDocumentFragment();
    state.dataset.test.forEach((row) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "thumb-btn";
      btn.dataset.id = String(row.id);
      const canvas = document.createElement("canvas");
      canvas.width = 28;
      canvas.height = 28;
      paintGrayscale28(canvas, row.x);
      const lbl = document.createElement("span");
      lbl.className = "thumb-label";
      lbl.textContent = String(row.y);
      btn.append(canvas, lbl);
      btn.addEventListener("click", () => {
        state.mnistInput.set(row.x);
        state.selectedTestId = row.id;
        state.activeTrueLabel = row.y;
        paintDrawCanvasFromInput();
        onInputChanged();
      });
      frag.appendChild(btn);
      mnistThumbButtons.push({ btn, row });
    });
    dom.testImageGrid.appendChild(frag);
  }

  function highlightSelectedTestItem() {
    if (state.dataset.kind === "image28") {
      mnistThumbButtons.forEach(({ btn, row }) => {
        btn.classList.toggle("selected", row.id === state.selectedTestId);
      });
    } else {
      dom.testList.querySelectorAll(".test-row").forEach((btn) => {
        btn.classList.toggle("selected", Number(btn.dataset.id) === state.selectedTestId);
      });
    }
  }

  function renderTestSidebar() {
    if (!state.dataset || !state.net || state.mode !== "test") return;
    const latest = state.history[state.history.length - 1];
    dom.testMetricValue.textContent = formatMetric(latest.testMetric);
    const lastLayer = state.net.layers.length;

    if (state.dataset.kind === "image28") {
      let visibleCount = 0;
      mnistThumbButtons.forEach(({ btn, row }) => {
        const out = window.NNEngine.forward(state.net, row.x).acts[lastLayer];
        let best = 0;
        for (let c = 1; c < out.length; c++) if (out[c] > out[best]) best = c;
        const wrong = best !== row.y;
        btn.classList.toggle("wrong", wrong);
        btn.classList.toggle("selected", row.id === state.selectedTestId);
        const show = state.testFilter === "all" || wrong;
        btn.hidden = !show;
        if (show) visibleCount += 1;
        btn.title = `Actual ${row.y} · Pred ${best} (${(out[best] * 100).toFixed(0)}%)`;
      });
      dom.testCountBadge.textContent = String(visibleCount);
      return;
    }

    const enriched = state.dataset.test.map((row) => {
      const pred = window.NNEngine.forward(state.net, row.x).acts[lastLayer][0] * 100;
      const err = Math.abs(pred - row.targetRaw);
      return { row, pred, err, good: err <= 5 };
    });
    const list = state.testFilter === "errors"
      ? [...enriched].sort((a, b) => b.err - a.err).slice(0, 40)
      : enriched;
    dom.testCountBadge.textContent = String(list.length);
    dom.testList.innerHTML = "";
    const frag = document.createDocumentFragment();
    list.forEach(({ row, pred, err, good }) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = `test-row${state.selectedTestId === row.id ? " selected" : ""}`;
      btn.dataset.id = String(row.id);
      btn.innerHTML = `
        <div>
          <div class="test-row-main">Study ${row.raw[0].toFixed(1)} h · Sleep ${row.raw[1].toFixed(1)} h</div>
          <div class="test-row-sub">Actual ${row.targetRaw.toFixed(1)} · Pred ${pred.toFixed(1)}</div>
        </div>
        <span class="test-row-status ${good ? "status-good" : "status-bad"}">&Delta; ${err.toFixed(1)}</span>
      `;
      btn.addEventListener("click", () => {
        state.rawInput = [...row.raw];
        state.selectedTestId = row.id;
        state.activeTrueLabel = null;
        onInputChanged();
      });
      frag.appendChild(btn);
    });
    dom.testList.appendChild(frag);
  }

  // --- Bounded Training Loop ---
  function stepOneBatch() {
    if (state.epoch >= state.maxEpochs) {
      state.isDone = true;
      stopTraining();
      refreshTransportUi();
      return;
    }
    if (state.batchIdx >= state.epochOrder.length) {
      state.batchIdx = 0;
      state.epochOrder = window.NNEngine.shuffleIndices(state.dataset.train.length, state.rng);
    }
    const end = Math.min(state.epochOrder.length, state.batchIdx + state.batchSize);
    const batch = [];
    for (let i = state.batchIdx; i < end; i++) batch.push(state.dataset.train[state.epochOrder[i]]);
    state.batchIdx = end;

    window.NNEngine.trainBatch(state.net, batch, {
      lr: state.lr,
      optimizer: state.optimizer,
      weightDecay: state.weightDecay,
    });

    const sample = batch[batch.length - 1];
    if (state.dataset.kind === "image28") {
      state.mnistInput.set(sample.x);
      state.activeTrueLabel = sample.y;
      dom.mnistTrueLabel.hidden = false;
      dom.mnistTrueLabel.textContent = `Label ${sample.y}`;
    } else {
      state.rawInput = [...sample.raw];
      dom.trainSampleValue.textContent = `Actual ${sample.targetRaw.toFixed(1)} marks`;
    }

    if (state.batchIdx >= state.epochOrder.length) {
      state.epoch += 1;
      state.batchIdx = 0;
      state.epochOrder = window.NNEngine.shuffleIndices(state.dataset.train.length, state.rng);
      recordHistoryPoint();
      if (state.epoch >= state.maxEpochs) {
        state.isDone = true;
        stopTraining();
      }
    }
  }

  function stepOneEpoch() {
    if (state.epoch >= state.maxEpochs) return;
    const targetEpoch = state.epoch + 1;
    while (state.epoch < targetEpoch && state.epoch < state.maxEpochs) {
      stepOneBatch();
    }
    refreshAfterTrainStep();
  }

  function refreshAfterTrainStep() {
    syncSlidersFromState();
    updateForwardPass();
    renderNetworkGraph();
    paintAllCanvases();
    refreshTransportUi();
    renderTrainSidebar();
  }

  function trainTick(timestamp) {
    if (!state.isPlaying) return;
    if (state.speed === "slow") {
      if (timestamp - state.lastSlowTick >= 180) {
        state.lastSlowTick = timestamp;
        stepOneBatch();
        refreshAfterTrainStep();
      }
    } else if (state.speed === "medium") {
      const batches = state.dataset.kind === "image28" ? 3 : 5;
      for (let i = 0; i < batches && state.isPlaying; i++) stepOneBatch();
      refreshAfterTrainStep();
    } else {
      stepOneEpoch();
    }
    if (state.isPlaying) {
      state.rafId = requestAnimationFrame(trainTick);
    }
  }

  function startTraining() {
    if (state.isDone) {
      state.maxEpochs += 10;
      state.isDone = false;
      ensureEpochOption(state.maxEpochs);
      dom.epochsSelect.value = String(state.maxEpochs);
    }
    if (state.isPlaying) return;
    state.isPlaying = true;
    state.lastSlowTick = 0;
    refreshTransportUi();
    state.rafId = requestAnimationFrame(trainTick);
  }

  function ensureEpochOption(val) {
    if (![...dom.epochsSelect.options].some((o) => Number(o.value) === val)) {
      const opt = document.createElement("option");
      opt.value = String(val);
      opt.textContent = String(val);
      dom.epochsSelect.appendChild(opt);
    }
  }

  function stopTraining() {
    state.isPlaying = false;
    if (state.rafId !== null) {
      cancelAnimationFrame(state.rafId);
      state.rafId = null;
    }
    refreshTransportUi();
  }

  function refreshTransportUi() {
    if (state.isPlaying) {
      dom.btnPlay.textContent = "Pause";
      dom.trainStatusBadge.textContent = "Running";
    } else if (state.isDone) {
      dom.btnPlay.textContent = "Run +10";
      dom.trainStatusBadge.textContent = "Done";
    } else {
      dom.btnPlay.textContent = "Play";
      dom.trainStatusBadge.textContent = "Paused";
    }
    dom.btnStepBatch.disabled = state.isDone;
    dom.btnStepEpoch.disabled = state.isDone;
  }

  function renderTrainSidebar() {
    if (!state.dataset || !state.net) return;
    const totalB = totalBatchesPerEpoch();
    const curB = Math.floor(state.batchIdx / state.batchSize);
    const pct = Math.min(100, Math.round(((state.epoch + curB / totalB) / state.maxEpochs) * 100));
    dom.trainEpochText.textContent = `Epoch ${state.epoch} / ${state.maxEpochs}`;
    dom.trainPctText.textContent = `${pct}%`;
    dom.trainProgressFill.style.width = `${pct}%`;
    dom.trainBatchText.textContent = `Batch ${curB} / ${totalB}`;

    const latest = state.history[state.history.length - 1];
    dom.trainMetricVal.textContent = formatMetric(latest.trainMetric);
    dom.trainTestMetricVal.textContent = formatMetric(latest.testMetric);
    dom.lossChartReadout.textContent = `${latest.trainLoss.toFixed(3)} / ${latest.testLoss.toFixed(3)}`;
    dom.metricChartReadout.textContent = `${latest.trainMetric.toFixed(1)} / ${latest.testMetric.toFixed(1)}`;
    renderCharts();
  }

  function renderCharts() {
    if (!state.history || state.history.length === 0) return;
    drawLineChart(dom.lossChart, "trainLoss", "testLoss");
    drawLineChart(dom.metricChart, "trainMetric", "testMetric");
  }

  function drawLineChart(svg, trainKey, testKey) {
    svg.innerHTML = "";
    const W = 260, H = 125, padL = 34, padR = 10, padT = 10, padB = 22;
    const hist = state.history;
    let yMax = 0.01;
    for (const p of hist) yMax = Math.max(yMax, p[trainKey], p[testKey]);
    if (trainKey === "trainMetric" && state.dataset.task === "classification") yMax = 100;
    else yMax *= 1.12;

    const xMax = Math.max(state.maxEpochs, hist[hist.length - 1].epoch);
    const toX = (ep) => padL + (ep / xMax) * (W - padL - padR);
    const toY = (v) => H - padB - (v / (yMax || 1)) * (H - padT - padB);

    // Subtle horizontal gridlines
    for (let g = 0; g <= 2; g++) {
      const val = (yMax * g) / 2;
      const y = toY(val);
      svg.appendChild(createSvgEl("line", {
        x1: padL, y1: y, x2: W - padR, y2: y,
        stroke: cssColor("--border"), "stroke-width": 0.8, "stroke-dasharray": g === 0 ? "" : "2 3",
      }));
      const lbl = createSvgEl("text", { x: padL - 5, y: y + 3, "text-anchor": "end", fill: cssColor("--muted"), "font-size": 9.5 });
      lbl.textContent = val >= 10 ? val.toFixed(0) : val >= 1 ? val.toFixed(1) : val.toFixed(2);
      svg.appendChild(lbl);
    }

    const xLbl = createSvgEl("text", { x: W - padR, y: H - 5, "text-anchor": "end", fill: cssColor("--muted"), "font-size": 9.5 });
    xLbl.textContent = `Epoch ${xMax}`;
    svg.appendChild(xLbl);

    if (hist.length > 1) {
      svg.appendChild(createSvgEl("polyline", {
        fill: "none", stroke: cssColor("--train-line"), "stroke-width": 2.2,
        points: hist.map((p) => `${toX(p.epoch).toFixed(1)},${toY(p[trainKey]).toFixed(1)}`).join(" "),
      }));
      svg.appendChild(createSvgEl("polyline", {
        fill: "none", stroke: cssColor("--test-line"), "stroke-width": 2.2, "stroke-dasharray": "4 2.5",
        points: hist.map((p) => `${toX(p.epoch).toFixed(1)},${toY(p[testKey]).toFixed(1)}`).join(" "),
      }));
      const last = hist[hist.length - 1];
      svg.appendChild(createSvgEl("circle", { cx: toX(last.epoch), cy: toY(last[trainKey]), r: 3.5, fill: cssColor("--train-line") }));
      svg.appendChild(createSvgEl("circle", { cx: toX(last.epoch), cy: toY(last[testKey]), r: 3.5, fill: cssColor("--test-line") }));
    }
  }

  // --- Modes ---
  function setMode(mode) {
    if (mode !== "train") stopTraining();
    state.mode = mode;
    dom.modeTrainBtn.classList.toggle("active", mode === "train");
    dom.modeTestBtn.classList.toggle("active", mode === "test");
    dom.modeTrainBtn.setAttribute("aria-selected", String(mode === "train"));
    dom.modeTestBtn.setAttribute("aria-selected", String(mode === "test"));
    dom.sidebarTrain.hidden = mode !== "train";
    dom.sidebarTest.hidden = mode !== "test";
    syncConfigUi();
    if (mode === "test") {
      renderTestSidebar();
    } else {
      if (state.dataset.kind === "tabular2d" && state.epoch === 0 && state.batchIdx === 0) {
        dom.trainSampleValue.textContent = "Press Play or >|";
      }
      renderTrainSidebar();
    }
    paintAllCanvases();
  }

  // --- Wire Events ---
  function wireEvents() {
    dom.modeTrainBtn.addEventListener("click", () => setMode("train"));
    dom.modeTestBtn.addEventListener("click", () => setMode("test"));

    dom.datasetSelect.addEventListener("change", () => {
      loadDataset(dom.datasetSelect.value, { warmStart: true });
    });
    dom.activationSelect.addEventListener("change", () => {
      state.activation = dom.activationSelect.value;
      rebuildNetwork({ warmStart: false });
    });
    dom.layersDec.addEventListener("click", () => {
      if (state.hiddenSizes.length > 0) {
        state.hiddenSizes.pop();
        rebuildNetwork({ warmStart: false });
      }
    });
    dom.layersInc.addEventListener("click", () => {
      if (state.hiddenSizes.length < 2) {
        const defaultWidth = state.dataset.kind === "image28" ? 8 : 4;
        state.hiddenSizes.push(defaultWidth);
        rebuildNetwork({ warmStart: false });
      }
    });
    dom.btnReset.addEventListener("click", () => rebuildNetwork({ warmStart: false }));
    dom.btnPretrained.addEventListener("click", () => rebuildNetwork({ warmStart: true }));

    dom.viewWeightsBtn.addEventListener("click", () => {
      state.edgeView = "weights";
      dom.viewWeightsBtn.classList.add("active");
      dom.viewSignalsBtn.classList.remove("active");
      renderNetworkGraph();
    });
    dom.viewSignalsBtn.addEventListener("click", () => {
      state.edgeView = "signals";
      dom.viewSignalsBtn.classList.add("active");
      dom.viewWeightsBtn.classList.remove("active");
      renderNetworkGraph();
    });
    dom.toggleWeights.addEventListener("change", () => {
      state.showNumbers = dom.toggleWeights.checked;
      renderNetworkGraph();
    });
    dom.toggleBiases.addEventListener("change", () => {
      state.showBiases = dom.toggleBiases.checked;
      renderNetworkGraph();
    });

    dom.btnPlay.addEventListener("click", () => {
      if (state.isPlaying) {
        stopTraining();
        renderTestSidebar();
      } else {
        startTraining();
      }
    });
    dom.btnStepBatch.addEventListener("click", () => {
      stopTraining();
      stepOneBatch();
      refreshAfterTrainStep();
    });
    dom.btnStepEpoch.addEventListener("click", () => {
      stopTraining();
      stepOneEpoch();
    });
    dom.epochsSelect.addEventListener("change", () => {
      state.maxEpochs = Number(dom.epochsSelect.value);
      state.isDone = state.epoch >= state.maxEpochs;
      refreshTransportUi();
      renderTrainSidebar();
    });
    dom.speedSelect.addEventListener("change", () => { state.speed = dom.speedSelect.value; });
    dom.lrSelect.addEventListener("change", () => { state.lr = Number(dom.lrSelect.value); });
    dom.batchSelect.addEventListener("change", () => {
      state.batchSize = Number(dom.batchSelect.value);
      renderTrainSidebar();
    });

    // Study + Sleep surface interactions
    dom.surfaceCanvas.addEventListener("pointerdown", (e) => {
      state.draggingSurface = true;
      dom.surfaceCanvas.setPointerCapture(e.pointerId);
      handleSurfacePointer(e);
    });
    dom.surfaceCanvas.addEventListener("pointermove", (e) => {
      if (state.draggingSurface) handleSurfacePointer(e);
    });
    dom.surfaceCanvas.addEventListener("pointerup", () => { state.draggingSurface = false; });

    // MNIST drawing pad interactions
    dom.btnClearPad.addEventListener("click", clearDrawPad);
    const canvasPoint = (e) => {
      const r = dom.drawCanvas.getBoundingClientRect();
      return {
        x: ((e.clientX - r.left) / r.width) * 224,
        y: ((e.clientY - r.top) / r.height) * 224,
      };
    };
    dom.drawCanvas.addEventListener("pointerdown", (e) => {
      if (state.mode === "train") return;
      state.drawingPad = true;
      dom.drawCanvas.setPointerCapture(e.pointerId);
      const pt = canvasPoint(e);
      state.lastDrawPt = pt;
      drawBrushStroke(pt, pt);
    });
    dom.drawCanvas.addEventListener("pointermove", (e) => {
      if (!state.drawingPad || state.mode === "train") return;
      const pt = canvasPoint(e);
      drawBrushStroke(state.lastDrawPt, pt);
      state.lastDrawPt = pt;
    });
    dom.drawCanvas.addEventListener("pointerup", () => {
      state.drawingPad = false;
      state.lastDrawPt = null;
    });

    let resizeTimer = null;
    window.addEventListener("resize", () => {
      clearTimeout(resizeTimer);
      resizeTimer = setTimeout(() => renderNetworkGraph(), 120);
    });
  }

  initThemeToggle();
  wireEvents();
  loadDataset("study-marks", { warmStart: true });
})();
