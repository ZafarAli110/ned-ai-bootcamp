# Assignment 4 Project Brief: Deep Learning Prediction Studio

## Project goal

Build a small, reproducible deep-learning solution and expose its predictions through a Streamlit interface.

Choose one route:

- **Small neural network:** train a PyTorch MLP for a small classification or regression dataset.
- **Transfer learning:** adapt a pretrained vision backbone to a small image-classification dataset.

The goal is to demonstrate the complete workflow, from data and baseline through training, evaluation, saved checkpoint and inference, not to build the largest model or the most elaborate interface.

## Required workflow

1. **Define the task:** state what the model predicts, what one input example looks like, and what each output label means.
2. **Dataset and transforms:** record the source, licence/terms, labels, preprocessing and any augmentation. Avoid private personal data.
3. **Data split:** create training, validation and held-out test sets. Keep the test set out of model and hyperparameter selection.
4. **Baseline:** calculate a simple baseline metric on the validation split (for example, majority-class prediction for classification).
5. **Model and training:** build a small neural network or adapt a pretrained backbone. Record architecture, loss, optimizer, learning rate, batch size, epochs and device.
6. **Track generalization:** record training and validation metrics. Plot learning curves and explain whether the model is underfitting, overfitting or learning usefully.
7. **Checkpoint:** save the best validation checkpoint and its configuration. Explain why it was selected.
8. **Held-out evaluation:** after choices are fixed, evaluate the test set once. Report suitable metrics and inspect representative errors, including class-wise results for classification.
9. **Inference:** create a reusable function that loads the saved checkpoint, applies the same required preprocessing and returns predictions.
10. **Streamlit app:** let a user upload or select an input and display the prediction in a simple interface.
11. **Documentation:** write setup/run instructions, example predictions, evaluation results, limitations and compute requirements in the README. Also explain your architecture, metrics and known failure cases there.

## Suggested project structure

```text
project/
├── data/                 # downloaded or prepared data; do not commit private data
├── artifacts/            # checkpoints, curves and evaluation outputs; do not commit
├── train.py              # data split, baseline, training and checkpoint selection
├── inference.py          # load checkpoint, preprocess input and return prediction
├── app.py                # Streamlit input and prediction interface
└── README.md             # setup, results, examples and limitations
```

## Acceptance criteria

- [ ] Task, dataset, labels, source and licence/terms are documented.
- [ ] Train, validation and held-out test splits are documented.
- [ ] A baseline metric is reported on validation data.
- [ ] Training and validation metrics or learning curves are saved.
- [ ] The best checkpoint and training configuration are saved.
- [ ] Held-out test results and representative errors are reported.
- [ ] Classification projects include class-wise metrics or a confusion matrix.
- [ ] A reusable inference function loads the checkpoint and applies the required preprocessing.
- [ ] Streamlit accepts or selects an input and displays the prediction.
- [ ] README includes environment setup, run instructions, examples and limitations.
- [ ] README explains the architecture, metrics, compute requirements and known failure cases.

## Suggested rubric (100%)

| Criterion | Weight |
|---|---:|
| Data/split and baseline | 20% |
| Model/training correctness | 20% |
| Evaluation and error analysis | 20% |
| App integration/usability | 15% |
| Reproducibility/documentation | 10% |
| Written explanation in README (architecture, metrics, failure cases) | 15% |

## Optional stretch work

- Add a FastAPI inference endpoint.
- Compare augmentation or regularization settings.
- Fine-tune part of a pretrained backbone after training a frozen-backbone baseline.
- Add input validation, confidence display or a confusion-matrix view.

## Compute and responsible use

Keep the model and dataset small enough for the available hardware. CPU is supported; Colab GPU is optional. Reduce batch size, image size or epochs if memory or runtime is limited. Do not commit downloaded datasets or model checkpoints. Do not use private student images or personal records. This is a teaching demonstration, not a production decision system.
