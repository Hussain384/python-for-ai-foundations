"""Evaluation metrics, written by hand so you can see exactly what they compute."""

import numpy as np


# --- regression --------------------------------------------------------------
def mse(y_true, y_pred):
    """Mean squared error."""
    return float(np.mean((y_true - y_pred) ** 2))


def mae(y_true, y_pred):
    """Mean absolute error: the average miss, in the units of y."""
    return float(np.mean(np.abs(y_true - y_pred)))


def r2_score(y_true, y_pred):
    """1.0 = perfect, 0.0 = no better than always predicting the mean, negative = worse."""
    residual = np.sum((y_true - y_pred) ** 2)
    total = np.sum((y_true - np.mean(y_true)) ** 2)
    return float(1 - residual / total) if total else 0.0


# --- classification (labels are 0 or 1) --------------------------------------
def accuracy(y_true, y_pred):
    return float(np.mean(y_true == y_pred))


def confusion_matrix(y_true, y_pred):
    """[[TN, FP], [FN, TP]]: rows are the true class, columns the predicted class."""
    y_true, y_pred = np.asarray(y_true), np.asarray(y_pred)
    tn = int(np.sum((y_true == 0) & (y_pred == 0)))
    fp = int(np.sum((y_true == 0) & (y_pred == 1)))
    fn = int(np.sum((y_true == 1) & (y_pred == 0)))
    tp = int(np.sum((y_true == 1) & (y_pred == 1)))
    return np.array([[tn, fp], [fn, tp]])


def precision_recall_f1(y_true, y_pred):
    (_, fp), (fn, tp) = confusion_matrix(y_true, y_pred)
    precision = tp / (tp + fp) if tp + fp else 0.0  # of the ones I flagged, how many were right?
    recall = tp / (tp + fn) if tp + fn else 0.0  # of the real ones, how many did I find?
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return float(precision), float(recall), float(f1)
