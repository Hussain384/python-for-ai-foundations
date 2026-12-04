"""Training and evaluation.

One step of learning:
    input -> weights -> activation -> output (logits) -> loss -> gradient -> optimizer -> updated weights
"""

import copy
import logging

import torch
from torch import nn

logger = logging.getLogger(__name__)


def evaluate(model, loader, device="cpu"):
    """Return (average loss, accuracy) over a loader, without learning."""
    model.eval()
    loss_function = nn.CrossEntropyLoss(reduction="sum")
    total_loss, correct, count = 0.0, 0, 0
    with torch.no_grad():  # no gradients needed when only measuring
        for x, y in loader:
            x, y = x.to(device), y.to(device)
            logits = model(x)
            total_loss += loss_function(logits, y).item()
            correct += (logits.argmax(dim=1) == y).sum().item()
            count += len(y)
    return total_loss / count, correct / count


def train(model, train_loader, val_loader, epochs=200, lr=0.01, patience=40, device="cpu", log_every=0):
    """Train with Adam and keep the weights that did best on validation data.

    Stops early if validation loss has not improved for `patience` epochs.
    Returns a history dict; `model` ends up holding the best weights.
    """
    model.to(device)
    loss_function = nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)

    history = {"train_loss": [], "val_loss": [], "val_accuracy": []}
    best_val_loss, best_state, best_epoch = float("inf"), copy.deepcopy(model.state_dict()), 0

    for epoch in range(1, epochs + 1):
        model.train()
        running_loss, seen = 0.0, 0
        for x, y in train_loader:
            x, y = x.to(device), y.to(device)
            logits = model(x)  # forward pass
            loss = loss_function(logits, y)  # how wrong?
            optimizer.zero_grad()  # clear old gradients
            loss.backward()  # gradients for every weight
            optimizer.step()  # update the weights
            running_loss += loss.item() * len(y)
            seen += len(y)

        val_loss, val_accuracy = evaluate(model, val_loader, device)
        history["train_loss"].append(running_loss / seen)
        history["val_loss"].append(val_loss)
        history["val_accuracy"].append(val_accuracy)

        if val_loss < best_val_loss:
            best_val_loss, best_epoch = val_loss, epoch
            best_state = copy.deepcopy(model.state_dict())
        if log_every and (epoch == 1 or epoch % log_every == 0):
            logger.info(
                "epoch %3d  train_loss %.3f  val_loss %.3f  val_acc %.3f",
                epoch, history["train_loss"][-1], val_loss, val_accuracy,
            )
        if epoch - best_epoch >= patience:
            logger.info("early stop at epoch %d (best was %d)", epoch, best_epoch)
            break

    model.load_state_dict(best_state)
    history["best_epoch"] = best_epoch
    return history


def confusion_matrix(model, loader, n_classes, device="cpu"):
    """Rows are the true class, columns the predicted class."""
    model.eval()
    matrix = torch.zeros(n_classes, n_classes, dtype=torch.long)
    with torch.no_grad():
        for x, y in loader:
            predicted = model(x.to(device)).argmax(dim=1).cpu()
            for true, guess in zip(y, predicted):
                matrix[true, guess] += 1
    return matrix
