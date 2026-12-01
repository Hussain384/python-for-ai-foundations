from pathlib import Path

import pandas as pd
import pytest

from data_explorer.cli import main

SAMPLE = Path(__file__).resolve().parent.parent / "sample_data" / "customers.csv"


def test_report_on_sample_dataset(capsys):
    assert main([str(SAMPLE)]) == 0
    out = capsys.readouterr().out
    for section in ("Overview", "Missing values", "Numeric statistics", "Data quality"):
        assert section in out
    assert "84 rows x 8 columns" in out
    assert "duplicate rows: 4" in out


def test_clean_and_save(tmp_path, capsys):
    output = tmp_path / "out" / "clean.csv"
    report = tmp_path / "report.txt"
    assert main([str(SAMPLE), "--clean", "--output", str(output), "--report", str(report)]) == 0

    cleaned = pd.read_csv(output)
    assert len(cleaned) == 80  # 4 duplicates removed
    assert cleaned.isna().sum().sum() == 0
    assert "After:  80 rows, 0 missing values" in report.read_text(encoding="utf-8")


def test_clean_to_json(tmp_path):
    output = tmp_path / "clean.json"
    assert main([str(SAMPLE), "--clean", "--output", str(output)]) == 0
    assert len(pd.read_json(output)) == 80


def test_missing_file_returns_1(tmp_path, capsys):
    assert main([str(tmp_path / "nope.csv")]) == 1
    assert "not found" in capsys.readouterr().err


def test_output_requires_clean(tmp_path):
    with pytest.raises(SystemExit) as info:
        main([str(SAMPLE), "--output", str(tmp_path / "x.csv")])
    assert info.value.code == 2


def test_refuses_to_overwrite_input(csv_path):
    with pytest.raises(SystemExit) as info:
        main([str(csv_path), "--clean", "--output", str(csv_path)])
    assert info.value.code == 2
