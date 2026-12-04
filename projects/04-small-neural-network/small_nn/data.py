"""The spiral dataset: classes wound around each other, so no straight line can separate them."""

import numpy as np
import torch
from torch.utils.data import DataLoader, TensorDataset


def make_spirals(n_per_class=100, n_classes=3, noise=0.2, seed=0):
    """Return (points, labels): points are float32 (n, 2); labels are int64 class numbers."""
    rng = np.random.default_rng(seed)
    points, labels = [], []
    for label in range(n_classes):
        radius = np.linspace(0.05, 1.0, n_per_class)
        # each class starts at a different angle and winds outward
        angle = np.linspace(label * 4, (label + 1) * 4, n_per_class) + rng.normal(0, noise, n_per_class)
        points.append(np.column_stack([radius * np.sin(angle), radius * np.cos(angle)]))
        labels.append(np.full(n_per_class, label))
    return (
        torch.tensor(np.vstack(points), dtype=torch.float32),
        torch.tensor(np.concatenate(labels), dtype=torch.long),
    )


def split_data(points, labels, val_fraction=0.15, test_fraction=0.15, seed=0):
    """Shuffle, then cut into train / validation / test tensors."""
    if val_fraction + test_fraction >= 1:
        raise ValueError("validation and test fractions must leave some data for training")
    order = torch.randperm(len(points), generator=torch.Generator().manual_seed(seed))
    n_val = int(len(points) * val_fraction)
    n_test = int(len(points) * test_fraction)
    parts = {
        "val": order[:n_val],
        "test": order[n_val : n_val + n_test],
        "train": order[n_val + n_test :],
    }
    return {name: (points[index], labels[index]) for name, index in parts.items()}


def make_loaders(splits, batch_size=32, seed=0):
    """DataLoaders for each split; only the training data is shuffled."""
    generator = torch.Generator().manual_seed(seed)
    return {
        name: DataLoader(
            TensorDataset(*tensors),
            batch_size=batch_size,
            shuffle=(name == "train"),
            generator=generator if name == "train" else None,
        )
        for name, tensors in splits.items()
    }
