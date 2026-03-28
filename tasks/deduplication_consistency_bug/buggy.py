"""
Stream deduplication keyed by record ``id`` (e.g. CDC upserts, log compaction).

For each ``id``, only the **last** row seen in the batch is retained. Python
dicts preserve insertion order on keys, so emitting ``values()`` yields rows in
the order each ``id`` **first** appeared while scanning—close to source order
for many pipelines.
"""

from __future__ import annotations

from typing import Any


def remove_duplicates(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """
    Return a list with at most one row per ``id``, keeping the final occurrence
    in the input for each key.
    """
    by_id: dict[str, dict[str, Any]] = {}
    for row in records:
        rid = row["id"]
        by_id[rid] = row
    return list(by_id.values())
