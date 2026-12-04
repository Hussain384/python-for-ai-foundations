import pytest
import torch

from small_nn.data import make_loaders, make_spirals, split_data
from small_nn.model import MLP


def test_spiral_shapes_and_labels():
    points, labels = make_spirals(n_per_class=50, n_classes=4)
    assert points.shape == (200, 2) and points.dtype == torch.float32
    assert labels.shape == (200,) and labels.dtype == torch.long
    assert labels.unique().tolist() == [0, 1, 2, 3]
    assert (labels.bincount() == 50).all()


def test_spirals_are_reproducible_and_seed_matters():
    a, _ = make_spirals(seed=1)
    b, _ = make_spirals(seed=1)
    c, _ = make_spirals(seed=2)
    assert torch.equal(a, b)
    assert not torch.equal(a, c)


def test_split_sizes_cover_all_data_without_overlap():
    points, labels = make_spirals(n_per_class=100)  # 300 points
    splits = split_data(points, labels, val_fraction=0.15, test_fraction=0.15)
    sizes = {name: len(tensors[0]) for name, tensors in splits.items()}
    assert sizes == {"val": 45, "test": 45, "train": 210}
    all_points = torch.cat([tensors[0] for tensors in splits.values()])
    assert len(all_points.unique(dim=0)) == len(points.unique(dim=0))  # nothing lost, nothing duplicated


def test_split_rejects_fractions_that_leave_no_training_data():
    points, labels = make_spirals(n_per_class=10)
    with pytest.raises(ValueError):
        split_data(points, labels, val_fraction=0.6, test_fraction=0.4)


def test_only_training_loader_shuffles():
    points, labels = make_spirals(n_per_class=40)
    loaders = make_loaders(split_data(points, labels), batch_size=16)
    first_val_batch = next(iter(loaders["val"]))[0]
    again = next(iter(loaders["val"]))[0]
    assert torch.equal(first_val_batch, again)  # validation order is fixed
    first = next(iter(loaders["train"]))[0]
    second = next(iter(loaders["train"]))[0]
    assert not torch.equal(first, second)  # training order changes every epoch


def test_mlp_output_shape_and_parameter_count():
    model = MLP(n_inputs=2, hidden=(8, 4), n_classes=3)
    assert model(torch.rand(5, 2)).shape == (5, 3)
    # (2*8 + 8) + (8*4 + 4) + (4*3 + 3) = 24 + 36 + 15
    assert model.parameter_count() == 75


def test_mlp_without_hidden_layers_is_a_single_linear_layer():
    model = MLP(n_inputs=2, hidden=(), n_classes=3)
    assert model.parameter_count() == 2 * 3 + 3
