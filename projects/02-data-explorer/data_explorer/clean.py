"""Step 5: clean the data. Returns a new DataFrame plus a log of what was done."""

import pandas as pd

from data_explorer.explore import NUMERIC_THRESHOLD, PLACEHOLDERS


def clean(df: pd.DataFrame, max_missing: float = 0.5) -> tuple[pd.DataFrame, list[str]]:
    """Clean `df` (the input is never changed).

    1. strip text and turn placeholders ("N/A", "?", "") into real missing values
    2. convert text columns that are mostly numbers to numeric
    3. lowercase text columns when that merges inconsistent spellings
    4. drop duplicate rows
    5. drop columns that are mostly missing (more than `max_missing`)
    6. fill the rest: median for numbers, "unknown" for text
    """
    out = df.copy()
    actions: list[str] = []

    for column in out.columns:
        if not pd.api.types.is_string_dtype(out[column]):
            continue

        # 1. whitespace and placeholders
        text = out[column].astype("string").str.strip()
        placeholders = text.str.lower().isin(PLACEHOLDERS)
        if placeholders.sum():
            actions.append(f"{column}: turned {int(placeholders.sum())} placeholder value(s) into missing")
        text = text.mask(placeholders)

        # 2. numbers stored as text
        numbers = pd.to_numeric(text, errors="coerce").astype("float64")
        if text.notna().sum() and numbers.notna().sum() / text.notna().sum() >= NUMERIC_THRESHOLD:
            bad = int(text.notna().sum() - numbers.notna().sum())
            actions.append(
                f"{column}: converted to numeric" + (f" ({bad} unparseable value(s) became missing)" if bad else "")
            )
            out[column] = numbers
            continue

        # 3. inconsistent capitalization
        lowered = text.str.lower()
        if lowered.nunique() < text.nunique():
            actions.append(f"{column}: merged spellings that differed only by case")
            text = lowered
        out[column] = text

    # 4. duplicates
    duplicates = int(out.duplicated().sum())
    if duplicates:
        out = out.drop_duplicates().reset_index(drop=True)
        actions.append(f"dropped {duplicates} duplicate row(s)")

    # 5. mostly-empty columns
    mostly_missing = [c for c in out.columns if out[c].isna().mean() > max_missing]
    if mostly_missing:
        out = out.drop(columns=mostly_missing)
        actions.append(f"dropped column(s) with more than {max_missing:.0%} missing: {', '.join(mostly_missing)}")

    # 6. fill what is left
    for column in out.columns:
        missing = int(out[column].isna().sum())
        if not missing:
            continue
        if pd.api.types.is_numeric_dtype(out[column]):
            value = out[column].median()
            out[column] = out[column].fillna(value)
            actions.append(f"{column}: filled {missing} missing value(s) with the median ({value:g})")
        else:
            out[column] = out[column].fillna("unknown")
            actions.append(f"{column}: filled {missing} missing value(s) with 'unknown'")

    return out, actions
