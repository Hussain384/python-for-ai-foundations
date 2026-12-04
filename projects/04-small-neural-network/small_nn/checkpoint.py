"""Save and load a trained model together with the settings needed to rebuild it."""

from pathlib import Path

import torch

from small_nn.model import MLP


def save_checkpoint(path, model):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    torch.save({"config": model.config, "state_dict": model.state_dict()}, path)


def load_checkpoint(path):
    """Rebuild the same architecture, load the weights, and switch to evaluation mode."""
    # weights_only=True refuses to unpickle arbitrary code: only tensors and plain data load.
    checkpoint = torch.load(path, map_location="cpu", weights_only=True)
    model = MLP(**checkpoint["config"])
    model.load_state_dict(checkpoint["state_dict"])
    model.eval()
    return model
