import pytest

from text_analyzer.analyzer import analyze_text, split_sentences, split_words

TEXT = "The cat sat. The cat ran! Did the dog see the cat?"


def test_split_words_lowercases_and_ignores_digits_and_punctuation():
    assert split_words("Hello, World 42! Don't stop; well-known.") == [
        "hello", "world", "don't", "stop", "well-known",
    ]


def test_split_sentences():
    assert split_sentences(TEXT) == ["The cat sat.", "The cat ran!", "Did the dog see the cat?"]


def test_basic_counts():
    stats = analyze_text(TEXT)
    assert stats.words == 12
    assert stats.unique_words == 7  # the, cat, sat, ran, did, dog, see
    assert stats.sentences == 3


def test_top_words_sorted_by_count_then_alphabet():
    stats = analyze_text(TEXT, top=3)
    assert stats.top_words == [("the", 4), ("cat", 3), ("did", 1)]


def test_exclude_stopwords():
    stats = analyze_text(TEXT, top=2, exclude_stopwords=True)
    assert stats.top_words == [("cat", 3), ("dog", 1)]


def test_min_length_only_affects_ranking():
    stats = analyze_text(TEXT, top=5, min_length=4)
    assert stats.top_words == []  # every word is 3 letters or fewer
    assert stats.words == 12


def test_averages():
    stats = analyze_text("aa bb cc. dd ee ff.")
    assert stats.average_word_length == 2
    assert stats.average_sentence_length == 3
    assert stats.lexical_diversity == 1.0


def test_paragraphs():
    assert analyze_text("One.\n\nTwo.\n\n\nThree.").paragraphs == 3


def test_empty_text_is_all_zeros():
    stats = analyze_text("")
    assert (stats.words, stats.sentences, stats.paragraphs) == (0, 0, 0)
    assert stats.average_word_length == 0.0
    assert stats.top_words == []


def test_text_without_punctuation_is_one_sentence():
    assert analyze_text("no punctuation here").sentences == 1


@pytest.mark.parametrize("top", [0, 1, 100])
def test_top_limit(top):
    assert len(analyze_text(TEXT, top=top).top_words) == min(top, 7)
