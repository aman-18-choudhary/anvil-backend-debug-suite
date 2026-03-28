# Backend Debugging Task Suite

Challenging, behavior-tested backend tasks for evaluating AI agents on realistic bugs (pagination, sessions/rate limits, time windows, parsing, concurrency, etc.).

## Tasks (10)

| Folder | Focus |
|--------|--------|
| `tasks/rate_limiter_debugging/` | Sliding-window rate limit, boundary + time quantization |
| `tasks/pagination_cursor_bug/` | Cursor pagination, next-cursor encoding |
| `tasks/lru_cache_eviction_bug/` | LRU eviction vs `put` refresh |
| `tasks/auth_token_expiry_bug/` | Token TTL, exclusive expiry boundary |
| `tasks/log_parsing_inconsistency_bug/` | Pipe-delimited logs, message fields with `\|` |
| `tasks/retry_mechanism_backoff_bug/` | Exponential backoff between retries |
| `tasks/input_validation_normalization_bug/` | Profile validation, whitespace normalization |
| `tasks/session_manager_state_bug/` | Session registry, invalidation |
| `tasks/deduplication_consistency_bug/` | Last-write-wins + output ordering |
| `tasks/api_response_caching_bug/` | Response cache, mutable payload isolation |

## Layout

Each task is self-contained:

- `buggy.py` — implementation under test (the `rate_limiter_debugging` task uses this name; it matches other tasks).
- `solution.py` — oracle for CI / grader verification (optional in blind agent evals).
- `conftest.py` — selects `solution` when `ORACLE=1`, otherwise `buggy`.
- `tests/test_<unique_name>.py` — behavior tests; **unique test module basename per task** (pytest requirement).

## Running tests

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
pytest tasks/ -q              # buggy implementations (expect some failures)
ORACLE=1 pytest tasks/ -q     # oracle must pass (CI gate)
```

Run a single task:

```bash
pytest tasks/session_manager_state_bug/ -q
ORACLE=1 pytest tasks/session_manager_state_bug/ -q
```

## Adding a task

Copy an existing task folder, use a unique test module name, keep at least six behavior-focused tests, and keep `buggy` / `solution` / `conftest` aligned.
# anvil-backend-debug-suite
