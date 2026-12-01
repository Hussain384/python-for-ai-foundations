import pandas as pd

from data_explorer.clean import clean


def test_no_missing_values_remain(messy_df):
    cleaned, _ = clean(messy_df)
    assert cleaned.isna().sum().sum() == 0


def test_duplicates_removed(messy_df):
    df = pd.concat([messy_df, messy_df.iloc[[0]]], ignore_index=True)
    cleaned, actions = clean(df)
    assert not cleaned.duplicated().any()
    assert any("duplicate" in action for action in actions)


def test_text_column_with_numbers_becomes_numeric(messy_df):
    cleaned, actions = clean(messy_df)
    assert pd.api.types.is_float_dtype(cleaned["spend"])
    assert cleaned["spend"].tolist()[:1] == [10.5]
    assert any("spend: converted to numeric" in action for action in actions)


def test_placeholders_and_case_are_normalized(messy_df):
    cleaned, _ = clean(messy_df)
    assert set(cleaned["country"]) == {"usa", "uk", "unknown"}  # " USA" and "usa" merged; N/A -> unknown


def test_numeric_missing_filled_with_median(messy_df):
    cleaned, _ = clean(messy_df)
    assert cleaned["age"].tolist()[1] == 30.0  # median of 25, 40, 30


def test_mostly_missing_column_is_dropped():
    df = pd.DataFrame({"a": [1, 2, 3, 4], "b": [None, None, None, 1.0]})
    cleaned, actions = clean(df, max_missing=0.5)
    assert list(cleaned.columns) == ["a"]
    assert any("dropped column" in action for action in actions)


def test_input_is_not_modified(messy_df):
    before = messy_df.copy()
    clean(messy_df)
    pd.testing.assert_frame_equal(messy_df, before)


def test_clean_data_needs_no_actions():
    df = pd.DataFrame({"a": [1.0, 2.0], "b": ["x", "y"]})
    cleaned, actions = clean(df)
    assert actions == []
    pd.testing.assert_frame_equal(cleaned.astype({"b": df["b"].dtype}), df)
