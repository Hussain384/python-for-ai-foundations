"""Step 1: load a dataset from CSV or JSON into a DataFrame."""

import logging
from pathlib import Path

import pandas as pd

from data_explorer.errors import DatasetError

logger = logging.getLogger(__name__)

SUPPORTED = (".csv", ".json")


def load_dataset(path: Path) -> pd.DataFrame:
    """Load a .csv file or a .json file (a list of objects)."""
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix not in SUPPORTED:
        raise DatasetError(f"unsupported file type {suffix or '(none)'}; use {' or '.join(SUPPORTED)}")
    if not path.is_file():
        raise DatasetError(f"file not found: {path}")

    try:
        df = pd.read_csv(path) if suffix == ".csv" else pd.read_json(path)
    except (ValueError, pd.errors.ParserError) as error:  # EmptyDataError is a ValueError
        raise DatasetError(f"could not parse {path.name}: {error}") from error

    if df.empty:
        raise DatasetError(f"{path.name} contains no rows")
    logger.debug("loaded %s: %d rows x %d columns", path.name, *df.shape)
    return df
