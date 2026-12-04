"""Command-line interface: train, compare, and predict."""

import argparse
import logging
import random
import sys
from pathlib import Path

import numpy as np
import torch

from small_nn.checkpoint import load_checkpoint, save_checkpoint
from small_nn.data import make_loaders, make_spirals, split_data
from small_nn.model import MLP
from small_nn.train import confusion_matrix, evaluate, train

DEFAULT_MODEL = Path("output/spiral_model.pt")


def set_seed(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


def pick_device():
    return "cuda" if torch.cuda.is_available() else "cpu"


def build_parser():
    parser = argparse.ArgumentParser(prog="small_nn", description="A small neural network on the spiral dataset.")
    commands = parser.add_subparsers(dest="command", required=True)

    def add_data_options(sub):
        sub.add_argument("--samples", type=int, default=100, help="points per class (default 100)")
        sub.add_argument("--classes", type=int, default=3, help="number of spiral arms (default 3)")
        sub.add_argument("--noise", type=float, default=0.2, help="noise in the angle (default 0.2)")
        sub.add_argument("--seed", type=int, default=0, help="random seed (default 0)")
        sub.add_argument("--epochs", type=int, default=300, help="maximum epochs (default 300)")
        sub.add_argument("--lr", type=float, default=0.01, help="learning rate (default 0.01)")

    train_cmd = commands.add_parser("train", help="train a model and report test accuracy")
    add_data_options(train_cmd)
    train_cmd.add_argument("--hidden", type=int, nargs="*", default=[32, 32],
                           help="hidden layer sizes, e.g. --hidden 64 64; give none for a linear model")
    train_cmd.add_argument("--out", type=Path, default=DEFAULT_MODEL, help=f"where to save the model (default {DEFAULT_MODEL})")
    train_cmd.add_argument("--plot", type=Path, metavar="FILE.png", help="save training curves and decision regions (needs matplotlib)")

    compare_cmd = commands.add_parser("compare", help="train a linear model and a neural network on the same data")
    add_data_options(compare_cmd)

    predict_cmd = commands.add_parser("predict", help="classify points with a saved model")
    predict_cmd.add_argument("--model", type=Path, default=DEFAULT_MODEL, help=f"saved model (default {DEFAULT_MODEL})")
    predict_cmd.add_argument("--point", type=float, nargs=2, action="append", required=True,
                             metavar=("X", "Y"), help="a point to classify; repeat for several")
    return parser


def prepare(args):
    set_seed(args.seed)
    points, labels = make_spirals(args.samples, args.classes, args.noise, args.seed)
    splits = split_data(points, labels, seed=args.seed)
    return points, labels, splits, make_loaders(splits, seed=args.seed)


def fit(args, hidden, loaders, log_every=0):
    set_seed(args.seed)  # same starting weights for a fair comparison
    model = MLP(n_inputs=2, hidden=hidden, n_classes=args.classes)
    history = train(model, loaders["train"], loaders["val"], epochs=args.epochs, lr=args.lr,
                    device=pick_device(), log_every=log_every)
    model.to("cpu")
    return model, history


def run_train(args):
    points, labels, splits, loaders = prepare(args)
    sizes = {name: len(tensors[0]) for name, tensors in splits.items()}
    print(f"data: {sizes['train']} train / {sizes['val']} validation / {sizes['test']} test points, {args.classes} classes")

    model, history = fit(args, tuple(args.hidden), loaders, log_every=25)
    test_loss, test_accuracy = evaluate(model, loaders["test"])
    print(f"model: {model.config['hidden'] or 'no hidden layers'} ({model.parameter_count()} parameters)")
    print(f"best epoch {history['best_epoch']}: validation accuracy {max(history['val_accuracy']):.3f}")
    print(f"test loss {test_loss:.3f}   test accuracy {test_accuracy:.3f}   (guessing would score {1 / args.classes:.3f})")
    print("confusion matrix (rows = true class, columns = predicted):")
    print(confusion_matrix(model, loaders["test"], args.classes).numpy())

    save_checkpoint(args.out, model)
    print(f"model saved to {args.out}")
    if args.plot:
        from small_nn.plots import save_plots

        save_plots(history, model, points, labels, args.plot)
        print(f"plot saved to {args.plot}")
    return 0


def run_compare(args):
    _, _, _, loaders = prepare(args)
    print(f"{'model':<28}{'parameters':>11}{'test accuracy':>15}")
    for name, hidden in [("linear (no hidden layers)", ()), ("neural network (32, 32)", (32, 32))]:
        model, _ = fit(args, hidden, loaders)
        _, accuracy = evaluate(model, loaders["test"])
        print(f"{name:<28}{model.parameter_count():>11}{accuracy:>15.3f}")
    print("\nThe spirals cannot be split by straight lines; hidden layers with ReLU can bend.")
    return 0


def run_predict(args):
    try:
        model = load_checkpoint(args.model)
    except FileNotFoundError:
        print(f"error: model file not found: {args.model} (run the train command first)", file=sys.stderr)
        return 1
    points = torch.tensor(args.point, dtype=torch.float32)
    with torch.no_grad():
        probabilities = torch.softmax(model(points), dim=1)
    for (x, y), row in zip(args.point, probabilities):
        best = int(row.argmax())
        shown = "  ".join(f"class {k}: {p:.2f}" for k, p in enumerate(row.tolist()))
        print(f"({x:+.2f}, {y:+.2f}) -> class {best}   [{shown}]")
    return 0


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command in {"train", "compare"}:
        if args.samples < 10 or args.classes < 2 or args.epochs < 1:
            parser.error("need --samples >= 10, --classes >= 2, --epochs >= 1")
        if args.command == "train" and any(width < 1 for width in args.hidden):
            parser.error("hidden layer sizes must be at least 1")

    logging.basicConfig(level=logging.INFO, format="  %(message)s", stream=sys.stdout)
    handlers = {"train": run_train, "compare": run_compare, "predict": run_predict}
    return handlers[args.command](args)
