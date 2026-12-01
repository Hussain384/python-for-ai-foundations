import numpy as np
import pandas as pd
import pytest


@pytest.fixture
def messy_df():
    """Small DataFrame with the problems the project must find and fix."""
    return pd.DataFrame(
        {
            "id": ["a1", "a2", "a3", "a4", "a2"],
            "age": [25.0, np.nan, 40.0, 30.0, np.nan],
            "spend": ["10.5", "?", "20", "15", "?"],  # numbers stored as text, with a placeholder
            "country": [" USA", "usa", "UK", "N/A", "usa"],
            "score": [1, 2, 3, 4, 2],
        }
    )


@pytest.fixture
def csv_path(tmp_path, messy_df):
    path = tmp_path / "data.csv"
    messy_df.to_csv(path, index=False)
    return path
