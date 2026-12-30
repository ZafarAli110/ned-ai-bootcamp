# Transformer Explorer

Open [index.html](index.html) directly in a modern browser. Everything runs locally. To serve the same files from the repository root, run `python -m http.server 8000 --directory playground/transformer-explorer` and open [localhost](http://localhost:8000).

## Try a prediction before opening the model

Ali ordered pizza. Sara ordered rice. Which food should come after the last name in `Ali pizza Sara rice Ali`? What changes if the last word is Sara?

A token here is one word. A real tokenizer may split a word into smaller pieces. The café has only seven words and each example has one correct next food.

1. In **Guided**, click **Start**, then **Play**. Use the left and right arrow keys to step. The full model view follows the active operation. Select a tile to inspect its table. Play replays an already calculated pass so the speed never changes the numbers.
2. Find **Query**, **Key** and **Value**. A query asks what to look for. A key supplies numbers to compare against it. A value supplies the information to mix. The first guided head compares the last Ali with pizza using `1 × 2 + 1 × 1 = 3`. Each head uses a separate slice of the columns.
3. Select **Attention**. The raw score of 3 becomes about 42.6% after scaling and sharing across the five visible words. Click the first Ali. Crosses mark hidden future positions. The attention share differs from the probability of predicting pizza.
4. In **Trace**, each numbered button leads to an input operation. Select **Backpropagate** to see the gradient, the change in loss per small increase in that number. Follow the outgoing uses to see their contributions. A repeated word can send several contributions to the same weight. Table and formula displays round numbers. Calculations use full JavaScript precision.
5. Open **Train**. Choose one weight, calculate its update and click **Update**. With SGD, subtract the learning rate times its gradient. Adam also tracks running averages of gradients and their squares. The green result compares loss on the same ticket. One step may increase loss.
6. Try **Inspect batch** with four tickets. Switch tickets to inspect each contribution. The optimizer uses their mean gradient. **Forward** returns to a single ticket. Automatic training samples reproducible batches. Its chart uses the same eight training and eight validation tickets at every measurement.
7. Select **Live model** from Guided, or **Load trained** from Train. Swap the customer. Compare head maps, mute one head and repeat. **Fresh weights** keeps the architecture but discards learning. Save a checkpoint in Settings before switching models. Checkpoint storage on local files depends on browser settings.
8. Try **Lab** for the editable four-word pronoun example, architecture comparison and transfer challenges. Use **Generate** to compare cached and recomputed decoding or inspect two recorded Pythia predictions. Only the first missing food is a trained task.

## What the model does

- **Encoder** reads all five tokens together and classifies the last row. **Decoder** hides later positions and predicts from the last row. **Both** encodes the four order tokens and uses the requested name as one decoder query. Cross-attention retrieves information from the four encoder rows.
- A ticket has two different names and two different foods. Both questions about the same orders stay in the same split. The 144 synthetic tickets comprise 104 training, 16 validation and 24 reserved test tickets. Editing accepts only training examples.
- Guided starts with small chosen embeddings and identity projections for queries, keys and values. It uses the same training engine as Live. The trained checkpoint has two decoder blocks, two heads, width 16, 4,512 parameters, learned positions, normalization before each operation, no biases and no learned normalization scale or offset.
- We chose a checkpoint at 400 Adam updates, batch size 8, learning rate 0.003 and seed 42 using validation loss. It got 104 of 104 training, 13 of 16 validation and 19 of 24 reserved tickets right. A simple baseline always returning the first food gets 12 of 24 reserved tickets right. A direct lookup rule solves all 24. Use that rule for real structured orders. These measurements describe only the bundled weights. The optimizer history starts empty when loading them.
- The chart samples eight tickets per split for speed. The checkpoint figures above use the full splits. The model is intentionally small enough to inspect. A step that would create a non-finite weight or exceed magnitude 1,000 stops before changing weights.

## Reproduce and check

Run from this folder with Node.js and the Week 4 Python environment. The browser needs neither runtime installed.

```sh
node --test engine.test.cjs
python verify.py
```

[verify.py](verify.py) checks the browser engine against a separate PyTorch implementation. [reference.cjs](reference.cjs) exports two successive steps for all three architectures with SGD and Adam. [train.cjs](train.cjs) regenerates the local checkpoint when run with Node. [capture.py](capture.py) records the two fixed top-five examples from the [Week 4 local model](../../week4/day2/01_transformers_and_inference/README.md). Neither model file needs a network request at runtime.

For an optional interface check, run `node browser.cjs` with Playwright and its Chromium browser installed. Pass a local HTTP URL as an argument to check the mobile view over HTTP. The desktop check always opens the file directly.
