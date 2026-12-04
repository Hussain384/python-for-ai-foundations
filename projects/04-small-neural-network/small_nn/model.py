"""The network: a stack of linear layers with ReLU activations between them."""

from torch import nn


class MLP(nn.Module):
    """Multi-layer perceptron.

    input -> [Linear -> ReLU] x len(hidden) -> Linear -> one score (logit) per class

    hidden=()  gives a plain linear classifier (no hidden layers, so no curves).
    """

    def __init__(self, n_inputs=2, hidden=(32, 32), n_classes=3):
        super().__init__()
        self.config = {"n_inputs": n_inputs, "hidden": tuple(hidden), "n_classes": n_classes}
        layers = []
        size = n_inputs
        for width in hidden:
            layers += [nn.Linear(size, width), nn.ReLU()]  # weights, then the non-linear bend
            size = width
        layers.append(nn.Linear(size, n_classes))  # raw scores; CrossEntropyLoss applies softmax
        self.net = nn.Sequential(*layers)

    def forward(self, x):
        return self.net(x)

    def parameter_count(self):
        return sum(parameter.numel() for parameter in self.parameters())
