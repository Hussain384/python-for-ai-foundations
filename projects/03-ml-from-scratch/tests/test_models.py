import numpy as np
import pytest

from ml_scratch.data import make_classification_data, make_regression_data, train_test_split
from ml_scratch.knn import KNNClassifier
from ml_scratch.linear_regression import LinearRegression
from ml_scratch.logistic_regression import LogisticRegression, sigmoid
from ml_scratch.metrics import accuracy, r2_score


def numerical_gradient(model, X, y, eps=1e-6):
    """Estimate every gradient by nudging each parameter slightly and measuring the loss change."""
    grad_weights = np.zeros_like(model.weights)
    for i in range(len(model.weights)):
        original = model.weights[i]
        model.weights[i] = original + eps
        up = model.compute_loss(X, y)
        model.weights[i] = original - eps
        down = model.compute_loss(X, y)
        model.weights[i] = original
        grad_weights[i] = (up - down) / (2 * eps)

    model.bias += eps
    up = model.compute_loss(X, y)
    model.bias -= 2 * eps
    down = model.compute_loss(X, y)
    model.bias += eps
    return grad_weights, (up - down) / (2 * eps)


# --- linear regression -------------------------------------------------------
def test_linear_regression_gradients_match_numerical_gradients():
    X, y, *_ = make_regression_data(n=50)
    model = LinearRegression()
    model.initialize(X.shape[1])
    model.weights = np.array([0.5, -1.0, 2.0])  # not zero, so the gradient is non-trivial
    model.bias = 0.3

    analytic_w, analytic_b = model.compute_gradients(X, y)
    numeric_w, numeric_b = numerical_gradient(model, X, y)
    np.testing.assert_allclose(analytic_w, numeric_w, rtol=1e-5, atol=1e-7)
    assert analytic_b == pytest.approx(numeric_b, rel=1e-5)


def test_gradient_descent_matches_closed_form():
    X, y, *_ = make_regression_data()
    model = LinearRegression(learning_rate=0.1, epochs=2000).fit(X, y)
    exact_weights, exact_bias = LinearRegression.closed_form(X, y)
    np.testing.assert_allclose(model.weights, exact_weights, atol=1e-3)
    assert model.bias == pytest.approx(exact_bias, abs=1e-3)


def test_linear_regression_recovers_true_parameters():
    X, y, true_weights, true_bias = make_regression_data(n=1000, noise=0.1)
    model = LinearRegression(learning_rate=0.1, epochs=1000).fit(X, y)
    np.testing.assert_allclose(model.weights, true_weights, atol=0.05)
    assert model.bias == pytest.approx(true_bias, abs=0.05)


def test_linear_regression_loss_decreases():
    X, y, *_ = make_regression_data()
    model = LinearRegression(epochs=100).fit(X, y)
    assert model.loss_history[-1] < model.loss_history[0] * 0.1
    assert all(b <= a + 1e-12 for a, b in zip(model.loss_history, model.loss_history[1:]))


def test_linear_regression_generalizes():
    X, y, *_ = make_regression_data()
    X_train, X_test, y_train, y_test = train_test_split(X, y)
    model = LinearRegression(epochs=500).fit(X_train, y_train)
    assert r2_score(y_test, model.predict(X_test)) > 0.95


# --- logistic regression -----------------------------------------------------
def test_sigmoid_values_and_no_overflow():
    assert sigmoid(0.0) == 0.5
    assert sigmoid(1000.0) == pytest.approx(1.0)
    assert sigmoid(-1000.0) == pytest.approx(0.0)
    np.testing.assert_allclose(sigmoid(np.array([2.0])) + sigmoid(np.array([-2.0])), [1.0])


def test_logistic_gradients_match_numerical_gradients():
    X, y = make_classification_data(n=60)
    model = LogisticRegression()
    model.initialize(2)
    model.weights = np.array([0.4, -0.7])
    model.bias = 0.1

    analytic_w, analytic_b = model.compute_gradients(X, y)
    numeric_w, numeric_b = numerical_gradient(model, X, y)
    np.testing.assert_allclose(analytic_w, numeric_w, rtol=1e-5, atol=1e-7)
    assert analytic_b == pytest.approx(numeric_b, rel=1e-5)


def test_logistic_regression_beats_baseline_and_loss_falls():
    X, y = make_classification_data(separation=3.0)
    X_train, X_test, y_train, y_test = train_test_split(X, y)
    model = LogisticRegression(learning_rate=0.5, epochs=500).fit(X_train, y_train)
    assert accuracy(y_test, model.predict(X_test)) > 0.9
    assert model.loss_history[-1] < model.loss_history[0]


def test_logistic_probabilities_are_valid():
    X, y = make_classification_data()
    probabilities = LogisticRegression(epochs=50).fit(X, y).predict_proba(X)
    assert probabilities.min() >= 0 and probabilities.max() <= 1


# --- k nearest neighbours ----------------------------------------------------
def test_knn_on_obvious_clusters():
    X = np.array([[0, 0], [0, 1], [1, 0], [10, 10], [10, 11], [11, 10]], dtype=float)
    y = np.array([0, 0, 0, 1, 1, 1])
    model = KNNClassifier(k=3).fit(X, y)
    assert model.predict(np.array([[0.5, 0.5], [10.5, 10.5]])).tolist() == [0, 1]


def test_knn_k1_memorizes_training_data():
    X, y = make_classification_data(n=100)
    assert accuracy(y, KNNClassifier(k=1).fit(X, y).predict(X)) == 1.0


def test_knn_validates_k():
    with pytest.raises(ValueError):
        KNNClassifier(k=0)
    with pytest.raises(ValueError):
        KNNClassifier(k=10).fit(np.zeros((3, 2)), np.zeros(3))
