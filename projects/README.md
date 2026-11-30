# Projects

Four small projects that put the phases together. Each has its own README, `requirements.txt`, and tests, and is run from inside its own folder with `python -m <package>`.

| # | Project | Uses | Run it |
|---|---|---|---|
| 01 | [CLI Text Analyzer](01-cli-text-analyzer/) | standard library: argparse, logging, exceptions, dataclasses | `python -m text_analyzer sample/sample.txt` |
| 02 | [Data Explorer](02-data-explorer/) | pandas: load, inspect, find missing values, clean, report | `python -m data_explorer sample_data/customers.csv --clean` |
| 03 | [ML From Scratch](03-ml-from-scratch/) | NumPy only: gradient descent, linear and logistic regression, kNN | `python -m ml_scratch` |
| 04 | [Small Neural Network](04-small-neural-network/) | PyTorch: datasets, training loop, validation, save and predict | `python -m small_nn compare` |

The order is on purpose: text -> tables -> models built by hand -> models built with a framework.

## Setup (once)
```bash
python -m venv .venv
.venv\Scripts\Activate.ps1                       # Git Bash: source .venv/Scripts/activate
python -m pip install pytest numpy pandas matplotlib
python -m pip install torch --index-url https://download.pytorch.org/whl/cpu   # only for project 04
```

## Run every project's tests
```bash
cd 01-cli-text-analyzer && python -m pytest && cd ..
cd 02-data-explorer && python -m pytest && cd ..
cd 03-ml-from-scratch && python -m pytest && cd ..
cd 04-small-neural-network && python -m pytest && cd ..
```
(Run each from its own folder: each has a `pytest.ini` that puts its folder on the import path.)

## What each project teaches
- **01** structure: pure functions for logic, a thin CLI for input and output, clear errors, tests.
- **02** the first thing to do with any dataset: look at it, measure what is missing or odd, and clean it without losing the original.
- **03** what "training" is: predict, measure the loss, compute the gradient, step. Gradient checks prove the math is right.
- **04** the same loop with PyTorch, plus what real projects add: train/validation/test splits, early stopping, saved models.
