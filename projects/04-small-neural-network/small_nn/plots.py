"""Optional plots. Needs matplotlib (python -m pip install matplotlib)."""

from pathlib import Path

import torch


def save_plots(history, model, points, labels, path):
    import matplotlib

    matplotlib.use("Agg")  # draw to a file, no window
    import matplotlib.pyplot as plt

    fig, (ax_loss, ax_map) = plt.subplots(1, 2, figsize=(11, 4.5))

    # 1. training curves: the same picture used to spot overfitting
    ax_loss.plot(history["train_loss"], label="train loss")
    ax_loss.plot(history["val_loss"], label="validation loss")
    ax_loss.axvline(history["best_epoch"] - 1, color="gray", linestyle="--", label="best epoch")
    ax_loss.set_xlabel("epoch")
    ax_loss.set_ylabel("cross-entropy loss")
    ax_loss.set_title("Training curves")
    ax_loss.legend()

    # 2. what the model predicts everywhere in the plane, with the data on top
    padding = 0.15
    low = (points.min(dim=0).values - padding).tolist()
    high = (points.max(dim=0).values + padding).tolist()
    xs = torch.linspace(low[0], high[0], 200)
    ys = torch.linspace(low[1], high[1], 200)
    grid_x, grid_y = torch.meshgrid(xs, ys, indexing="xy")
    grid = torch.stack([grid_x.ravel(), grid_y.ravel()], dim=1)
    model.eval()
    with torch.no_grad():
        regions = model(grid).argmax(dim=1).reshape(grid_x.shape)
    ax_map.contourf(grid_x, grid_y, regions, alpha=0.25, levels=torch.arange(-0.5, labels.max().item() + 1.5).tolist())
    ax_map.scatter(points[:, 0], points[:, 1], c=labels, edgecolors="black", linewidths=0.3, s=18)
    ax_map.set_title("Learned decision regions")
    ax_map.set_xlabel("x")
    ax_map.set_ylabel("y")

    fig.tight_layout()
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=120)
    plt.close(fig)
