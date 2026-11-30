import io
import json

import pytest

from text_analyzer.cli import main


@pytest.fixture
def text_file(tmp_path):
    path = tmp_path / "a.txt"
    path.write_text("The cat sat. The cat ran!", encoding="utf-8")
    return path


def test_text_report(text_file, capsys):
    assert main([str(text_file)]) == 0
    out = capsys.readouterr().out
    assert "Words:                   6" in out
    assert "cat" in out


def test_json_output_is_valid(text_file, capsys):
    assert main([str(text_file), "--json", "--top", "1"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data[0]["words"] == 6
    assert data[0]["top_words"] == [["cat", 2]]  # ties sort alphabetically: cat before the
    assert data[0]["source"] == str(text_file)


def test_missing_file_reports_error_and_returns_1(tmp_path, capsys):
    assert main([str(tmp_path / "nope.txt")]) == 1
    assert "file not found" in capsys.readouterr().err


def test_one_bad_file_does_not_stop_the_others(text_file, tmp_path, capsys):
    assert main([str(tmp_path / "nope.txt"), str(text_file)]) == 1
    captured = capsys.readouterr()
    assert "file not found" in captured.err
    assert "Words:" in captured.out


def test_invalid_utf8(tmp_path, capsys):
    bad = tmp_path / "bad.txt"
    bad.write_bytes(b"\xff\xfe\x00bad")
    assert main([str(bad)]) == 1
    assert "not valid UTF-8" in capsys.readouterr().err


def test_reads_stdin(monkeypatch, capsys):
    monkeypatch.setattr("sys.stdin", io.StringIO("one two three."))
    assert main(["-", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)[0]["words"] == 3


def test_negative_top_is_a_usage_error(text_file):
    with pytest.raises(SystemExit) as info:
        main([str(text_file), "--top", "-1"])
    assert info.value.code == 2
