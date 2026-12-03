"""Synthetic datasets, a train/test split, and feature scaling. NumPy only."""

import numpy as np


def make_regression_data(n=200, noise=0.5, seed=0):
    """y = 3*x1 - 2*x2 + 1.5*x3 + 4 + noise. Returns X, y, true_weights, true_bias."""
    rng = np.random.default_rng(seed)
    true_weights = np.array([3.0, -2.0, 1.5])
    true_bias = 4.0
    X = rng.normal(size=(n, 3))
    y = X @ true_weights + true_bias + rng.normal(scale=noise, size=n)
    return X, y, true_weights, true_bias


def make_classification_data(n=300, separation=2.0, seed=0):
    """Two overlapping blobs in 2D. Class 0 is centred at -separation/2, class 1 at +separation/2."""
    rng = np.random.default_rng(seed)
    half = n // 2
    class0 = rng.normal(loc=-separation / 2, scale=1.0, size=(half, 2))
    class1 = rng.normal(loc=+separation / 2, scale=1.0, size=(n - half, 2))
    X = np.vstack([class0, class1])
    y = np.concatenate([np.zeros(half), np.ones(n - half)])
    order = rng.permutation(n)
    return X[order], y[order]


def train_test_split(X, y, test_size=0.2, seed=0):
    """Shuffle, then hold out `test_size` of the rows for testing."""
    if not 0 < test_size < 1:
        raise ValueError("test_size must be between 0 and 1")
    order = np.random.default_rng(seed).permutation(len(X))
    n_test = max(1, int(len(X) * test_size))
    test, train = order[:n_test], order[n_test:]
    return X[train], X[test], y[train], y[test]


class StandardScaler:
    """Rescale each feature to mean 0 and standard deviation 1.

    Fit on the TRAINING data only, then apply the same numbers to the test data.
    Fitting on all the data lets test information leak into training.
    """

    def fit(self, X):
        self.mean_ = X.mean(axis=0)
        std = X.std(axis=0)
        self.std_ = np.where(std == 0, 1.0, std)  # constant column: avoid dividing by zero
        return self

    def transform(self, X):
        return (X - self.mean_) / self.std_

    def fit_transform(self, X):
        return self.fit(X).transform(X)
