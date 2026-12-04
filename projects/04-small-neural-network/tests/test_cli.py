import pytest

from small_nn.cli import main


@pytest.fixture(scope="module")
def model_path(tmp_path_factory):
    path = tmp_path_factory.mktemp("models") / "spiral.pt"
    assert main(["train", "--out", str(path), "--epochs", "250"]) == 0
    return path


def test_train_saves_the_model(model_path):
    assert model_path.exists()


def test_train_output(tmp_path, capsys):
    path = tmp_path / "m.pt"
    assert main(["train", "--out", str(path), "--epochs", "250"]) == 0
    out = capsys.readouterr().out
    assert "test accuracy" in out and "confusion matrix" in out and "model saved" in out
    accuracy = float(out.split("test accuracy")[1].split()[0])
    assert accuracy > 0.8  # guessing would score 0.33


def test_predict_uses_saved_model(model_path, capsys):
    assert main(["predict", "--model", str(model_path), "--point", "0.1", "0.2", "--point", "-0.5", "0.4"]) == 0
    lines = [line for line in capsys.readouterr().out.splitlines() if "->" in line]
    assert len(lines) == 2
    assert all("class" in line for line in lines)


def test_predict_without_a_model_fails_cleanly(tmp_path, capsys):
    assert main(["predict", "--model", str(tmp_path / "nope.pt"), "--point", "0", "0"]) == 1
    assert "not found" in capsys.readouterr().err


def test_compare_shows_hidden_layers_win(capsys):
    assert main(["compare", "--epochs", "250"]) == 0
    rows = [line for line in capsys.readouterr().out.splitlines() if "linear" in line or "neural network (" in line]
    linear_accuracy = float(rows[0].split()[-1])
    network_accuracy = float(rows[1].split()[-1])
    assert network_accuracy > linear_accuracy + 0.2


def test_bad_arguments_are_usage_errors():
    with pytest.raises(SystemExit) as info:
        main(["train", "--samples", "2"])
    assert info.value.code == 2


def test_train_saves_plot(tmp_path):
    pytest.importorskip("matplotlib")
    plot = tmp_path / "plots" / "run.png"
    assert main(["train", "--out", str(tmp_path / "m.pt"), "--epochs", "30", "--plot", str(plot)]) == 0
    assert plot.stat().st_size > 1000
