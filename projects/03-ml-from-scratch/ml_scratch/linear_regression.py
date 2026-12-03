"""Linear regression from scratch: prediction = X @ weights + bias."""

import numpy as np


class LinearRegression:
    """Fit by gradient descent: repeatedly step the weights downhill on the squared error."""

    def __init__(self, learning_rate=0.1, epochs=500):
        self.learning_rate = learning_rate
        self.epochs = epochs

    def initialize(self, n_features):
        self.weights = np.zeros(n_features)
        self.bias = 0.0

    def predict(self, X):
        return X @ self.weights + self.bias

    def compute_loss(self, X, y):
        return float(np.mean((self.predict(X) - y) ** 2))

    def compute_gradients(self, X, y):
        """Derivative of the mean squared error with respect to each weight and the bias."""
        error = self.predict(X) - y  # shape (n,)
        grad_weights = 2 * X.T @ error / len(y)  # shape (n_features,)
        grad_bias = 2 * error.mean()
        return grad_weights, grad_bias

    def fit(self, X, y):
        self.initialize(X.shape[1])
        self.loss_history = []
        for _ in range(self.epochs):
            grad_weights, grad_bias = self.compute_gradients(X, y)
            self.weights -= self.learning_rate * grad_weights
            self.bias -= self.learning_rate * grad_bias
            self.loss_history.append(self.compute_loss(X, y))
        return self

    @staticmethod
    def closed_form(X, y):
        """The exact answer in one step (least squares). Used to check gradient descent."""
        with_ones = np.hstack([X, np.ones((len(X), 1))])  # extra column of ones for the bias
        solution, *_ = np.linalg.lstsq(with_ones, y, rcond=None)
        return solution[:-1], float(solution[-1])
