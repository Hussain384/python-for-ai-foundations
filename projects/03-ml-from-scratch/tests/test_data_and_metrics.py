import numpy as np
import pytest

from ml_scratch.data import StandardScaler, make_classification_data, train_test_split
from ml_scratch.metrics import accuracy, confusion_matrix, mae, mse, precision_recall_f1, r2_score


# --- data --------------------------------------------------------------------
def test_split_sizes_and_no_overlap():
    X = np.arange(100).reshape(50, 2)
    y = np.arange(50)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)
    assert len(X_train) == 40 and len(X_test) == 10
    assert set(y_train).isdisjoint(y_test)
    assert (X_train[:, 0] // 2 == y_train).all()  # rows and labels stay matched


def test_split_is_reproducible():
    X, y = make_classification_data()
    first = train_test_split(X, y, seed=3)
    second = train_test_split(X, y, seed=3)
    np.testing.assert_array_equal(first[0], second[0])


def test_split_validates_test_size():
    with pytest.raises(ValueError):
        train_test_split(np.zeros((4, 1)), np.zeros(4), test_size=1.5)


def test_scaler_gives_zero_mean_unit_std():
    X = np.random.default_rng(0).normal(5, 3, size=(200, 2))
    scaled = StandardScaler().fit_transform(X)
    np.testing.assert_allclose(scaled.mean(axis=0), 0, atol=1e-9)
    np.testing.assert_allclose(scaled.std(axis=0), 1, atol=1e-9)


def test_scaler_uses_training_statistics_on_new_data():
    scaler = StandardScaler().fit(np.array([[0.0], [10.0]]))  # mean 5, std 5
    assert scaler.transform(np.array([[15.0]])).item() == 2.0


def test_scaler_handles_constant_columns():
    scaled = StandardScaler().fit_transform(np.array([[1.0, 7.0], [2.0, 7.0]]))
    assert not np.isnan(scaled).any()


# --- metrics (small enough to check by hand) ---------------------------------
def test_regression_metrics():
    y_true = np.array([3.0, 5.0, 7.0])
    y_pred = np.array([2.0, 5.0, 9.0])
    assert mse(y_true, y_pred) == pytest.approx((1 + 0 + 4) / 3)
    assert mae(y_true, y_pred) == pytest.approx(1.0)
    assert r2_score(y_true, y_true) == 1.0
    assert r2_score(y_true, np.full(3, y_true.mean())) == pytest.approx(0.0)


def test_classification_metrics():
    y_true = np.array([1, 1, 1, 0, 0, 0, 0, 0])
    y_pred = np.array([1, 1, 0, 1, 0, 0, 0, 0])  # TP=2 FN=1 FP=1 TN=4
    assert confusion_matrix(y_true, y_pred).tolist() == [[4, 1], [1, 2]]
    assert accuracy(y_true, y_pred) == 0.75
    precision, recall, f1 = precision_recall_f1(y_true, y_pred)
    assert precision == pytest.approx(2 / 3)
    assert recall == pytest.approx(2 / 3)
    assert f1 == pytest.approx(2 / 3)


def test_metrics_with_no_positive_predictions_do_not_divide_by_zero():
    assert precision_recall_f1(np.array([1, 0]), np.array([0, 0])) == (0.0, 0.0, 0.0)


def test_accuracy_trap_on_imbalanced_data():
    y_true = np.array([1] * 5 + [0] * 95)
    always_no = np.zeros(100, dtype=int)
    assert accuracy(y_true, always_no) == 0.95
    assert precision_recall_f1(y_true, always_no)[1] == 0.0  # recall: found none of the positives
