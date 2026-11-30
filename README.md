# Python for AI Foundations

**My public journey from web developer (JavaScript / PHP) to Python for AI, machine learning, and LLM engineering.**

I'm learning Python from the very beginning and building this repo as I go: small, runnable scripts, short notes in my own words, and practice projects. Everything is open so that anyone can follow along, borrow it, and start their own journey.

> You don't need to be a genius or have a math degree to start. You need a few small steps, taken in order, and a habit of running the code yourself. This repo is that path.

## Who is this for?
- Developers coming from JavaScript, PHP, or another language who want to move into AI/ML.
- Beginners who want a clear order to learn things in, instead of 50 open browser tabs.
- Anyone who learns best by running small examples and reading short notes.

## The learning path

Each phase is a folder of short, focused scripts you can run, plus a matching note in [`notes/`](notes/) with only the major points.

| Phase | Topic | What you learn | Notes |
|---|---|---|---|
| 01 | [Python Basics](01-python-basics/) | variables, data types, operators, input/output, conditions, loops | [notes](notes/01-python-basics.md) |
| 02 | [Data Structures](02-data-structures/) | lists, tuples, sets, dictionaries, comprehensions | [notes](notes/02-data-structures.md) |
| 03 | [Functions and OOP](03-functions-and-oop/) | functions, arguments, modules, classes, inheritance, composition, dataclasses | [notes](notes/03-functions-and-oop.md) |
| 04 | [Files and Data](04-files-and-data/) | paths, text files, JSON, CSV, small data-processing pipelines | [notes](notes/04-files-and-data.md) |
| 05 | [Python Engineering](05-python-engineering/) | exceptions, logging, environment variables, virtual environments, packages, config, type hints, testing, project structure, tooling | [notes](notes/05-python-engineering.md) |
| 06 | [NumPy](06-numpy/) | arrays, indexing, broadcasting, aggregation, matrix operations | [notes](notes/06-numpy.md) |
| 07 | [Pandas](07-pandas/) | Series, DataFrames, loading data, filtering, grouping, cleaning | [notes](notes/07-pandas.md) |
| 08 | [Data Visualization](08-data-visualization/) | matplotlib basics, distributions, scatter plots, training curves, model comparison | [notes](notes/08-data-visualization.md) |
| 09 | [PyTorch](09-pytorch/) | tensors, autograd, datasets, dataloaders, loss functions, optimizers, CPU vs GPU | [notes](notes/09-pytorch.md) |
| 10 | [Neural Networks](10-neural-networks/) | linear regression, classification, a first neural network, the training loop, evaluation | [notes](notes/10-neural-networks.md) |

The flow in one line:

```
Python basics -> data structures -> functions/OOP -> files & data
   -> engineering habits -> NumPy -> Pandas -> plots -> PyTorch -> neural networks
```

## Practice projects

After the phases, [`projects/`](projects/) has four small projects that put the pieces together. Each one has its own README, tests, and runs with one command.

| # | Project | Skills it practices |
|---|---|---|
| 01 | [CLI Text Analyzer](projects/01-cli-text-analyzer/) | argparse, logging, exceptions, dataclasses, tests |
| 02 | [Data Explorer](projects/02-data-explorer/) | pandas: inspect, find missing and odd values, clean, report |
| 03 | [ML From Scratch](projects/03-ml-from-scratch/) | NumPy only: gradient descent, linear and logistic regression, kNN |
| 04 | [Small Neural Network](projects/04-small-neural-network/) | PyTorch: train, validate, test, save, predict |

The order is on purpose: text -> tables -> models built by hand -> models built with a framework.

## Getting started

You need Python 3.10 or newer.

```bash
# 1. clone the repo
git clone https://github.com/<your-username>/python-for-ai-foundations.git
cd python-for-ai-foundations

# 2. create and activate a virtual environment
python -m venv .venv
.venv\Scripts\Activate.ps1          # Windows PowerShell
# source .venv/bin/activate         # macOS / Linux  (Git Bash: source .venv/Scripts/activate)

# 3. install what the later phases need
python -m pip install numpy pandas matplotlib pytest
python -m pip install torch --index-url https://download.pytorch.org/whl/cpu   # phases 09-10 and project 04
```

Phases 01-04 need nothing beyond Python itself. Install the packages when you reach the phase that uses them.

Run any script directly:

```bash
python 01-python-basics/variables.py
python 06-numpy/broadcasting.py
```

Run a project and its tests (from inside the project folder):

```bash
cd projects/03-ml-from-scratch
python -m ml_scratch
python -m pytest
```

> On Windows, if `python3` opens the Microsoft Store, use `python` (or `py`) instead.

## How to use this repo

1. **Go in order.** Each phase assumes the ones before it.
2. **Read the script, then run it, then change it.** Break things on purpose and see what happens. That is where learning sticks.
3. **Write the note yourself.** The notes here are mine; writing your own versions is the best exercise.
4. **Finish a project before moving on.** Then extend it: new features, your own data.
5. **Don't rush.** A phase a week is a perfectly good pace.

## Repo layout

```
python-for-ai-foundations/
├── 01-python-basics/ ... 10-neural-networks/   learning scripts, one folder per phase
├── notes/                                      short notes for each phase
└── projects/                                   four runnable practice projects
```

## Progress

- [x] 01 Python Basics
- [x] 02 Data Structures
- [x] 03 Functions and OOP
- [x] 04 Files and Data
- [x] 05 Python Engineering
- [x] 06 NumPy
- [x] 07 Pandas
- [x] 08 Data Visualization
- [x] 09 PyTorch
- [x] 10 Neural Networks
- [x] Practice projects 01-04
- [ ] Next: deeper machine learning (scikit-learn), then LLMs, embeddings, and building with APIs

## Contributing

This is a personal learning log, but you are welcome to help:
- Found a typo, a bug, or a confusing explanation? Open an issue or a pull request.
- Have a better way to explain something? Share it.
- Following along and want to say hi? Star the repo or open a discussion.

## Keep going

Everyone who writes AI code today once wrote their first `print("hello")`. If you came here to start, pick phase 01 and run your first script today. Small steps, taken daily, add up faster than you think.

## License

[MIT](LICENSE). Use it, copy it, learn from it.
