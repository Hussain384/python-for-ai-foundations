"""Logistic regression from scratch: a linear model squeezed through a sigmoid."""

import numpy as np


def sigmoid(z):
    """Map any number to a probability between 0 and 1 (clipped to avoid overflow)."""
    return 1.0 / (1.0 + np.exp(-np.clip(z, -500, 500)))


class LogisticRegression:
    """Binary classifier trained by gradient descent on the cross-entropy loss."""

    def __init__(self, learning_rate=0.1, epochs=1000):
        self.learning_rate = learning_rate
        self.epochs = epochs

    def initialize(self, n_features):
        self.weights = np.zeros(n_features)
        self.bias = 0.0

    def predict_proba(self, X):
        """Probability that each row belongs to class 1."""
        return sigmoid(X @ self.weights + self.bias)

    def predict(self, X, threshold=0.5):
        return (self.predict_proba(X) >= threshold).astype(int)

    def compute_loss(self, X, y):
        """Binary cross-entropy: confident wrong answers are punished hard."""
        p = np.clip(self.predict_proba(X), 1e-12, 1 - 1e-12)
        return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))

    def compute_gradients(self, X, y):
        error = self.predict_proba(X) - y  # prediction minus truth
        return X.T @ error / len(y), error.mean()

    def fit(self, X, y):
        self.initialize(X.shape[1])
        self.loss_history = []
        for _ in range(self.epochs):
            grad_weights, grad_bias = self.compute_gradients(X, y)
            self.weights -= self.learning_rate * grad_weights
            self.bias -= self.learning_rate * grad_bias
            self.loss_history.append(self.compute_loss(X, y))
        return self
