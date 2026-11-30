# 01 - CLI Text Analyzer

Count words, sentences, paragraphs, and frequent words in text files. Standard library only.

**Practices:** argparse, exceptions, logging, pure functions vs I/O, dataclasses, pytest (phases 03-05).

## Run
From this folder:
```bash
python -m text_analyzer sample/sample.txt
python -m text_analyzer sample/sample.txt --top 5 --exclude-stopwords
python -m text_analyzer sample/sample.txt --json
echo "any text here." | python -m text_analyzer -
python -m text_analyzer a.txt b.txt          # several files; a bad one does not stop the rest
```
Exit codes: `0` success, `1` a file could not be read, `2` bad arguments.

## Test
```bash
python -m pip install -r requirements.txt
python -m pytest
```

## Layout
```
text_analyzer/
├── analyzer.py   pure functions: split text, compute TextStats (easy to test)
├── cli.py        argparse, reading files/stdin, printing, exit codes
├── errors.py     AnalyzerError
└── __main__.py   enables `python -m text_analyzer`
```

## Notes
- Words are letters with inner apostrophes or hyphens; numbers are not words.
- Sentence splitting is a heuristic (it breaks on "Mr. Smith"). Real NLP uses a trained tokenizer.
- Lexical diversity = unique words / total words; reading time assumes 200 words per minute.

## Extend it
- Count bigrams (word pairs); they are the first step toward language models.
- Add `--lowercase/--keep-case`, or read a whole folder of `.txt` files.
- Plot the word-frequency distribution with matplotlib (phase 08).
