"""Train all three models on generated data and print how they did."""

import argparse
from pathlib import Path

import numpy as np

from ml_scratch.data import StandardScaler, make_classification_data, make_regression_data, train_test_split
from ml_scratch.knn import KNNClassifier
from ml_scratch.linear_regression import LinearRegression
from ml_scratch.logistic_regression import LogisticRegression
from ml_scratch.metrics import accuracy, mae, mse, precision_recall_f1, r2_score


def run_regression(seed=0):
    X, y, true_weights, true_bias = make_regression_data(seed=seed)
    X_train, X_test, y_train, y_test = train_test_split(X, y, seed=seed)

    scaler = StandardScaler().fit(X_train)  # fit on train only
    X_train_s, X_test_s = scaler.transform(X_train), scaler.transform(X_test)

    model = LinearRegression(learning_rate=0.1, epochs=300).fit(X_train_s, y_train)
    exact_weights, exact_bias = LinearRegression.closed_form(X_train_s, y_train)
    predictions = model.predict(X_test_s)

    return {
        "model": model,
        "true_weights": true_weights,
        "true_bias": true_bias,
        "weights_gd": model.weights,
        "weights_exact": exact_weights,
        "bias_gd": model.bias,
        "bias_exact": exact_bias,
        "mse": mse(y_test, predictions),
        "mae": mae(y_test, predictions),
        "r2": r2_score(y_test, predictions),
        "baseline_mse": mse(y_test, np.full_like(y_test, y_train.mean())),  # always predict the average
    }


def run_classification(seed=0):
    X, y = make_classification_data(seed=seed)
    X_train, X_test, y_train, y_test = train_test_split(X, y, seed=seed)

    scaler = StandardScaler().fit(X_train)
    X_train_s, X_test_s = scaler.transform(X_train), scaler.transform(X_test)

    logistic = LogisticRegression(learning_rate=0.5, epochs=500).fit(X_train_s, y_train)
    knn = KNNClassifier(k=7).fit(X_train_s, y_train)

    results = {"logistic": logistic, "X_test": X_test_s, "y_test": y_test}
    for name, model in [("logistic", logistic), ("knn", knn)]:
        predicted = model.predict(X_test_s)
        precision, recall, f1 = precision_recall_f1(y_test, predicted)
        results[name + "_scores"] = {
            "accuracy": accuracy(y_test, predicted),
            "precision": precision,
            "recall": recall,
            "f1": f1,
        }
    majority = np.full_like(y_test, np.bincount(y_train.astype(int)).argmax())
    results["baseline_accuracy"] = accuracy(y_test, majority)  # always predict the commonest class
    return results


def print_results(regression, classification):
    print("LINEAR REGRESSION (gradient descent vs exact least squares)")
    print("  true weights:      ", np.round(regression["true_weights"], 2), "bias", regression["true_bias"])
    print("  gradient descent:  ", np.round(regression["weights_gd"], 2), "bias", round(regression["bias_gd"], 2))
    print("  exact solution:    ", np.round(regression["weights_exact"], 2), "bias", round(regression["bias_exact"], 2))
    print("  (learned on standardized features, so they only approximately match the true values)")
    print(f"  test MSE {regression['mse']:.3f}  (baseline {regression['baseline_mse']:.3f})")
    print(f"  test MAE {regression['mae']:.3f}   R2 {regression['r2']:.3f}")

    print("\nBINARY CLASSIFICATION (two overlapping blobs)")
    print(f"  baseline accuracy (always the commonest class): {classification['baseline_accuracy']:.3f}")
    for name in ("logistic", "knn"):
        scores = classification[name + "_scores"]
        print(
            f"  {name:8} accuracy {scores['accuracy']:.3f}  precision {scores['precision']:.3f}  "
            f"recall {scores['recall']:.3f}  f1 {scores['f1']:.3f}"
        )


def main(argv=None):
    parser = argparse.ArgumentParser(prog="ml_scratch", description="Train ML models written from scratch with NumPy.")
    parser.add_argument("--seed", type=int, default=0, help="random seed (default 0)")
    parser.add_argument("--plot", type=Path, metavar="FILE.png", help="save loss curves and decision boundary (needs matplotlib)")
    args = parser.parse_args(argv)

    regression = run_regression(args.seed)
    classification = run_classification(args.seed)
    print_results(regression, classification)

    if args.plot:
        from ml_scratch.plots import save_plots  # imported here: matplotlib is optional

        save_plots(regression, classification, args.plot)
        print(f"\nplot saved to {args.plot}")
    return 0
