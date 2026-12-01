# 02 - Data Explorer

A command-line tool that loads a dataset, inspects it, calculates statistics, finds missing and dirty values, cleans the data, and writes a summary report. An early bridge from Python into AI: this is the first thing you do with any new dataset.

**Practices:** pandas (phase 07), exceptions, logging, project structure, pytest (phase 05).

## Setup
```bash
python -m pip install -r requirements.txt
```

## Run
From this folder, on the included messy sample (`sample_data/customers.csv`, 84 rows):
```bash
python -m data_explorer sample_data/customers.csv
python -m data_explorer sample_data/customers.csv --clean
python -m data_explorer sample_data/customers.csv --clean --output output/customers_clean.csv --report output/report.txt
```
It also reads `.json` files (a list of objects), and can save cleaned data as `.json`.
Exit codes: `0` success, `1` the dataset could not be loaded, `2` bad arguments. The original file is never modified.

## What the report shows
1. **Overview and columns:** rows, columns, memory, and each column's type.
2. **Missing values:** count and percent per column.
3. **Statistics:** mean, std, min, median, max for numbers; unique counts and most common values for text.
4. **Data quality:** duplicate rows, outliers (1.5 x IQR), placeholder text that hides missing values (`"?"`), and numbers stored as text.
5. **Correlations:** the strongest pairs of numeric columns.
6. **Cleaning (with `--clean`):** exactly what changed, plus before/after counts.

## What the sample data teaches
`make_sample_data.py` plants problems on purpose: missing values, `"N/A"` and `"?"` placeholders, `" usa"` vs `"USA"`, a number column with text in it, duplicate rows, and absurd values (age 150, spend 2500). Compare the report before and after `--clean`.

## Test
```bash
python -m pytest
```

## Layout
```
data_explorer/
├── loader.py    load CSV or JSON into a DataFrame
├── explore.py   structure, missing values, statistics, quality checks (pure functions)
├── clean.py     clean() returns (new DataFrame, list of actions taken)
├── report.py    build the text report
├── cli.py       arguments, saving files, exit codes
└── errors.py    DatasetError
```

## Notes and limits
- Cleaning choices are simple and visible: median for numbers, `"unknown"` for text. Other choices (mean, a model-based fill, dropping rows) change results; pick on purpose.
- **Outliers are flagged, not removed.** Whether 150 is a typo or a real value is your judgment.
- Filling missing values before splitting data into train and test sets leaks information into the test set. For real ML, compute the medians on the training set only.

## Extend it
- Add `--target churned` and show how each column relates to the target (the first step of feature selection).
- Plot histograms for numeric columns with matplotlib (phase 08).
- Add a `--sample N` option for very large files.
