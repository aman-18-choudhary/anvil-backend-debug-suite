"""
Structured log ingestion: pipe-delimited rows with a fixed prefix layout.

Each non-empty line is expected to follow::

    <timestamp> | <level> | <message>

Lines that do not split into exactly three fields are skipped. Whitespace around
each field is normalized (trimmed). The message body may contain arbitrary text
after the second delimiter.
"""

from __future__ import annotations


def parse_log_lines(text: str) -> list[dict[str, str]]:
    """
    Parse a block of text into a list of ``{"timestamp", "level", "message"}``
    records. Blank lines are ignored. Malformed lines are skipped.
    """
    out: list[dict[str, str]] = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        parts = line.split("|")
        if len(parts) != 3:
            continue
        ts, lvl, msg = parts[0].strip(), parts[1].strip(), parts[2].strip()
        if not ts or not lvl:
            continue
        out.append({"timestamp": ts, "level": lvl, "message": msg})
    return out
