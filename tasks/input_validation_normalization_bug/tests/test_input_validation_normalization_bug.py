"""Behavior tests for ``validate_and_normalize``."""

from __future__ import annotations

import pytest


def test_simple_name_without_internal_whitespace_runs(validate_and_normalize):
    """Decoy: trimming-only paths look fine before internal-space collapse matters."""
    out = validate_and_normalize({"email": "a@b.co", "age": 0, "name": "Ann"})
    assert out["name"] == "Ann"


def test_valid_input_round_trip(validate_and_normalize):
    out = validate_and_normalize(
        {"email": "a@b.co", "age": 30, "name": "Ada"}
    )
    assert out == {"email": "a@b.co", "age": 30, "name": "Ada"}


def test_email_trimmed_and_lowercased(validate_and_normalize):
    out = validate_and_normalize(
        {"email": "  User@EXAMPLE.COM  ", "age": 1, "name": "x"}
    )
    assert out["email"] == "user@example.com"


def test_name_strips_extra_whitespace(validate_and_normalize):
    out = validate_and_normalize(
        {"email": "e@e.com", "age": 0, "name": "  Jane  Doe  "}
    )
    assert out["name"] == "Jane Doe"


def test_invalid_age_rejected(validate_and_normalize):
    with pytest.raises(ValueError, match="non-negative"):
        validate_and_normalize({"email": "a@b.co", "age": -1, "name": "n"})


def test_whitespace_heavy_name_and_email(validate_and_normalize):
    out = validate_and_normalize(
        {
            "email": "  MIXED@Site.ORG  ",
            "age": 42,
            "name": "\t  Lee\t\tChen  \n",
        }
    )
    assert out["email"] == "mixed@site.org"
    assert out["name"] == "Lee Chen"


def test_mixed_casing_email_normalized(validate_and_normalize):
    out = validate_and_normalize(
        {"email": "Admin@LOCALHOST", "age": 0, "name": "root"}
    )
    assert out["email"] == "admin@localhost"


def test_non_int_age_rejected(validate_and_normalize):
    with pytest.raises(TypeError, match="integer"):
        validate_and_normalize({"email": "a@b.co", "age": 3.14, "name": "p"})
