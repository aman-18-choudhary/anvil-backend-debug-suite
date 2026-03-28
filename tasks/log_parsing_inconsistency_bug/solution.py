"""Oracle: split on the first two pipes only so message may contain additional ``|``."""

from __future__ import annotations


def parse_log_lines(text: str) -> list[dict[str, str]]:
    out: list[dict[str, str]] = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        parts = line.split("|", 2)
        if len(parts) != 3:
            continue
        ts, lvl, msg = parts[0].strip(), parts[1].strip(), parts[2].strip()
        if not ts or not lvl:
            continue
        out.append({"timestamp": ts, "level": lvl, "message": msg})
    return out
