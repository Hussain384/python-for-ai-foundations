"""Turn the analysis into a readable text report."""

import pandas as pd

from data_explorer import explore


def _section(title: str) -> str:
    return f"\n{title}\n{'-' * len(title)}"


def _format_counts(label: str, counts: dict[str, int]) -> str:
    found = {column: count for column, count in counts.items() if count}
    return f"{label}: " + (", ".join(f"{c}={n}" for c, n in found.items()) if found else "none")


def build_report(
    df: pd.DataFrame,
    name: str,
    cleaned: pd.DataFrame | None = None,
    actions: list[str] | None = None,
    top: int = 3,
) -> str:
    info = explore.structure(df)
    lines = [f"DATASET EXPLORER: {name}", "=" * (18 + len(name))]

    lines.append(_section("Overview"))
    lines.append(f"{info['rows']} rows x {info['columns']} columns, {info['memory_kb']} KB in memory")

    lines.append(_section("Columns"))
    width = max(len(column) for column in info["dtypes"])
    lines += [f"{column:<{width}}  {dtype}" for column, dtype in info["dtypes"].items()]
    lines.append("\nFirst rows:")
    lines.append(df.head().to_string())

    lines.append(_section("Missing values"))
    missing = explore.missing_report(df)
    problems = missing[missing["missing"] > 0]
    lines.append(problems.to_string() if not problems.empty else "none")

    numeric = explore.numeric_summary(df)
    if not numeric.empty:
        lines.append(_section("Numeric statistics"))
        lines.append(numeric[["count", "mean", "std", "min", "50%", "max"]].to_string())

    categorical = explore.categorical_summary(df, top)
    if categorical:
        lines.append(_section("Text and category columns"))
        for column, details in categorical.items():
            common = ", ".join(f"{value} ({count})" for value, count in details["top"].items())
            lines.append(f"{column}: {details['unique']} unique; most common: {common}")

    lines.append(_section("Data quality"))
    lines.append(f"duplicate rows: {explore.duplicate_count(df)}")
    lines.append(_format_counts("outliers (1.5 x IQR)", explore.outlier_counts(df)))
    lines.append(_format_counts("placeholder text hiding missing values", explore.placeholder_counts(df)))
    stored_as_text = explore.numeric_like_columns(df)
    lines.append(f"numbers stored as text: {', '.join(stored_as_text) if stored_as_text else 'none'}")

    correlations = explore.top_correlations(df)
    if correlations:
        lines.append(_section("Strongest correlations"))
        lines += [f"{a} ~ {b}: {value:+.2f}" for a, b, value in correlations]

    if cleaned is not None:
        lines.append(_section("Cleaning"))
        lines += [f"- {action}" for action in actions or []] or ["- nothing to clean"]
        lines.append(
            f"\nBefore: {len(df)} rows, {int(df.isna().sum().sum())} missing values"
            f"\nAfter:  {len(cleaned)} rows, {int(cleaned.isna().sum().sum())} missing values"
        )
        lines.append("\nCleaned numeric statistics:")
        summary = explore.numeric_summary(cleaned)
        lines.append(summary[["count", "mean", "std", "min", "50%", "max"]].to_string() if not summary.empty else "none")
        lines.append(
            "\n" + _format_counts("outliers still present (flagged, not removed)", explore.outlier_counts(cleaned))
            + "\nWhether an extreme value is an error or a real case is your decision: check these rows by hand."
        )

    return "\n".join(lines) + "\n"
