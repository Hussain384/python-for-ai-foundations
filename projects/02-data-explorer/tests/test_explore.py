import pandas as pd

from data_explorer import explore


def test_structure(messy_df):
    info = explore.structure(messy_df)
    assert info["rows"] == 5
    assert info["columns"] == 5
    assert set(info["dtypes"]) == set(messy_df.columns)


def test_missing_report_counts_and_sorts(messy_df):
    report = explore.missing_report(messy_df)
    assert report.loc["age", "missing"] == 2
    assert report.loc["age", "percent"] == 40.0
    assert report.index[0] == "age"  # worst first
    assert report.loc["id", "missing"] == 0


def test_numeric_summary_has_only_numeric_columns(messy_df):
    summary = explore.numeric_summary(messy_df)
    assert set(summary.index) == {"age", "score"}
    assert summary.loc["score", "mean"] == 2.4


def test_numeric_summary_empty_when_no_numbers():
    assert explore.numeric_summary(pd.DataFrame({"a": ["x", "y"]})).empty


def test_categorical_summary(messy_df):
    summary = explore.categorical_summary(messy_df, top=1)
    assert summary["id"]["unique"] == 4
    assert summary["id"]["top"] == {"a2": 2}


def test_duplicate_count():
    assert explore.duplicate_count(pd.DataFrame({"a": [1, 1, 2], "b": [1, 1, 2]})) == 1


def test_outliers_detected_with_iqr():
    df = pd.DataFrame({"x": [10, 11, 12, 11, 10, 12, 11, 500]})
    assert explore.outlier_counts(df) == {"x": 1}


def test_placeholders_and_numeric_like(messy_df):
    assert explore.placeholder_counts(messy_df) == {"spend": 2, "country": 1}
    assert explore.numeric_like_columns(messy_df) == ["spend"]


def test_top_correlations():
    df = pd.DataFrame({"a": [1, 2, 3, 4], "b": [2, 4, 6, 8], "c": [4, 1, 3, 2]})
    best = explore.top_correlations(df, n=1)[0]
    assert best[:2] == ("a", "b")
    assert best[2] == 1.0


def test_top_correlations_needs_two_numeric_columns():
    assert explore.top_correlations(pd.DataFrame({"a": [1, 2, 3]})) == []
