"""Behavior tests for ``remove_duplicates``."""

from __future__ import annotations


def test_empty_record_list(remove_duplicates):
    assert remove_duplicates([]) == []


def test_basic_dedup_keeps_one_row_per_id(remove_duplicates):
    rows = [
        {"id": "a", "value": 1},
        {"id": "a", "value": 2},
    ]
    out = remove_duplicates(rows)
    assert len(out) == 1
    assert out[0]["value"] == 2


def test_output_order_follows_last_occurrence_positions(remove_duplicates):
    """If id X last appears after id Y, X should appear after Y in the result."""
    rows = [
        {"id": "x", "value": 1},
        {"id": "y", "value": 2},
        {"id": "x", "value": 3},
    ]
    out = remove_duplicates(rows)
    assert [r["id"] for r in out] == ["y", "x"]


def test_keep_latest_value_across_interleaved_ids(remove_duplicates):
    rows = [
        {"id": "a", "value": "old"},
        {"id": "b", "value": 0},
        {"id": "a", "value": "new"},
    ]
    out = remove_duplicates(rows)
    by = {r["id"]: r["value"] for r in out}
    assert by == {"a": "new", "b": 0}


def test_multiple_duplicate_clusters(remove_duplicates):
    rows = [
        {"id": "a", "value": 1},
        {"id": "b", "value": 2},
        {"id": "c", "value": 3},
        {"id": "a", "value": 99},
    ]
    out = remove_duplicates(rows)
    assert {r["id"]: r["value"] for r in out} == {"a": 99, "b": 2, "c": 3}
    assert [r["id"] for r in out] == ["b", "c", "a"]


def test_all_rows_same_id_collapses_to_last(remove_duplicates):
    rows = [
        {"id": "only", "value": 1},
        {"id": "only", "value": 2},
        {"id": "only", "value": 3},
    ]
    out = remove_duplicates(rows)
    assert out == [{"id": "only", "value": 3}]


def test_no_duplicates_pass_through_in_order(remove_duplicates):
    rows = [
        {"id": "a", "value": 1},
        {"id": "b", "value": 2},
        {"id": "c", "value": 3},
    ]
    out = remove_duplicates(rows)
    assert [r["id"] for r in out] == ["a", "b", "c"]
