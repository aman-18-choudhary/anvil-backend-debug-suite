"""Oracle: last-write-wins per id, output ordered by last occurrence index."""

from __future__ import annotations

from typing import Any


def remove_duplicates(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    last_row: dict[str, dict[str, Any]] = {}
    last_index: dict[str, int] = {}
    for i, row in enumerate(records):
        rid = row["id"]
        last_row[rid] = row
        last_index[rid] = i
    ordered_ids = sorted(last_index.keys(), key=lambda k: last_index[k])
    return [last_row[k] for k in ordered_ids]
