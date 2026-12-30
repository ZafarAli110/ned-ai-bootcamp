# NN Explorer: Neural Network Playground

Calm, dark-first interactive playground for watching how weights, biases, signals, and hidden layers learn from data. Open [index.html](index.html) directly in a browser (`file://`), or serve locally:

```bash
python3 -m http.server 8000 --directory playground/nn-explorer
```

## Datasets included (800 train / 200 test each)

1. **Study + Sleep -> Marks (default, regression):** Starts with `1` hidden layer of `4` neurons (`2 -> 4 -> 1`, only 12 edges). Uses a distinct Slate -> Amber -> Emerald scale for Marks so high marks never collide with blue/red weights. Illustrative synthetic data created with a fixed seed (`datasets.js`).
2. **Digits - MNIST (800/200, classification):** Stratified 80 train / 20 test examples per digit (0 to 9), packed into [mnist_800.js](mnist_800.js) (~122 KB offline) via [export_mnist_subset.py](export_mnist_subset.py). Includes a drawable 28x28 pad, a clickable 5-column test image grid, and live 28x28 red/blue pixel-weight heatmaps beside every hidden-layer-1 neuron.

## Classroom walkthrough

1. **Study + Sleep (`2 -> 4 -> 1`):** Drag the crosshair on the 2D surface or flip **`Weights | Signals`** to see live positive (blue) and negative (red) signals flow to predicted marks. Hover a hidden neuron for a plain-English description, or click it to inspect every multiply, sum, bias, and Sigmoid/ReLU curve.
2. **Bounded Training:** Switch to **Train**, click **Reset**, keep **Max epochs** at `30`, and press **Play** (on `Medium` speed). Watch the progress bar run smoothly to `30 / 30` and auto-stop. Try lowering **Layers** to `0` first to watch a straight-line model stall around ~15 marks MAE.
3. **Digits - MNIST:** Switch the dataset dropdown to **Digits - MNIST (800/200)**, draw a digit or click any thumbnail, and click a Hidden 1 neuron to open the 3-grid math inspector (`Pixels x Weights = Pixel x Weight` + activation curve). Switch to **Train**, click **Reset**, and press **Play** to watch random-noise 28x28 weight tiles organize into stroke patterns over 20 bounded epochs.

## Verify

```bash
node --test playground/nn-explorer/engine.test.js
```

To regenerate [mnist_800.js](mnist_800.js) from `week4/day1/01_neural_networks/data/mnist_classroom_subset.zip`:

```bash
week4/.venv/bin/python playground/nn-explorer/export_mnist_subset.py
```
