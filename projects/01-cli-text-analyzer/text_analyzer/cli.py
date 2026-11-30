"""Command-line interface: read files (or stdin), print a report or JSON."""

import argparse
import json
import logging
import sys
from pathlib import Path

from text_analyzer.analyzer import TextStats, analyze_text
from text_analyzer.errors import AnalyzerError

logger = logging.getLogger(__name__)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="text_analyzer",
        description="Count words, sentences, and frequent words in UTF-8 text files.",
    )
    parser.add_argument("files", nargs="+", help='text files to analyze; "-" reads standard input')
    parser.add_argument("--top", type=int, default=10, help="how many frequent words to show (default 10)")
    parser.add_argument("--min-length", type=int, default=1, help="ignore words shorter than this when ranking")
    parser.add_argument("--exclude-stopwords", action="store_true", help='ignore common words like "the" and "and"')
    parser.add_argument("--json", action="store_true", help="print JSON instead of a text report")
    parser.add_argument("-v", "--verbose", action="store_true", help="show debug logs on stderr")
    return parser


def read_source(name: str) -> str:
    """Read a file (or stdin for "-") as UTF-8 text."""
    if name == "-":
        return sys.stdin.read()
    path = Path(name)
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError:
        raise AnalyzerError(f"file not found: {name}") from None
    except IsADirectoryError:
        raise AnalyzerError(f"not a file: {name}") from None
    except UnicodeDecodeError:
        raise AnalyzerError(f"{name} is not valid UTF-8 text") from None
    except OSError as error:
        raise AnalyzerError(f"cannot read {name}: {error.strerror}") from error


def format_report(source: str, stats: TextStats) -> str:
    lines = [
        f"== {source if source != '-' else '<stdin>'} ==",
        f"Characters:              {stats.characters}",
        f"Words:                   {stats.words}",
        f"Unique words:            {stats.unique_words}",
        f"Sentences:               {stats.sentences}",
        f"Paragraphs:              {stats.paragraphs}",
        f"Average word length:     {stats.average_word_length:.2f}",
        f"Words per sentence:      {stats.average_sentence_length:.1f}",
        f"Lexical diversity:       {stats.lexical_diversity:.2f}",
        f"Reading time (minutes):  {stats.reading_time_minutes:.1f}",
        f"Longest words:           {', '.join(stats.longest_words) or '-'}",
        "Most common words:",
    ]
    if stats.top_words:
        width = max(len(word) for word, _ in stats.top_words)
        lines += [f"  {word:<{width}}  {count}" for word, count in stats.top_words]
    else:
        lines.append("  (none)")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.top < 0:
        parser.error("--top must be zero or greater")
    if args.min_length < 1:
        parser.error("--min-length must be at least 1")

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.WARNING,
        format="%(levelname)s %(name)s: %(message)s",
        stream=sys.stderr,
    )

    results: list[tuple[str, TextStats]] = []
    failed = False
    for source in args.files:
        try:
            text = read_source(source)
        except AnalyzerError as error:
            print(f"error: {error}", file=sys.stderr)  # keep going with the other files
            failed = True
            continue
        logger.debug("read %d characters from %s", len(text), source)
        stats = analyze_text(
            text,
            top=args.top,
            exclude_stopwords=args.exclude_stopwords,
            min_length=args.min_length,
        )
        results.append((source, stats))

    if args.json:
        print(json.dumps([{"source": source, **stats.to_dict()} for source, stats in results], indent=2))
    else:
        print("\n\n".join(format_report(source, stats) for source, stats in results))
    return 1 if failed else 0
