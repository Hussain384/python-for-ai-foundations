"""Evaluation: how do you know if a model is any good?

No training here: we judge predictions against true labels.
"""

import torch

# --- accuracy: the fraction of correct predictions ---------------------------
true = torch.tensor([1, 0, 1, 1, 0, 0, 1, 0, 1, 0])
predicted = torch.tensor([1, 0, 1, 0, 0, 1, 1, 0, 1, 0])
print("accuracy:", (true == predicted).float().mean().item())  # 8 of 10

# --- the confusion matrix: four kinds of outcome -----------------------------
tp = ((predicted == 1) & (true == 1)).sum().item()  # true positive: said yes, was yes
tn = ((predicted == 0) & (true == 0)).sum().item()  # true negative: said no, was no
fp = ((predicted == 1) & (true == 0)).sum().item()  # false positive: said yes, was no
fn = ((predicted == 0) & (true == 1)).sum().item()  # false negative: said no, was yes
print(f"TP={tp} TN={tn} FP={fp} FN={fn}")

# --- precision, recall, F1 ---------------------------------------------------
precision = tp / (tp + fp)  # of everything I flagged, how much was right?
recall = tp / (tp + fn)  # of everything that was real, how much did I find?
f1 = 2 * precision * recall / (precision + recall)  # one number balancing both
print(f"precision={precision:.2f} recall={recall:.2f} f1={f1:.2f}")
# Spam filter: false positives (good mail lost) hurt -> care about precision.
# Disease screening: false negatives (missed cases) hurt -> care about recall.

# --- the accuracy trap: imbalanced classes -----------------------------------
true = torch.cat([torch.ones(5), torch.zeros(95)])  # only 5% are positive
lazy = torch.zeros(100)  # a "model" that always says no
print("lazy accuracy:", (lazy == true).float().mean().item())  # 0.95!
print("lazy recall:", ((lazy == 1) & (true == 1)).sum().item() / true.sum().item())  # 0.0
# 95% accurate and completely useless. Always look beyond accuracy.

# --- the threshold: turning probabilities into decisions ---------------------
probabilities = torch.tensor([0.95, 0.80, 0.60, 0.40, 0.30, 0.10])
labels = torch.tensor([1, 1, 0, 1, 0, 0])
for threshold in [0.3, 0.5, 0.7]:
    decisions = (probabilities > threshold).long()
    tp = ((decisions == 1) & (labels == 1)).sum().item()
    fp = ((decisions == 1) & (labels == 0)).sum().item()
    fn = ((decisions == 0) & (labels == 1)).sum().item()
    print(f"threshold {threshold}: precision={tp / max(tp + fp, 1):.2f} recall={tp / max(tp + fn, 1):.2f}")
# Lower threshold: finds more (higher recall) but more false alarms (lower precision).

# --- regression metrics ------------------------------------------------------
actual = torch.tensor([3.0, 5.0, 7.0, 9.0])
predicted = torch.tensor([2.5, 5.5, 8.0, 8.0])
error = predicted - actual
print("MAE (average miss):", error.abs().mean().item())
print("MSE:", (error**2).mean().item())
print("RMSE (same units as target):", (error**2).mean().sqrt().item())

# --- the three data splits ---------------------------------------------------
#   train      -> the model learns from it
#   validation -> you watch it while training and tune choices (learning rate, size)
#   test       -> touched ONCE at the end: the honest grade
# If train accuracy is 99% and validation 70%, the model memorized (overfit).
