from ml_scratch.demo import main, run_classification, run_regression


def test_regression_demo_beats_baseline_and_matches_exact_solution():
    results = run_regression(seed=1)
    assert results["mse"] < results["baseline_mse"] * 0.1
    assert results["r2"] > 0.9
    assert abs(results["weights_gd"] - results["weights_exact"]).max() < 1e-2


def test_classification_demo_beats_baseline():
    results = run_classification(seed=1)
    assert results["logistic_scores"]["accuracy"] > results["baseline_accuracy"] + 0.2
    assert results["knn_scores"]["accuracy"] > results["baseline_accuracy"] + 0.2


def test_main_prints_summary(capsys):
    assert main([]) == 0
    out = capsys.readouterr().out
    assert "LINEAR REGRESSION" in out and "BINARY CLASSIFICATION" in out


def test_main_saves_plot(tmp_path):
    import pytest

    pytest.importorskip("matplotlib")  # plots are optional
    target = tmp_path / "plots" / "result.png"
    assert main(["--plot", str(target)]) == 0
    assert target.stat().st_size > 1000
