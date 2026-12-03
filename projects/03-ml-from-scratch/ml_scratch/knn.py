"""k-nearest neighbours: classify a point by a vote among the k closest training points."""

import numpy as np


class KNNClassifier:
    """No training at all: it just remembers the data. All the work happens at prediction time."""

    def __init__(self, k=5):
        if k < 1:
            raise ValueError("k must be at least 1")
        self.k = k

    def fit(self, X, y):
        if self.k > len(X):
            raise ValueError("k cannot be larger than the number of training samples")
        self.X_train = np.asarray(X, dtype=float)
        self.y_train = np.asarray(y).astype(int)
        return self

    def predict(self, X):
        X = np.asarray(X, dtype=float)
        # Squared distance from every test point to every training point, by broadcasting:
        # (n_test, 1, f) - (1, n_train, f) -> (n_test, n_train, f) -> sum over f
        distances = ((X[:, None, :] - self.X_train[None, :, :]) ** 2).sum(axis=2)
        nearest = np.argsort(distances, axis=1)[:, : self.k]  # indices of the k closest
        votes = self.y_train[nearest]  # their labels, shape (n_test, k)
        return np.array([np.bincount(row).argmax() for row in votes])  # most common label
