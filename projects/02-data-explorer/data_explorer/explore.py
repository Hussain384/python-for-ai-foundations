"""Steps 2-4: inspect structure, calculate statistics, find problems. No printing here."""

import pandas as pd

PLACEHOLDERS = {"", "n/a", "na", "none", "null", "nan", "-", "?"}
NUMERIC_THRESHOLD = 0.9  # a text column "looks numeric" if 90% of its values parse as numbers


def _text_columns(df: pd.DataFrame) -> list[str]:
    return [column for column in df.columns if pd.api.types.is_string_dtype(df[column])]


def numeric_columns(df: pd.DataFrame) -> list[str]:
    return df.select_dtypes(include="number").columns.tolist()


def other_columns(df: pd.DataFrame) -> list[str]:
    return df.select_dtypes(exclude="number").columns.tolist()


def structure(df: pd.DataFrame) -> dict:
    return {
        "rows": len(df),
        "columns": df.shape[1],
        "memory_kb": round(df.memory_usage(deep=True).sum() / 1024, 1),
        "dtypes": {column: str(dtype) for column, dtype in df.dtypes.items()},
    }


def missing_report(df: pd.DataFrame) -> pd.DataFrame:
    """Missing count and percent per column, worst first."""
    counts = df.isna().sum()
    report = pd.DataFrame({"missing": counts, "percent": (counts / len(df) * 100).round(1)})
    return report.sort_values("missing", ascending=False, kind="stable")


def numeric_summary(df: pd.DataFrame) -> pd.DataFrame:
    numbers = df[numeric_columns(df)]
    if numbers.empty:
        return pd.DataFrame()
    return numbers.describe().T.round(2)


def categorical_summary(df: pd.DataFrame, top: int = 3) -> dict[str, dict]:
    summary = {}
    for column in other_columns(df):
        counts = df[column].value_counts()
        summary[column] = {"unique": int(df[column].nunique()), "top": counts.head(top).to_dict()}
    return summary


def placeholder_counts(df: pd.DataFrame) -> dict[str, int]:
    """Text values like "N/A" or "?" that are really missing data in disguise."""
    counts = {}
    for column in _text_columns(df):
        text = df[column].astype("string").str.strip().str.lower()
        found = int(text.isin(PLACEHOLDERS).sum())
        if found:
            counts[column] = found
    return counts


def numeric_like_columns(df: pd.DataFrame) -> list[str]:
    """Text columns whose values are mostly numbers (usually a sign of dirty data)."""
    found = []
    for column in _text_columns(df):
        text = df[column].astype("string").str.strip()
        text = text.mask(text.str.lower().isin(PLACEHOLDERS)).dropna()
        if len(text) and pd.to_numeric(text, errors="coerce").notna().mean() >= NUMERIC_THRESHOLD:
            found.append(column)
    return found


def duplicate_count(df: pd.DataFrame) -> int:
    return int(df.duplicated().sum())


def outlier_counts(df: pd.DataFrame) -> dict[str, int]:
    """Count values beyond 1.5 x IQR from the quartiles, per numeric column."""
    counts = {}
    for column in numeric_columns(df):
        values = df[column].dropna()
        q1, q3 = values.quantile(0.25), values.quantile(0.75)
        spread = q3 - q1
        counts[column] = int(((values < q1 - 1.5 * spread) | (values > q3 + 1.5 * spread)).sum())
    return counts


def top_correlations(df: pd.DataFrame, n: int = 3) -> list[tuple[str, str, float]]:
    """Strongest pairs of numeric columns, by absolute correlation."""
    columns = numeric_columns(df)
    if len(columns) < 2:
        return []
    matrix = df[columns].corr()
    pairs = [
        (a, b, round(float(matrix.loc[a, b]), 2))
        for i, a in enumerate(columns)
        for b in columns[i + 1 :]
        if pd.notna(matrix.loc[a, b])
    ]
    return sorted(pairs, key=lambda pair: abs(pair[2]), reverse=True)[:n]
