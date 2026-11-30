# 10. Neural Networks

Needs `torch` (phase 09). No other installs.

## The learning pipeline (memorize this)
```
input -> weights -> activation -> output -> loss -> gradient -> optimizer -> updated weights
```
| Step | What happens | In code |
|---|---|---|
| input | numbers describing one sample, shape `(batch, features)` | `x` |
| weights | numbers the model learns | `nn.Linear(...)` |
| activation | a bend that makes layers more than a straight line | `nn.ReLU()` |
| output | the prediction (a number, or a logit) | `model(x)` |
| loss | one number: how wrong the output is | `loss_function(output, y)` |
| gradient | which way to nudge each weight to reduce the loss | `loss.backward()` |
| optimizer | applies the nudge | `optimizer.step()` |
| updated weights | slightly better model; repeat | next batch |

The five lines inside every training loop:
```python
output = model(x)
loss = loss_function(output, y)
optimizer.zero_grad()
loss.backward()
optimizer.step()
```

## Linear regression
- Predict a number: `output = input * weight + bias`, which is `nn.Linear(in_features, out_features)`.
- Loss: `MSELoss` (mean squared error).
- Scale inputs (and large targets) to small numbers, or training is slow or unstable.
- `weight` shape is `(out_features, in_features)`: one weight per input feature.
- R squared: 1.0 is perfect, 0.0 is no better than predicting the average.
- Limit: only straight lines (or flat planes).

## Binary classification
- Same linear layer, one output: the raw number is a **logit** (any value from -infinity to infinity).
- `sigmoid(logit)` is a probability between 0 and 1; above 0.5 means class 1.
- Loss: `BCEWithLogitsLoss` takes logits (it applies sigmoid inside, more stable); labels are 0.0 or 1.0.
- A linear classifier has a straight-line **decision boundary**: `w1*x1 + w2*x2 + b = 0`.
- Many classes: one logit per class, `CrossEntropyLoss`, predict with `argmax`.

## Small neural network
- A straight line can't solve XOR; a hidden layer **with an activation** can.
- Without activations, stacked linear layers collapse into one linear layer.
- Activations: `ReLU` (hidden-layer default), `sigmoid` (0 to 1), `tanh` (-1 to 1), `softmax` (probabilities that sum to 1).
- `nn.Sequential(nn.Linear(2, 8), nn.ReLU(), nn.Linear(8, 1))`: 2 inputs, 8 hidden units, 1 output.
- Parameter count: weights `(8, 2)` + bias `(8)` + weights `(1, 8)` + bias `(1)` = 33.
- The forward pass is just `relu(x @ W1.T + b1) @ W2.T + b2`.
- Custom networks subclass `nn.Module`: layers in `__init__`, data flow in `forward`; call `net(x)`, not `net.forward(x)`.
- Deep learning = many layers. A Transformer is built from the same pieces (linear layers, activations, attention).

## Training loop
- Split data: **train** (learn), **validation** (watch and tune), **test** (final grade, used once).
- `model.train()` while training, `model.eval()` plus `torch.no_grad()` when measuring.
- Per epoch: train over the loader, then evaluate on validation; record the history.
- Keep the weights with the best validation loss (`state_dict()`), then grade on the test set.
- Save weights with `torch.save(model.state_dict(), path)`; to load, rebuild the same architecture, then `load_state_dict`.
- Reading the history: train and val falling = learning; train falling but val rising = overfitting; both flat and high = underfitting, or a bad learning rate.

## Evaluation
- Accuracy = correct / total. It misleads on imbalanced data (always saying "no" gets 95% when 5% are positive).
- Confusion matrix: TP (said yes, was yes), TN, FP (said yes, was no), FN (said no, was yes).
- Precision = TP / (TP + FP): of what I flagged, how much was right. Recall = TP / (TP + FN): of what was real, how much I found. F1 balances both.
- Spam filter cares about precision; disease screening cares about recall.
- Threshold: lowering it raises recall and lowers precision.
- Regression metrics: MAE (average miss), MSE, RMSE (same units as the target).

## Practice checklist
- [ ] fit a line with `nn.Linear` and read the learned weight and bias
- [ ] explain what a logit is and why sigmoid is applied
- [ ] train a binary classifier and measure validation accuracy
- [ ] show a linear model failing on XOR and a hidden layer fixing it
- [ ] calculate the number of parameters in a small network by hand
- [ ] write an `nn.Module` with `__init__` and `forward`
- [ ] write the five-line training step from memory
- [ ] write `train_one_epoch` and `evaluate` functions
- [ ] spot overfitting in a history of train and validation losses
- [ ] compute precision, recall, and F1 from a confusion matrix
- [ ] save a trained model and load it back
