"""Behavior tests for pipe-delimited log parsing."""

from __future__ import annotations


def test_valid_single_line_parses_to_record(parse_log_lines):
    text = "2024-01-01 10:00:00 | INFO | User logged in"
    rows = parse_log_lines(text)
    assert len(rows) == 1
    assert rows[0] == {
        "timestamp": "2024-01-01 10:00:00",
        "level": "INFO",
        "message": "User logged in",
    }


def test_multiple_lines_in_order(parse_log_lines):
    text = """2024-01-01 10:00:00 | INFO | start
2024-01-01 10:00:01 | DEBUG | tick
2024-01-01 10:00:02 | WARN | done"""
    rows = parse_log_lines(text)
    assert [r["level"] for r in rows] == ["INFO", "DEBUG", "WARN"]
    assert rows[1]["message"] == "tick"


def test_malformed_lines_are_skipped(parse_log_lines):
    text = """2024-01-01 10:00:00 | INFO | ok
not a valid row
2024-01-01 10:00:01 | ERROR | after"""
    rows = parse_log_lines(text)
    assert len(rows) == 2
    assert rows[1]["level"] == "ERROR"


def test_whitespace_around_fields_is_trimmed(parse_log_lines):
    text = "  2024-06-01 12:00:00  |  WARN  |  spaced out  "
    rows = parse_log_lines(text)
    assert rows[0]["timestamp"] == "2024-06-01 12:00:00"
    assert rows[0]["level"] == "WARN"
    assert rows[0]["message"] == "spaced out"


def test_message_may_contain_pipe_characters(parse_log_lines):
    text = "2024-01-01 10:00:00 | INFO | a|b|c|d"
    rows = parse_log_lines(text)
    assert len(rows) == 1
    assert rows[0]["message"] == "a|b|c|d"


def test_missing_third_field_line_is_ignored(parse_log_lines):
    text = "2024-01-01 10:00:00 | INFO"
    assert parse_log_lines(text) == []


def test_extra_pipe_only_in_message_not_treated_as_extra_record(parse_log_lines):
    text = """2024-01-01 10:00:00 | INFO | ok
2024-01-01 10:00:01 | DEBUG | x|y|z"""
    rows = parse_log_lines(text)
    assert len(rows) == 2
    assert rows[1]["message"] == "x|y|z"


def test_internal_spaces_in_message_preserved(parse_log_lines):
    text = "2024-01-01 10:00:00 | INFO | hello  world\tend"
    rows = parse_log_lines(text)
    assert rows[0]["message"] == "hello  world\tend"
