# 04 - Small Neural Network

A PyTorch neural network that learns the **spiral dataset**: three arms wound around each other, so no straight line can separate them. It covers the whole workflow: generate data, split it, train, validate, test, save the model, and use it to predict.

**Practices:** tensors, datasets and dataloaders, autograd, optimizers (phase 09), the training loop and evaluation (phase 10), saving models, tests.

## Setup
```bash
python -m pip install torch --index-url https://download.pytorch.org/whl/cpu   # CPU build; GPU: see pytorch.org
python -m pip install -r requirements.txt                                     # numpy, matplotlib (optional), pytest
```

## Run
From this folder:
```bash
python -m small_nn train                          # train, report test accuracy, save output/spiral_model.pt
python -m small_nn train --hidden 64 64 --plot output/run.png
python -m small_nn train --hidden                 # no hidden layers: a linear model (watch it fail)
python -m small_nn compare                        # linear model vs neural network, same data
python -m small_nn predict --point 0.0 0.0 --point 0.5 0.5
```
The first run prints the data split, the loss every 25 epochs, test loss and accuracy, a confusion matrix, and where the model was saved. `compare` is the key experiment: the linear model scores roughly like guessing, while the network with hidden layers separates the spirals. That is the reason neural networks need hidden layers and activations.

## Test
```bash
python -m pytest
```
Tests check, among other things, that an untrained network is near chance, that the trained network is far above chance, that a linear model **cannot** learn the spirals, that early stopping works, that the best weights are restored, and that a saved model gives identical predictions after loading. They train real (small) networks, so the suite takes a few seconds.

## Layout
```
small_nn/
├── data.py        make_spirals, split_data (train/val/test), make_loaders
├── model.py       MLP: [Linear -> ReLU] x N -> Linear
├── train.py       train() with early stopping and best-weights tracking, evaluate(), confusion_matrix()
├── checkpoint.py  save/load the weights together with the settings needed to rebuild the model
├── plots.py       optional: training curves and the decision regions the model learned
└── cli.py         train / compare / predict commands
```

## The training step (train.py)
```
logits = model(x)            # input -> weights -> activation -> output
loss   = loss_function(...)  # how wrong
optimizer.zero_grad()
loss.backward()              # gradient
optimizer.step()             # updated weights
```

## Notes
- The model outputs raw scores (logits); `CrossEntropyLoss` applies softmax internally. For probabilities at prediction time the CLI applies `softmax` itself.
- Data is split into train (learn), validation (choose when to stop), and test (final grade, used once).
- Saved models load with `torch.load(..., weights_only=True)`, which refuses to run arbitrary code from a file.
- Everything is seeded (`--seed`), so a run repeats exactly on the same machine and PyTorch version.

## Extend it
- Change `--noise`, `--classes`, and `--hidden` and watch accuracy and the decision regions change.
- Add dropout or weight decay and see what happens to the gap between train and validation loss.
- Replace the spirals with a real dataset using your phase 02 data explorer, then build a `Dataset` from it.
