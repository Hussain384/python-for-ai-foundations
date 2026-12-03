# 03 - ML From Scratch

Linear regression, logistic regression, and k-nearest neighbours, written with **NumPy only** (no scikit-learn, no PyTorch). The goal is to see exactly what "training a model" means before a library hides it.

**Practices:** NumPy (phase 06), gradient descent and the training loop (phases 09-10), evaluation metrics, tests.

## Setup
```bash
python -m pip install -r requirements.txt     # matplotlib is optional (--plot only)
```

## Run
From this folder:
```bash
python -m ml_scratch
python -m ml_scratch --seed 3
python -m ml_scratch --plot output/result.png     # loss curves + decision boundary
```
Typical output: linear regression reaches R2 around 0.97 (the baseline "always predict the average" scores 0), and logistic regression about 90% accuracy against a 47% baseline.

## Test
```bash
python -m pytest
```
The most important tests:
- **Gradient check:** the hand-derived gradients are compared with gradients measured numerically (nudge a weight, watch the loss). If your calculus were wrong, this fails.
- **Gradient descent vs exact:** gradient descent must land on the same weights as the closed-form least-squares solution.
- **Recovers the truth:** the model finds the weights that generated the data.
- **Metrics checked by hand**, including the "95% accurate but useless" imbalanced-data trap.

## Layout
```
ml_scratch/
├── data.py                 make data, train_test_split, StandardScaler
├── linear_regression.py    predict, loss, gradients, gradient-descent fit, closed form
├── logistic_regression.py  sigmoid, cross-entropy loss, gradients, fit
├── knn.py                  k-nearest neighbours (no training; pure broadcasting)
├── metrics.py              mse, mae, r2, accuracy, confusion matrix, precision/recall/f1
├── demo.py                 train everything and print a comparison
└── plots.py                optional matplotlib figure
```

## The training loop you will see everywhere
```
prediction = X @ weights + bias          # forward pass
loss       = mean((prediction - y) ** 2) # how wrong
gradient   = d loss / d weights          # which way is downhill
weights   -= learning_rate * gradient    # step
```
PyTorch (phase 09) automates the gradient line with autograd; everything else is identical.

## Notes
- Features are standardized with statistics from the **training** set only, then applied to the test set.
- Each model has a baseline to beat (the average, or the commonest class). A model that cannot beat that has learned nothing.
- Logistic regression's decision boundary is a straight line; kNN's is not. Try `separation=0.5` in `make_classification_data` to see both struggle on overlapping classes.

## Extend it
- Add L2 regularization to `LinearRegression` and watch the weights shrink.
- Add mini-batch gradient descent, then compare the loss curves.
- Add multi-class logistic regression (softmax) and move on to `04-small-neural-network`.
