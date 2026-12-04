import pytest
import torch

from small_nn.checkpoint import load_checkpoint, save_checkpoint
from small_nn.data import make_loaders, make_spirals, split_data
from small_nn.model import MLP
from small_nn.train import confusion_matrix, evaluate, train


@pytest.fixture(scope="module")
def loaders():
    torch.manual_seed(0)
    points, labels = make_spirals(n_per_class=100, n_classes=3, noise=0.2, seed=0)
    return make_loaders(split_data(points, labels, seed=0), seed=0)


@pytest.fixture(scope="module")
def trained(loaders):
    torch.manual_seed(0)
    model = MLP(hidden=(32, 32))
    history = train(model, loaders["train"], loaders["val"], epochs=300, lr=0.01)
    return model, history


def test_untrained_model_is_near_chance(loaders):
    torch.manual_seed(0)
    _, accuracy = evaluate(MLP(hidden=(32, 32)), loaders["test"])
    assert accuracy < 0.7  # three classes: guessing scores about 0.33


def test_network_learns_the_spirals(trained, loaders):
    model, history = trained
    _, test_accuracy = evaluate(model, loaders["test"])
    assert test_accuracy > 0.85  # guessing would score 0.33
    assert history["val_loss"][history["best_epoch"] - 1] < history["val_loss"][0]
    assert history["train_loss"][-1] < history["train_loss"][0]


def test_linear_model_cannot_learn_the_spirals(loaders):
    torch.manual_seed(0)
    model = MLP(hidden=())
    train(model, loaders["train"], loaders["val"], epochs=300, lr=0.01)
    _, accuracy = evaluate(model, loaders["test"])
    assert accuracy < 0.8  # straight lines cannot separate interleaved spirals


def test_train_restores_the_best_weights(trained, loaders):
    model, history = trained
    best_val_loss = min(history["val_loss"])
    val_loss, _ = evaluate(model, loaders["val"])
    assert val_loss == pytest.approx(best_val_loss, rel=1e-4)


def test_early_stopping_ends_before_max_epochs(loaders):
    torch.manual_seed(0)
    model = MLP(hidden=(16,))
    history = train(model, loaders["train"], loaders["val"], epochs=1000, lr=0.05, patience=5)
    assert len(history["val_loss"]) < 1000


def test_confusion_matrix_totals_match_test_set(trained, loaders):
    model, _ = trained
    matrix = confusion_matrix(model, loaders["test"], n_classes=3)
    assert matrix.sum().item() == len(loaders["test"].dataset)
    _, accuracy = evaluate(model, loaders["test"])
    assert matrix.diag().sum().item() / matrix.sum().item() == pytest.approx(accuracy)


def test_checkpoint_roundtrip_gives_identical_predictions(trained, tmp_path):
    model, _ = trained
    path = tmp_path / "nested" / "model.pt"
    save_checkpoint(path, model)
    restored = load_checkpoint(path)
    x = torch.rand(10, 2)
    model.eval()
    with torch.no_grad():
        assert torch.allclose(model(x), restored(x))
    assert restored.config == model.config
