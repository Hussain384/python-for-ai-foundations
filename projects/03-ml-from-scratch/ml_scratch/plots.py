"""Optional plots. Needs matplotlib (python -m pip install matplotlib)."""

from pathlib import Path

import numpy as np


def save_plots(regression, classification, path):
    import matplotlib

    matplotlib.use("Agg")  # draw to a file, no window
    import matplotlib.pyplot as plt

    fig, (ax_loss, ax_boundary) = plt.subplots(1, 2, figsize=(11, 4))

    # 1. the loss falling as gradient descent learns
    ax_loss.plot(regression["model"].loss_history, label="linear regression (MSE)")
    ax_loss.plot(classification["logistic"].loss_history, label="logistic regression (cross-entropy)")
    ax_loss.set_yscale("log")
    ax_loss.set_xlabel("epoch")
    ax_loss.set_ylabel("loss (log scale)")
    ax_loss.set_title("Training loss")
    ax_loss.legend()

    # 2. the straight-line decision boundary the logistic model learned
    X, y, model = classification["X_test"], classification["y_test"], classification["logistic"]
    ax_boundary.scatter(X[y == 0, 0], X[y == 0, 1], label="class 0", alpha=0.7)
    ax_boundary.scatter(X[y == 1, 0], X[y == 1, 1], label="class 1", alpha=0.7)
    w1, w2 = model.weights
    xs = np.array([X[:, 0].min(), X[:, 0].max()])
    if w2 != 0:
        ax_boundary.plot(xs, -(w1 * xs + model.bias) / w2, color="black", linestyle="--", label="decision boundary")
    ax_boundary.set_ylim(X[:, 1].min() - 0.5, X[:, 1].max() + 0.5)
    ax_boundary.set_xlabel("feature 1 (standardized)")
    ax_boundary.set_ylabel("feature 2 (standardized)")
    ax_boundary.set_title("Logistic regression on the test set")
    ax_boundary.legend()

    fig.tight_layout()
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=120)
    plt.close(fig)
