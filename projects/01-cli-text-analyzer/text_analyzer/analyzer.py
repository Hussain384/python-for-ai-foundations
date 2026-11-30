"""Text statistics: pure functions, no printing and no file access."""

import re
from collections import Counter
from dataclasses import asdict, dataclass

# Letters only, with inner apostrophes or hyphens: "don't", "well-known".
# Digits and symbols are not words.
WORD_PATTERN = re.compile(r"[^\W\d_]+(?:['’-][^\W\d_]+)*")
SENTENCE_BREAK = re.compile(r"(?<=[.!?])\s+")
PARAGRAPH_BREAK = re.compile(r"\n\s*\n")

WORDS_PER_MINUTE = 200  # typical silent reading speed

STOPWORDS = frozenset(
    """a an and are as at be but by did do does for from had has have he her his i if in into
    is it its me my no not of on or our she so than that the their them then there these they
    this to us was we were what when which who will with you your""".split()
)


@dataclass(frozen=True)
class TextStats:
    characters: int
    words: int
    unique_words: int
    sentences: int
    paragraphs: int
    average_word_length: float
    average_sentence_length: float  # words per sentence
    lexical_diversity: float  # unique words / total words (1.0 = no repetition)
    reading_time_minutes: float
    longest_words: list[str]
    top_words: list[tuple[str, int]]

    def to_dict(self) -> dict:
        return asdict(self)


def split_words(text: str) -> list[str]:
    return WORD_PATTERN.findall(text.casefold())


def split_sentences(text: str) -> list[str]:
    """Split after . ! ? followed by whitespace. Heuristic: "Mr. Smith" splits wrongly."""
    return [part for part in SENTENCE_BREAK.split(text.strip()) if part.strip()]


def split_paragraphs(text: str) -> list[str]:
    return [part for part in PARAGRAPH_BREAK.split(text.strip()) if part.strip()]


def analyze_text(
    text: str,
    top: int = 10,
    exclude_stopwords: bool = False,
    min_length: int = 1,
) -> TextStats:
    """Return statistics for `text`. Empty text gives all zeros."""
    words = split_words(text)
    sentences = split_sentences(text)
    unique = set(words)

    counted = [
        word
        for word in words
        if len(word) >= min_length and not (exclude_stopwords and word in STOPWORDS)
    ]
    # Sort by count (high first), then alphabetically, so ties are deterministic.
    top_words = sorted(Counter(counted).items(), key=lambda item: (-item[1], item[0]))[:top]

    return TextStats(
        characters=len(text),
        words=len(words),
        unique_words=len(unique),
        sentences=len(sentences),
        paragraphs=len(split_paragraphs(text)),
        average_word_length=sum(map(len, words)) / len(words) if words else 0.0,
        average_sentence_length=len(words) / len(sentences) if sentences else 0.0,
        lexical_diversity=len(unique) / len(words) if words else 0.0,
        reading_time_minutes=len(words) / WORDS_PER_MINUTE,
        longest_words=sorted(unique, key=lambda word: (-len(word), word))[:5],
        top_words=top_words,
    )
