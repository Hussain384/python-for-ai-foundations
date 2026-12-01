"""Command-line interface for the data explorer."""

import argparse
import logging
import sys
from pathlib import Path

import pandas as pd

from data_explorer.clean import clean
from data_explorer.errors import DatasetError
from data_explorer.loader import load_dataset
from data_explorer.report import build_report

logger = logging.getLogger(__name__)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="data_explorer",
        description="Explore a CSV or JSON dataset: structure, statistics, missing values, cleaning.",
    )
    parser.add_argument("path", type=Path, help="a .csv file or a .json file (list of objects)")
    parser.add_argument("--clean", action="store_true", help="also clean the data and show what changed")
    parser.add_argument("--output", type=Path, help="save the cleaned data (.csv or .json); needs --clean")
    parser.add_argument("--report", type=Path, help="also save the report to this text file")
    parser.add_argument("--max-missing", type=float, default=0.5, help="drop columns missing more than this share (default 0.5)")
    parser.add_argument("--top", type=int, default=3, help="most common values to show per text column")
    parser.add_argument("-v", "--verbose", action="store_true", help="show debug logs on stderr")
    return parser


def save_dataset(df: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix.lower() == ".json":
        df.to_json(path, orient="records", indent=2)
    else:
        df.to_csv(path, index=False)


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.output and not args.clean:
        parser.error("--output needs --clean")
    if args.output and args.output.suffix.lower() not in {".csv", ".json"}:
        parser.error("--output must end in .csv or .json")
    if args.output and args.output.resolve() == args.path.resolve():
        parser.error("--output must be a different file than the input (the original stays untouched)")
    if not 0 <= args.max_missing <= 1:
        parser.error("--max-missing must be between 0 and 1")

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.WARNING,
        format="%(levelname)s %(name)s: %(message)s",
        stream=sys.stderr,
    )

    try:
        df = load_dataset(args.path)
    except DatasetError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1

    cleaned, actions = (clean(df, args.max_missing) if args.clean else (None, None))
    report = build_report(df, args.path.name, cleaned, actions, args.top)
    print(report)

    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(report, encoding="utf-8")
        print(f"report saved to {args.report}")
    if args.output and cleaned is not None:
        save_dataset(cleaned, args.output)
        print(f"cleaned data saved to {args.output}")
    return 0
