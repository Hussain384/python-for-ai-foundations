import pytest

from data_explorer.errors import DatasetError
from data_explorer.loader import load_dataset


def test_load_csv(csv_path):
    df = load_dataset(csv_path)
    assert df.shape == (5, 5)


def test_load_json(tmp_path):
    path = tmp_path / "data.json"
    path.write_text('[{"a": 1, "b": "x"}, {"a": 2, "b": "y"}]', encoding="utf-8")
    df = load_dataset(path)
    assert df["a"].tolist() == [1, 2]


def test_missing_file(tmp_path):
    with pytest.raises(DatasetError, match="not found"):
        load_dataset(tmp_path / "nope.csv")


def test_unsupported_extension(tmp_path):
    path = tmp_path / "data.xlsx"
    path.write_text("x")
    with pytest.raises(DatasetError, match="unsupported"):
        load_dataset(path)


def test_empty_csv(tmp_path):
    path = tmp_path / "empty.csv"
    path.write_text("a,b\n", encoding="utf-8")
    with pytest.raises(DatasetError, match="no rows"):
        load_dataset(path)


def test_invalid_json(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text("{not json", encoding="utf-8")
    with pytest.raises(DatasetError, match="could not parse"):
        load_dataset(path)
